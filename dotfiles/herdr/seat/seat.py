#!/usr/bin/env python3
"""herdr seat board — 지휘 자리 상태판.

이 파일의 코어(Board · wake_line)는 시계 · 파일 · 프로세스를 부르지 않는다.
시각과 herdr `agent list` 결과는 인자로만 받는다. 파이썬 3.9에서도 돈다.
"""
from __future__ import annotations

import argparse
import ctypes
import glob
import json
import os
import re
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.parse
import uuid
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

STATES = ("idle", "working", "blocked", "done", "unknown")
TIMEOUT_STATES = ("idle", "done", "unknown")  # blocked는 지휘가 못 푼다: 승인 대기 알림만(seat-fix step 1)
READY_STATES = ("idle", "done")  # 지휘가 「쉼」


def wake_line(entries) -> str:
    """[(name, state, minutes), ...] → 지휘에 넣는 한 줄. 이름 순으로 잇는다."""
    parts = [f"{name}={state}/{minutes}m" for name, state, minutes in sorted(entries, key=lambda e: e[0])]
    return "[seat] timeout " + " ".join(parts)


def _status(agent: dict) -> str:
    s = agent.get("agent_status")
    return s if s in STATES else "unknown"


def _key(agent: dict) -> str:
    name = agent.get("name")
    return name if name is not None else agent.get("pane_id")


def _iso(now: float) -> str:
    return datetime.fromtimestamp(now).astimezone().isoformat()


def _record(now: float, kind: str, entries: List[dict], reason: str) -> dict:
    return {"at": _iso(now), "kind": kind, "entries": entries, "reason": reason}


@dataclass
class _Segment:
    status: str
    start: float
    timed_out: bool = False
    notified: bool = False  # 이 구간의 승인 대기 알림을 냈나
    timed_out_at: Optional[float] = None  # 시간 초과를 세운 시각(답 뒤 다시 잴 때 비교)


@dataclass
class Tick:
    notifications: List[Tuple[str, str]] = field(default_factory=list)
    prompt_line: Optional[str] = None
    records: List[dict] = field(default_factory=list)
    rows: List[dict] = field(default_factory=list)
    conductor_status: Optional[str] = None


class Board:
    def __init__(self, conductor: str = "conductor", timeout_s: float = 900.0):
        self.conductor = conductor
        self.timeout_s = timeout_s
        self._segments: Dict[str, _Segment] = {}
        self._pending: Dict[str, float] = {}  # 미룬 깨우기: 키 → 그 구간 시작 시각
        self._last_written: Optional[tuple] = None  # (kind, 이름 묶음, reason)
        self._prompt_entries: List[dict] = []  # 직전 tick의 prompt_line 항목
        self._sibling: Dict[str, Tuple[bool, Optional[float]]] = {}  # 키 → (같은 트랙 다른 칸이 working, 그친 시각)

    def _entries(self, keys, now: float) -> List[dict]:
        out = []
        for k in sorted(keys):
            seg = self._segments[k]
            out.append({"name": k, "state": seg.status, "minutes": int((now - seg.start) // 60)})
        return out

    def _write_once(self, now: float, kind: str, entries: List[dict], reason: str) -> List[dict]:
        sig = (kind, tuple(e["name"] for e in entries), reason)
        if sig == self._last_written:
            return []
        self._last_written = sig
        return [_record(now, kind, entries, reason)]

    def tick(self, agents: list, now: float, tracks=None, waiting=None, restarts=None, track_of=None) -> Tick:
        """tracks: 알림 · 깨우기 대상 이름 집합. 빈 집합이면 아무도 대상이 아니고, None이면 지휘 밖 모든 칸이다.
        waiting: 답 대기 칸 이름 집합(그 트랙의 Inbox 스레드에 열린 질문 · blocked step). 그 칸의 idle · done · unknown
        구간은 시간 초과로 깨우지 않는다.
        restarts: 칸 이름 → 다시 잴 시각(스레드 질문이 닫힌 시각 · blocked가 풀린 바퀴). 시간 초과는 구간 시작과
        이 시각 중 늦은 쪽부터 잰다.
        track_of: 칸 이름 → 트랙 이름. 같은 트랙의 다른 칸이 working이면 idle · done · unknown 칸은 깨우지 않고,
        그 칸이 그친 시각부터 다시 잰다(restarts와 같은 규칙). None이면 칸끼리 보지 않는다."""
        show_waiting = waiting is not None or restarts is not None  # 둘 다 None이면 줄 꼴도 지금 그대로
        waiting = waiting or set()
        restarts = restarts or {}
        t = Tick()
        self._prompt_entries = []
        conductor_status = None
        seen = set()
        track_of = track_of or {}
        # 트랙 → 이 바퀴 working인 칸 키. working이 timeout_s를 넘은 칸은 멈췄을 수 있어 세지 않는다:
        # 기다리는 칸은 그때부터 다시 재서, working에 걸린 트랙도 timeout_s 두 배에는 깨운다
        busy: Dict[str, set] = {}
        for agent in agents:
            k = _key(agent)
            tr = track_of.get(k)
            if tr is None or agent.get("name") == self.conductor or _status(agent) != "working":
                continue
            prev = self._segments.get(k)
            started = prev.start if prev is not None and prev.status == "working" else now
            if now - started < self.timeout_s:
                busy.setdefault(tr, set()).add(k)

        for agent in agents:
            if agent.get("name") == self.conductor:
                conductor_status = _status(agent)
                continue
            key = _key(agent)
            status = _status(agent)
            seen.add(key)
            seg = self._segments.get(key)
            if seg is None or seg.status != status:
                seg = _Segment(status, now)
                self._segments[key] = seg
            # 장부에 없는 칸은 줄에만 보인다. 장부에 늦게 올라온 칸도 그 구간의 알림 · 시간 초과를 한 번 받는다
            watched = tracks is None or key in tracks
            if watched and status == "blocked" and not seg.notified:
                seg.notified = True
                t.notifications.append(("승인 대기", f"{key} 승인 창에서 기다림"))
            is_waiting = key in waiting
            restart = restarts.get(key)
            tr = track_of.get(key)
            sib_busy = tr is not None and bool(busy.get(tr, set()) - {key})
            was_busy, free_at = self._sibling.get(key, (False, None))
            if was_busy and not sib_busy:
                free_at = now
            self._sibling[key] = (sib_busy, free_at)
            if free_at is not None and status in ("idle", "done", "unknown"):  # 기다리는 칸만 다시 잰다
                restart = free_at if restart is None else max(restart, free_at)
            if seg.timed_out and restart is not None and seg.timed_out_at is not None and restart > seg.timed_out_at:
                seg.timed_out = False  # 답이 시간 초과 뒤에 왔으면 답 시각부터 다시 잰다
                seg.timed_out_at = None
            since = max(seg.start, restart) if restart is not None else seg.start
            hold = (is_waiting or sib_busy) and status in ("idle", "done", "unknown")
            if hold:
                self._pending.pop(key, None)
            if watched and not hold and not seg.timed_out and now - since >= self.timeout_s:
                seg.timed_out = True
                seg.timed_out_at = now
                if status in TIMEOUT_STATES:
                    minutes = int((now - seg.start) // 60)
                    t.notifications.append(("시간 초과", f"{key} {status} {minutes}분째"))
                    self._pending[key] = seg.start
                else:
                    t.records.append(_record(now, "logged", self._entries([key], now), status))
            row = {
                "name": agent.get("name"),
                "pane_id": agent.get("pane_id"),
                "status": status,
                "minutes": int((now - seg.start) // 60),
                "timed_out": seg.timed_out,
            }
            if show_waiting:
                row["waiting"] = is_waiting
            t.rows.append(row)

        for key in list(self._segments):
            if key not in seen:
                del self._segments[key]
                self._sibling.pop(key, None)
        for key, start in list(self._pending.items()):
            seg = self._segments.get(key)
            if seg is None or seg.start != start:
                del self._pending[key]

        t.conductor_status = conductor_status
        if not self._pending:
            self._last_written = None
            return t

        entries = self._entries(self._pending, now)
        if conductor_status is None:
            t.records += self._write_once(now, "skipped", entries, "no conductor")
        elif conductor_status in READY_STATES:
            t.prompt_line = wake_line([(e["name"], e["state"], e["minutes"]) for e in entries])
            self._prompt_entries = entries
        else:
            t.records += self._write_once(now, "deferred", entries, f"conductor {conductor_status}")
        return t

    def prompt_deferred(self, reason: str, now: float) -> list:
        """직전 tick의 prompt_line을 넣지 않고 미룬다. 항목은 남기고 같은 이유가 이어지면 한 번만 쓴다."""
        entries = self._prompt_entries
        self._prompt_entries = []
        return self._write_once(now, "deferred", entries, reason)

    @property
    def prompt_entries(self) -> List[dict]:
        """직전 tick의 prompt_line에 든 항목."""
        return self._prompt_entries

    def prompt_result(self, ok: bool, reason: str, now: float, entries: Optional[List[dict]] = None) -> list:
        """entries: 앞 바퀴에 넣은 글의 결과를 이제 알았으면 그때의 항목. 없으면 직전 tick의 것이다."""
        entries = self._prompt_entries if entries is None else entries
        if ok:
            for e in entries:
                self._pending.pop(e["name"], None)
            self._last_written = ("delivered", tuple(e["name"] for e in entries), reason)
            self._prompt_entries = []
            return [_record(now, "delivered", entries, reason)]
        return self._write_once(now, "failed", entries, reason)


def find_conductor(agents: list, name: str, seat_ws, seat_dir: Optional[str],
                   track_names) -> Tuple[Optional[dict], int]:
    """(지휘 칸 | None, 후보 수). 이름이 name인 칸이 먼저다. 없으면 seat_ws(label이 seat인 워크스페이스 id)의 claude 칸 중
    작업 폴더가 seat_dir(실제 경로)이거나 그 하위이고 열린 트랙이 아닌 칸이 후보다. 후보가 하나일 때만 그 칸을 고른다."""
    named = next((ag for ag in agents if ag.get("name") == name), None)
    if named is not None:
        return named, 1
    if not seat_dir:
        return None, 0
    inside = seat_dir.rstrip(os.sep) + os.sep
    found = []
    for ag in agents:
        cwd = ag.get("cwd")
        if (ag.get("agent") == "claude" and str(ag.get("workspace_id")) in seat_ws
                and ag.get("name") not in track_names and isinstance(cwd, str) and cwd
                and (os.path.realpath(cwd) + os.sep).startswith(inside)):
            found.append(ag)
    return (found[0] if len(found) == 1 else None), len(found)


# ---- 토큰 · 장부 · 신뢰 값 · 백업 · 상태판 글 (입출력 없음) ----

TRUST_BACKUP_KEEP = 5  # 사용자 결정(2026-12-04)
_BACKUP_RE = re.compile(r"^claude\.json\.(\d{8}-\d{6})(?:-(\d+))?$")  # 같은 초면 -1, -2 …


def project_dir(cwd: str) -> str:
    """Claude 대화 기록 폴더 이름: 영숫자 밖 글자를 모두 `-`로."""
    return re.sub(r"[^A-Za-z0-9]", "-", cwd)


def _utc_epoch(ts) -> Optional[float]:
    if not isinstance(ts, str):
        return None
    s = ts[:-1] + "+00:00" if ts.endswith("Z") else ts
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        try:
            dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
        except ValueError:
            return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _epoch_of(iso) -> Optional[float]:
    try:
        return datetime.fromisoformat(iso).timestamp()
    except (TypeError, ValueError):
        return None


def _response(line) -> Optional[Tuple[Optional[str], int, Optional[float]]]:
    """대화 기록 한 줄 → (응답 id 또는 None, 출력 토큰, 시각 epoch 초). 응답 줄이 아니면 None.

    토큰 세기 규칙은 여기 한 곳이다: assistant 줄 · usage.output_tokens가 bool이 아닌 int.
    응답 id가 문자열이 아니면(없음 · 정수 등) id 없는 응답으로 본다.
    """
    try:
        obj = json.loads(line)
    except (ValueError, TypeError):
        return None
    if not isinstance(obj, dict) or obj.get("type") != "assistant":
        return None
    msg = obj.get("message")
    if not isinstance(msg, dict) or not isinstance(msg.get("usage"), dict):
        return None
    out = msg["usage"].get("output_tokens")
    if not isinstance(out, int) or isinstance(out, bool):
        return None
    mid = msg.get("id")
    return (mid if isinstance(mid, str) else None), out, _utc_epoch(obj.get("timestamp"))


class _Tally:
    """응답별 출력 토큰 모음. 같은 문자열 id는 가장 큰 값 하나, id 없는 응답은 줄마다 센다."""

    def __init__(self):
        self.by_id: Dict[str, Tuple[int, Optional[float]]] = {}
        self.no_id: List[Tuple[int, Optional[float]]] = []

    def add(self, line) -> None:
        r = _response(line)
        if r is None:
            return
        mid, out, ts = r
        if mid is None:
            self.no_id.append((out, ts))
            return
        prev = self.by_id.get(mid)
        if prev is None:
            self.by_id[mid] = (out, ts)
        else:
            self.by_id[mid] = (max(prev[0], out), max([t for t in (prev[1], ts) if t is not None], default=None))

    def merge(self, other: "_Tally") -> None:
        """다른 대화 기록의 모음을 더한다. 같은 id는 add와 같이 가장 큰 값 하나."""
        for mid, (out, ts) in other.by_id.items():
            prev = self.by_id.get(mid, (out, ts))
            self.by_id[mid] = (max(prev[0], out), max([t for t in (prev[1], ts) if t is not None], default=None))
        self.no_id += other.no_id

    def totals(self, day_start=None) -> tuple:
        """(합계, 마지막 응답 시각). day_start가 있으면 그 시각 이후 응답만."""
        total, last = 0, None
        for out, ts in list(self.by_id.values()) + self.no_id:
            if day_start is not None and (ts is None or ts < day_start):
                continue
            total += out
            if ts is not None and (last is None or ts > last):
                last = ts
        return total, last


def output_tokens(lines, day_start=None) -> tuple:
    """대화 기록 줄에서 응답 출력 토큰 합계와 마지막 응답 시각(epoch 초)."""
    tally = _Tally()
    for line in lines:
        tally.add(line)
    return tally.totals(day_start)


def local_midnight(now: float) -> float:
    d = datetime.fromtimestamp(now)
    return d.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()


def fmt_elapsed(seconds) -> str:
    if seconds is None:
        return "-"
    m = int(seconds) // 60
    if seconds < 3600:
        return f"{m}분"
    return f"{m // 60}시간 {m % 60}분"


def _json_lines(lines):
    for line in lines:
        try:
            obj = json.loads(line)
        except (ValueError, TypeError):
            continue
        if isinstance(obj, dict):
            yield obj


def open_tracks(ledger_lines) -> list:
    """시작 줄은 있고 합계 줄이 없는 트랙 칸(ROLES)의 시작 줄."""
    rows = list(_json_lines(ledger_lines))
    closed = {r.get("session_id") for r in rows if r.get("kind") == "close"}
    return [r for r in rows
            if r.get("kind") == "start" and r.get("role") in ROLES
            and r.get("session_id") not in closed]


HOLD_WORK_MIN = 2  # 대기 트랙의 칸이 쉰 뒤 이만큼 이어서 일하면 대기를 푼다


def held_tracks(ledger_lines) -> Tuple[Dict[str, float], Dict[str, float]]:
    """시작 기록 → (대기 트랙 → 대기로 적은 시각, 풀린 트랙 → 풀린 시각). `unhold` 줄이나 그 트랙의 새 `start` 줄이 대기를 푼다."""
    held: Dict[str, float] = {}
    freed: Dict[str, float] = {}
    for r in _json_lines(ledger_lines):
        kind = r.get("kind")
        track = str(r.get("track") or r.get("name"))
        at = _epoch_of(r.get("started_at") if kind == "start" else r.get("at"))
        if at is None:
            continue
        if kind == "hold" and track not in held:
            held[track] = at
            freed.pop(track, None)
        elif kind in ("unhold", "start") and track in held:
            del held[track]
            freed[track] = at
    return held, freed


def close_record(start: dict, total: int, last_ts, now: float) -> dict:
    started = datetime.fromisoformat(start["started_at"]).timestamp()
    end = last_ts if last_ts is not None else now
    return {
        "kind": "close",
        "name": start.get("name"),
        "session_id": start.get("session_id"),
        "output_tokens": total,
        "elapsed_s": max(0, int(end - started)),
        "closed_at": _iso(now),
    }


def _load_claude_json(text: str) -> dict:
    obj = json.loads(text)  # 깨진 JSON이면 JSONDecodeError(ValueError)
    if not isinstance(obj, dict) or not isinstance(obj.get("projects"), dict):
        raise ValueError("~/.claude.json 꼴이 아니다: 객체 · projects 객체가 필요하다")
    return obj


def _indent_of(text: str) -> Optional[int]:
    for line in text.split("\n")[1:]:
        stripped = line.lstrip(" ")
        if stripped and len(stripped) != len(line):
            return len(line) - len(stripped)
    return None


def set_trust(text: str, folder: str) -> Optional[str]:
    """`projects[folder].hasTrustDialogAccepted` 한 칸만 true로 바꾼 글. 이미 true면 None."""
    obj = _load_claude_json(text)
    entry = obj["projects"].get(folder)
    if entry is None:
        obj["projects"][folder] = {"hasTrustDialogAccepted": True}
    elif not isinstance(entry, dict):
        raise ValueError(f"projects[{folder!r}]가 객체가 아니다")
    elif entry.get("hasTrustDialogAccepted") is True:
        return None
    else:
        entry["hasTrustDialogAccepted"] = True
    out = json.dumps(obj, indent=_indent_of(text), ensure_ascii=False)
    return out + "\n" if text.endswith("\n") else out


def trust_only_changed(old_text: str, new_text: str, folder: str) -> bool:
    try:
        old = _load_claude_json(old_text)
        new = _load_claude_json(new_text)
    except ValueError:
        return False
    new_entry = new["projects"].pop(folder, None)
    if not isinstance(new_entry, dict) or new_entry.get("hasTrustDialogAccepted") is not True:
        return False
    old_entry = old["projects"].pop(folder, None)
    if old_entry is not None:
        if not isinstance(old_entry, dict):
            return False
        rest_old = {k: v for k, v in old_entry.items() if k != "hasTrustDialogAccepted"}
        rest_new = {k: v for k, v in new_entry.items() if k != "hasTrustDialogAccepted"}
        if rest_old != rest_new:
            return False
    return old == new


def backups_to_delete(names: list, keep: int) -> list:
    """`claude.json.<YYYYmmdd-HHMMSS>` 중 최근 keep개를 남기고 지울 이름(오래된 것부터)."""
    stamped = sorted((m.group(1), int(m.group(2) or 0), n) for n in names for m in [_BACKUP_RE.match(n)] if m)
    return [n for _, _, n in stamped[:max(len(stamped) - keep, 0)]]


def display_width(s: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in s)


def _fit(s: str, w: int) -> str:
    """display_width가 w를 넘으면 잘라 끝에 …를 붙인다."""
    if display_width(s) <= w:
        return s
    out, used = "", 0
    for c in s:
        cw = display_width(c)
        if used + cw > w - 1:
            break
        out += c
        used += cw
    return out + "…"


def _pad(s: str, w: int) -> str:
    s = _fit(s, w)
    return s + " " * (w - display_width(s))


_ROLE_LABEL = {"verify": "검증", "impl": "구현", "solo": "하나"}


# ---- 새 상태판: 단계 읽기와 그리기 (입출력 없음) ----

def parse_phase(text: str) -> Optional[dict]:
    """phases/<p>/index.json 글 → done · total · current · complete · steps(이름과 끝났나). 깨졌으면 None."""
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    steps = data.get("steps") if isinstance(data, dict) else None
    if not isinstance(steps, list):
        return None
    steps = [s for s in steps if isinstance(s, dict)]
    done = sum(1 for s in steps if s.get("status") == "completed")
    pending = [s for s in steps if s.get("status") != "completed"]
    cur = pending[0] if pending else (steps[-1] if steps else {})
    return {"done": done, "total": len(steps), "current": str(cur.get("name") or ""),
            "complete": not pending,
            "steps": [{"name": str(s.get("name") or ""), "done": s.get("status") == "completed"} for s in steps]}


def progress_bar(done: int, total: int, width: int = 5) -> str:
    filled = round(width * done / total) if total else 0
    filled = max(0, min(width, filled))
    return "▓" * filled + "░" * (width - filled)


# ---- 지휘 순서 파일의 「지금 하는 묶음」 표 읽기 (입출력 없음) ----

_PROGRESS_HEAD_RE = re.compile(r"^## 지금 하는 묶음 — (.+)$")
_PROGRESS_RANGE_MAX = 50  # `2~7` 범위가 이보다 길면 오타로 보고 칸 하나로 둔다(바퀴가 멈추지 않게)


def _table_cells(line: str) -> List[str]:
    r"""마크다운 표 줄 → 칸들. `\|`와 백틱 안의 `|`는 칸 경계로 보지 않는다."""
    cells, cur, code, i = [], "", False, 0
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if ch == "`":
            code = not code
        if ch == "|" and not code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
        i += 1
    if cur.strip():
        cells.append(cur.strip())
    return cells


def _group_mark(marks: List[str]) -> str:
    """하위 줄 상태들 → 묶은 칸 상태. 다 같으면 그것, 그 밖은 🟡."""
    return marks[0] if len(set(marks)) == 1 else "🟡"


_NOTE_MARKS = {"✅ done": "✅", "🔥 fire": "🟡", "🧊 cold": "⬜", "💤 pause": "💤"}  # 할 일 노트 status → 표식
_TRACK_CELL_RE = re.compile(r"[a-z][a-z0-9_-]*")
_NOTE_LINK_RE = re.compile(r"\[\[([^\[\]]+)\]\]")


def note_mark(text: str) -> Optional[str]:
    """할 일 노트 글 → 머리(첫 줄 `---`부터 다음 `---` 앞)의 status 표식. 머리나 status가 없거나 모르는 값이면 None."""
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        return None
    head = []
    for l in lines[1:]:
        if l.rstrip() == "---":
            value = next((h[len("status:"):] for h in head if h.startswith("status:")), "")
            return _NOTE_MARKS.get(value.strip().strip("\"'").strip())
        head.append(l)
    return None


def _link_titles(cell: str) -> List[str]:
    """「할 일」 칸의 `[[노트]]` 링크들 → 노트 제목들."""
    return [m.split("|")[0].split("#")[0].split("/")[-1].strip() for m in _NOTE_LINK_RE.findall(cell)]


def _unlinked(cell: str) -> str:
    """「할 일」 칸의 글에서 `[[노트|보일 글]]`은 보일 글로, `[[노트]]`는 노트 이름으로 바꾼 글."""
    return _NOTE_LINK_RE.sub(lambda m: m[1].partition("|")[2].strip() or _link_titles(m[0])[0], cell)


def _links_mark(titles: List[str], note_status) -> str:
    """노트 제목들 → 합친 표식. 제목이 없거나 못 읽은 노트가 하나라도 있으면 ❔."""
    marks = [note_status(t) or "❔" for t in titles]
    return _group_mark(marks) if marks and "❔" not in marks else "❔"


def track_marks(text: str) -> Tuple[Dict[str, str], int]:
    """지휘 장부 글 → (트랙 이름 → 표식, 못 읽은 줄 수). 그 이름의 마지막 여는 줄이 안 닫혔으면 🟡, 닫혔으면 ✅.
    그만둔(dropped) 여는 줄은 없던 것으로 보고, 그런 줄만 있는 이름은 ⬜. 장부에 없는 이름은 넣지 않는다."""
    opened: List[Tuple[int, str]] = []
    closed: Dict[int, bool] = {}  # 여는 줄 번호 → 그만뒀나
    bad = 0
    for line in text.split("\n"):
        if not line.strip():
            continue
        try:
            x = json.loads(line)
        except (ValueError, RecursionError):
            x = None
        if not isinstance(x, dict):
            bad += 1
        elif x.get("종류") == "트랙":
            num, name, closes = x.get("번호"), x.get("트랙"), x.get("닫는 줄")
            if type(num) is not int or not isinstance(name, str) or ("닫는 줄" in x and type(closes) is not int):
                bad += 1
            elif "닫는 줄" in x:
                closed[closes] = x.get("할 일 처리") == "dropped"
            else:
                opened.append((num, name))
    marks: Dict[str, str] = {}
    for num, name in opened:
        if closed.get(num):
            marks.setdefault(name, "⬜")
            continue
        marks[name] = "✅" if num in closed else "🟡"
    return marks, bad


def parse_progress(text: str, note_status, track_status=None) -> dict:
    """순서 파일 글 → {"title", "done", "total", "steps": [[칸, …], …], "side": [칸, …]}.
    칸은 {"label", "mark", "sub", "notes": 노트 제목들, "track": 「트랙」 칸 값이나 "",
    "todo": 링크 괄호를 벗긴 「할 일」 글(묶은 칸은 "")}. 하위 줄을 묶은 칸에는 "parts"(줄마다 sub 없는 칸)도 있다.
    「## 지금 하는 묶음 — 이름 (설명)」 아래 첫 표를 읽는다. 칸 이름은 「짧은 이름」 칸, 비었으면 순서 칸 글자.
    total은 steps의 개수, done은 모든 칸이 ✅인 step의 개수다.
    순서 값이 같은 줄은 같은 step에 모인다(같이 도는 일). 이름 없는 `2~7`은 step 여섯, 이름이 있으면 하나다.
    `6b` · `6e-2`는 숫자 6 칸의 하위(sub = [끝, 전체]), 숫자로 시작하지 않는 순서(`D17`)는 side. 못 읽으면 {"why": 이유}.
    「단계」 · 「트랙」 칸은 없어도 된다. 묶은 칸의 이름은 하위 줄 가운데 「단계」가 찬 첫 값이고, 없으면 첫 줄의 이름이다.
    「트랙」 칸은 백틱을 벗겨 읽고, 트랙 이름 꼴이 아니면 빈 칸으로 본다.
    표식은 「트랙」 칸이 찼으면 track_status(트랙 이름), 비었으면 「할 일」 칸의 `[[노트]]` 링크마다 note_status(노트 제목)에서 온다.
    둘 다 표식 | None을 낸다. None은 ❔."""
    lines = str(text or "").splitlines()
    start = next((i for i, l in enumerate(lines) if _PROGRESS_HEAD_RE.match(l.strip())), None)
    if start is None:
        return {"why": "묶음 제목이 없음"}
    title = _PROGRESS_HEAD_RE.match(lines[start].strip()).group(1).split(" (")[0].strip()
    rows: List[List[str]] = []
    for l in lines[start + 1:]:
        s = l.strip()
        if s.startswith("## "):
            break
        if s.startswith("|"):
            rows.append(_table_cells(s))
        elif rows:
            break
    if len(rows) < 3 or not rows[0] or rows[0][0] != "순서" or "할 일" not in rows[0]:
        return {"why": "표를 못 읽음"}
    todo_col = rows[0].index("할 일")

    def named(r: List[str], head: str) -> str:
        """그 머리의 칸 글. 칸이 없거나 비었으면(빈 칸을 적는 꼴 포함) ""."""
        col = rows[0].index(head) if head in rows[0] else len(r)
        value = r[col] if col < len(r) else ""
        return "" if value in ("—", "-") else value

    steps: List[List[dict]] = []
    by_order: Dict[str, List[dict]] = {}  # 순서 값 → step(같이 도는 일)
    subs: Dict[str, dict] = {}  # 숫자 → 하위 줄을 묶은 칸
    side: List[dict] = []
    for r in rows[2:]:  # 머리 · 구분 줄 다음
        order = r[0] if r else ""
        todo = r[todo_col] if todo_col < len(r) else ""
        notes = _link_titles(todo)
        name, track = named(r, "짧은 이름"), named(r, "트랙").strip("` ")
        if not _TRACK_CELL_RE.fullmatch(track):
            track = ""  # 「지휘가 직접」처럼 트랙 이름이 아닌 글은 빈 칸이다
        if track:
            mark = (track_status(track) if track_status else None) or "❔"
        else:
            mark = _links_mark(notes, note_status)
        cell = {"label": name or order, "mark": mark, "sub": None, "notes": notes, "track": track, "todo": _unlinked(todo)}
        rng = re.fullmatch(r"(\d+)~(\d+)", order)
        sub = re.fullmatch(r"(\d+)[a-z](?:-\d+)?", order)
        if not re.match(r"\d", order):
            side.append(cell)
        elif rng and 0 <= int(rng.group(2)) - int(rng.group(1)) < _PROGRESS_RANGE_MAX:
            steps += [[cell]] if name else [[{**cell, "label": str(n)}] for n in range(int(rng.group(1)), int(rng.group(2)) + 1)]
        elif sub:
            g = subs.get(sub.group(1))
            if g is None:
                g = subs[sub.group(1)] = {"label": name or sub.group(1), "stage": "", "todo": "", "parts": []}
                steps.append([g])
            g["stage"] = g["stage"] or named(r, "단계")
            g["parts"].append({k: v for k, v in cell.items() if k != "sub"})
        else:
            if order not in by_order:
                steps.append(by_order.setdefault(order, []))
            by_order[order].append(cell)
    if not steps and not side:
        return {"why": "표를 못 읽음"}
    for g in subs.values():
        marks = [c["mark"] for c in g["parts"]]
        g["label"] = g.pop("stage") or g["label"]
        g["mark"] = _group_mark(marks)
        g["sub"] = [marks.count("✅"), len(marks)]
        g["notes"], g["track"] = [t for c in g["parts"] for t in c["notes"]], ""  # 트랙은 parts에서 본다
    return {"title": title, "total": len(steps), "done": sum(all(c["mark"] == "✅" for c in s) for s in steps),
            "steps": steps, "side": side}


# ---- 상태판의 줄: 차례를 달아 모으고, 칸 높이를 넘으면 차례가 큰 것부터 뺀다 (입출력 없음) ----

# 큰 것부터 뺀다. 급한 줄(ROW_KEEP)은 다른 줄이 다 빠진 뒤에도 넘칠 때만 「급한 것 n개 더」로 준다
ROW_BLANK, ROW_BAND, ROW_DOING, ROW_REST, ROW_SIDE, ROW_REPO, ROW_TRACK, ROW_HOME, ROW_KEEP = 8, 7, 6, 5, 4, 3, 2, 1, 0


@dataclass
class Task:
    """막대 한 칸의 작업."""
    name: str  # 맨글. 모르면 TASK_UNKNOWN
    status: str
    at: Optional[float] = None  # 지금 상태가 된 때. 모르면 None


@dataclass
class Row:
    """상태판 한 줄. text는 폭에 맞춘 글(색 포함)."""
    order: int
    text: str
    name: str = ""  # 뺐을 때 트랙 제목 줄 끝에 적을 이름. ""이면 적지 않는다
    bare: str = ""  # 레포 제목이 빠졌을 때 대신 쓸 글. ""이면 text를 그대로 쓴다
    head: bool = False  # 트랙 묶음의 제목. 뺀 줄의 이름을 이 줄 끝에 적는다
    named: bool = False  # 이름 칸이 있는 트랙 줄. 이것이 남아 있어야 제목에 칸 안내를 붙인다
    part: int = 0  # 빈 줄로 나눈 몇째 덩이인가(fit_rows가 적는다)
    tasks: Sequence[Task] = ()  # 막대 줄이면 칸마다의 작업. 막대에 그린 차례 그대로다


def _spaced(rows: List[Row], height: Optional[int]) -> List[Row]:
    """덩이 사이에 빈 줄을 넣는다. 자리가 모자라면 위에서부터 들어가는 만큼만 넣는다."""
    spare = len(rows) if height is None else height - len(rows)
    out: List[Row] = []
    for i, r in enumerate(rows):
        if i and spare > 0 and r.part != rows[i - 1].part:
            out.append(Row(ROW_BLANK, ""))
            spare -= 1
        out.append(r)
    return out


def fit_rows(rows: List[Row], width: int, height: Optional[int]) -> List[Row]:
    """줄 목록 → 높이에 맞춘 줄 목록. n째 것이 화면의 n째 줄이다. 다 들어갈 때까지만 차례가 큰 것부터, 같은 차례면 아래 것부터 뺀다.
    레포 제목은 한꺼번에 뺀다. 하나만 남기면 뒤 트랙이 그 레포의 것으로 읽힌다."""
    kept: List[Row] = []
    part = 0
    for r in rows:
        if r.order == ROW_BLANK:
            part += 1
        else:
            kept.append(replace(r, part=part))
    if height is None:
        return _spaced([replace(r, text=_track_head(r.text, kept, [], width)) if r.head else r for r in kept], None)
    hidden: List[str] = []
    more = 0  # 뺀 트랙 수

    def whole() -> List[Row]:
        """남은 줄에 「트랙 n개 더」를 끼운 것. 트랙이 다 빠졌으면 제목의 수로 안다."""
        at = max((i for i, r in enumerate(kept) if r.order == ROW_TRACK), default=None)
        if not more or at is None:
            return kept
        return kept[:at + 1] + [replace(kept[at], text=_fit(f"  트랙 {more}개 더", width))] + kept[at + 1:]

    while len(whole()) > height and any(r.order != ROW_KEEP for r in kept):
        top = max(r.order for r in kept)
        if top == ROW_REPO:
            kept = [replace(r, text=r.bare or r.text) for r in kept if r.order != ROW_REPO]
            continue
        out = kept.pop(max(i for i, r in enumerate(kept) if r.order == top))
        more += top == ROW_TRACK
        if out.name and out.name not in hidden:
            hidden.insert(0, out.name)
    out = [replace(r, text=_track_head(r.text, kept, hidden, width)) if r.head else r for r in whole()]
    if len(out) <= height:
        return _spaced(out, height)
    shown = out[:max(height - 1, 0)]
    return shown + [Row(ROW_KEEP, _fit(f"  급한 것 {len(out) - len(shown)}개 더", width))][:max(height, 0)]


def _track_head(text: str, kept: List[Row], hidden: List[str], width: int) -> str:
    """트랙 묶음의 제목 뒤에 칸 안내와 뺀 줄의 이름을 흐리게 붙인다. 둘 다 안 들어가면 안내를 뺀다."""
    note = "숨김: " + ", ".join(hidden) if hidden else ""
    guided = _with_columns(text, width - (2 + display_width(note) if note else 0)) if any(r.named for r in kept) else text
    return _with_note(guided, note, width) if note else guided


def _with_columns(text: str, width: int) -> str:
    """트랙 제목 뒤에 칸 안내를 흐리게 붙인다. 다 안 들어가면 안 붙인다."""
    return text + "  " + _sgr(DIM, LABEL_TRACK_COLUMNS) if display_width(_plain(text) + LABEL_TRACK_COLUMNS) + 2 <= width else text


def _with_note(text: str, note: str, width: int) -> str:
    """줄 끝에 흐린 글을 붙인다. 들어갈 자리가 좁으면 줄이고, 거의 없으면 안 붙인다."""
    room = width - display_width(_plain(text)) - 2
    return text + "  " + _sgr(DIM, _fit(note, room)) if room >= _FILL_MIN else text


def _squeeze(head, body, tail, width: int) -> str:
    """폭을 넘으면 가운데 글을 줄인다. 앞의 이름과 뒤의 번호는 되도록 남긴다."""
    head, body, tail = _plain(head), _plain(body), _plain(tail)
    return _fit(head + _fit(body, max(4, width - display_width(head) - display_width(tail))) + tail, width)


def track_merged(ledger, names) -> bool:
    """장부 현황에서 이름이 names 가운데 하나인 트랙이 도는 중이고 PR이 하나 이상이고 모두 머지됐나. 모르면 False."""
    try:
        return bool(ledger["ok"]) and any(
            x["트랙"] in names and x["PR"]["ok"] and x["PR"]["items"] and all(p["상태"] == "MERGED" for p in x["PR"]["items"])
            for x in ledger["state"]["도는 트랙"]["items"])
    except Exception:  # noqa: BLE001 — 장부가 없거나 결과 꼴이 다르면 「쉼」으로 보인다
        return False


def _now_steps(steps: List[List[dict]]) -> List[bool]:
    """단계마다 지금 단계인가: 🟡인 칸이 있는 단계. 하나도 없으면, 안 끝난 첫 단계에 ❔인 칸이 있을 때 그 단계(모르는 단계도 「남은 순서」에서 하위 줄을 펴 보이게)."""
    now = [any(c["mark"] == "🟡" for c in step) for step in steps]
    if not any(now):
        i = next((i for i, step in enumerate(steps) if any(c["mark"] != "✅" for c in step)), None)
        if i is not None:
            now[i] = any(c["mark"] == "❔" for c in steps[i])
    return now


def _known_name(cell: dict) -> str:
    """칸의 이름. 상태를 모르면 뒤에 「모름」을 붙인다."""
    return _plain(cell["label"]) + (" 모름" if cell["mark"] == "❔" else "")


def _order_unknown(progress: dict, width: int) -> str:
    """순서 파일을 못 읽었을 때의 한 줄."""
    return _squeeze("순서 모름: ", progress["why"], "", width)


# ---- 지휘 장부 현황 그리기 (입출력 없음). 상태는 플러그인의 `state --json`이 가르고 여기서는 다시 판정하지 않는다 ----

_LEDGER_UNKNOWN = "막힌 것 · 부탁 · 약속 모름"
_PR_WORDS = {"OPEN": "열림", "MERGED": "머지됨", "CLOSED": "닫힘"}


def _track_note(x: dict) -> str:
    """도는 트랙 하나 → 이름 줄 끝에 붙일 글: 머지 안 된 PR과 할 일을 못 읽은 것. 없으면 ""."""
    pr = x["PR"]
    many = len({p["레포"] for p in pr["items"]}) > 1
    parts = [f"{p['레포'] if many else ''}#{p['번호']} {_PR_WORDS.get(p['상태'], p['상태'])}"
             for p in pr["items"] if p["상태"] != "MERGED"]
    parts += [] if x["할 일"]["ok"] else ["할 일 모름"]
    return _plain(" · ".join(parts))


def _pr_turn(x: dict) -> str:
    """도는 트랙 하나 → 지금 몇 번째 PR인가: 머지된 PR 수 + 1."""
    pr = x["PR"]
    return f"PR {sum(p['상태'] == 'MERGED' for p in pr['items']) + 1}" if pr["ok"] else "PR 모름"


def _running_tracks(state: dict) -> Dict[str, Tuple[str, str]]:
    """장부 「도는 트랙」 이름 → (몇 번째 PR, 이름 줄 끝에 붙일 글)."""
    return {x["트랙"]: (_pr_turn(x), _track_note(x)) for x in state["도는 트랙"]["items"]}


def running_names(ledger: Optional[dict]) -> Tuple[List[str], bool]:
    """장부 「도는 트랙」의 이름들과, 그 목록을 믿을 수 있나. 마지막 읽기가 실패했거나 장부가 없거나 그 칸을 못 읽었으면 믿지 않는다."""
    try:
        state = ledger["state"]
        cell = state["도는 트랙"]
        return [x["트랙"] for x in cell["items"] if isinstance(x["트랙"], str)], bool(ledger["ok"] and state["장부"]["있음"] and cell["ok"])
    except Exception:  # noqa: BLE001 — 장부가 없거나 결과 꼴이 다르면 아무것도 못 잇는다
        return [], False


def link_ledger(tracks: Dict[str, Tuple[List[str], str, str]], names) -> Dict[str, str]:
    """칸의 트랙 → 장부 이름. tracks의 값은 (트랙 이름들, 레포 이름을 뗀 폴더 이름, feature/를 뗀 브랜치 이름).
    이름 → 폴더 → 브랜치 차례로 글자가 같은 것을 찾고, 서로 하나씩만 맞을 때 잇는다. 여럿이 맞은 것은 뒤 차례에서도 쓰지 않는다."""
    out: Dict[str, str] = {}
    free, left = set(tracks), {n for n in names if n}
    for keys in (lambda v: v[0], lambda v: [v[1]], lambda v: [v[2]]):
        hits = [(track, name) for track in free for name in left if name in keys(tracks[track])]
        for track, name in hits:
            if sum(track == t or name == n for t, n in hits) == 1:
                out[track] = name
        free -= {track for track, _ in hits}
        left -= {name for _, name in hits}
    return out


def ledger_topic(ledger: Optional[dict], names, at: float) -> Optional[str]:
    """이름이 names 가운데 하나인 트랙을 연 줄의 글. 트랙 이름은 다시 쓰이므로 at 전에 연 끝난 트랙 가운데 마지막 것을 보고,
    그것이 닫힌 뒤의 일이고 같은 이름의 도는 트랙이 있으면 도는 트랙의 글이다. 결과나 칸이 없으면(옛 플러그인) None."""
    state = (ledger or {}).get("state") or {}

    def cell(name: str) -> List[dict]:
        return [x for x in (state.get(name) or {}).get("items") or [] if x.get("트랙") in names]

    try:
        running = next((x["글"] for x in cell("도는 트랙")), None)
        ended = [(start, _epoch_of(x["닫은 시각"]), x["글"]) for x in cell("끝난 트랙")
                 for start in [_epoch_of(x["시각"])] if start is not None and start <= at]
        if not ended:
            return running
        _, end, text = max(ended, key=lambda e: e[0])
        return running if running and end is not None and at > end else text
    except (AttributeError, KeyError, TypeError):
        return None


def own_asks(state: dict) -> List[dict]:
    """지휘 대기로 셀 부탁. 「실수」가 있는 부탁은 실수노트 탭에 그 실수의 줄이 있어 뺀다."""
    return [x for x in state["남은 부탁"]["items"] if "실수" not in x]


def ledger_rows(ledger: Optional[dict], width: int) -> Tuple[List[Row], str]:
    """BoardLoop의 장부 현황 {ok, why, at, state} → (맨 위에 둘 줄, 「칸 없는 트랙 모름 …」 글이나 ""). 지휘 설정이 없으면(None) 빈 것."""
    if ledger is None:
        return [], ""
    try:
        return _ledger_rows(ledger, width)
    except Exception:  # noqa: BLE001 — 플러그인의 결과 꼴이 바뀌어도 상태판의 나머지는 보인다
        return _ledger_failed("결과 꼴이 다름", width), ""


def _ledger_failed(why, width: int) -> List[Row]:
    head, tail = "⚠ 장부 못 읽음: ", " · " + _LEDGER_UNKNOWN
    room = width - display_width(head) - display_width(tail)
    if room >= min(12, display_width(_plain(why))):
        return [Row(ROW_KEEP, _squeeze(head, why, tail, width))]
    return [Row(ROW_KEEP, _squeeze(head, why, "", width)), Row(ROW_KEEP, _fit(_LEDGER_UNKNOWN, width))]


def _ledger_items(model: dict, name: str) -> Tuple[List[dict], bool]:
    """장부 현황의 칸 하나 → (항목들, 다 읽었나). 장부가 아직 없으면 0개로 안다. 한 번도 못 읽었거나 꼴이 다르면 ([], False).
    「트랙」이 글이 아닌 항목은 트랙을 모르는 것으로 본다."""
    try:
        state = model["ledger"]["state"]
        items = [x for x in state[name]["items"] if isinstance(x, dict)]
        known = bool(state[name]["ok"] or not state["장부"]["있음"])
    except (KeyError, TypeError):
        return [], False
    return [x if isinstance(x.get("트랙"), str) else dict(x, 트랙=None) for x in items], known


def _stuck_age(x: dict, at) -> str:
    """막힌 것이 기다린 시간 「 · 3시간」. 「시각」이 없는 결과면 ""."""
    since = _epoch_of(x.get("시각"))
    return " · " + wait_age((at - since) / 60) if since is not None and _num(at) else ""


def _ledger_rows(ledger: dict, width: int) -> Tuple[List[Row], str]:
    state = ledger.get("state")
    if ledger["ok"] is None:
        return [Row(ROW_SIDE, _fit("장부 읽는 중", width), "장부 읽는 중")], ""
    top: List[Row] = []
    if not ledger["ok"]:
        if state is None:
            return _ledger_failed(ledger["why"], width), ""
        day = datetime.fromtimestamp(ledger["at"])
        read_at = day.strftime("%H:%M" if day.date() == datetime.now().date() else "%m-%d %H:%M")
        top.append(Row(ROW_KEEP, _squeeze("⚠ 장부 못 읽음: ", ledger["why"], f" ({read_at}에 읽은 값)", width)))
    if not state["장부"]["있음"]:
        return top + [Row(ROW_SIDE, _fit("장부 아직 없음", width), "장부 아직 없음")], ""

    def unknown(name: str, label: str = "") -> List[str]:
        """그 칸을 못 읽었으면 「이름 모름 (이유)」."""
        return [] if state[name]["ok"] else [_plain(f"{label or name} 모름 ({state[name]['why']})")]

    lacking, unread = state["볼트에 덜 적음"]["items"], state["못 읽은 줄"]["items"]
    more = " 외" if len(lacking) > 1 else ""
    vault = [f"볼트에 덜 적음 {len(lacking)} ({_plain(lacking[0]['트랙'])}{more})"] if lacking else []
    bad = [f"못 읽은 줄 {sum(x['개수'] for x in unread)} ({', '.join(_plain(x['어디']) for x in unread)})"] if unread else []
    top += [Row(ROW_KEEP, _fit(x, width)) for x in unknown("막힌 것") + unknown("날짜 지남", LABEL_DUE)]
    for name, texts in (("볼트에 덜 적음", vault), ("못 읽은 줄", bad)):
        top += [Row(ROW_SIDE, _fit(x, width), name) for x in texts + unknown(name)]
    _running_tracks(state)  # 도는 트랙의 꼴이 다르면 여기서 멈춰 「결과 꼴이 다름」으로 보인다. 그리는 일은 track_groups가 한다
    return top, "".join(unknown("도는 트랙", "칸 없는 트랙"))


def pick_phase(entries) -> Optional[dict]:
    """(수정 시각, index.json 글) 목록 → 단계 칸이 보일 phase의 parse_phase 결과.
    안 끝난 것 중 수정 시각 최신, 없으면 전부 중 최신. 고를 것이 없으면 None."""
    parsed = [(mtime, p) for mtime, p in ((m, parse_phase(t)) for m, t in entries or []) if p is not None]
    if not parsed:
        return None
    pool = [x for x in parsed if not x[1]["complete"]] or parsed
    return max(pool, key=lambda x: x[0])[1]


def phase_text(entries) -> str:
    """(수정 시각, index.json 글) 목록 → 트랙 줄 단계 칸 글."""
    if not entries:
        return "-"
    p = pick_phase(entries)
    if p is None:
        return "단계 ?"
    return f"{progress_bar(p['done'], p['total'])} {p['done']}/{p['total']} {p['current']}".rstrip()


def phase_blocked(text: str) -> List[str]:
    """index.json 글 → blocked step마다 사유(앞뒤 공백 뗌, 비었으면 「사유 없음」). 깨졌거나 steps가 없으면 []."""
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return []
    steps = data.get("steps") if isinstance(data, dict) else None
    if not isinstance(steps, list):
        return []
    out = []
    for s in steps:
        if isinstance(s, dict) and s.get("status") == "blocked":
            out.append(str(s.get("blocked_reason") or "").strip() or "사유 없음")
    return out


_PHASE_HEAD_RE = re.compile(r"[▓░]+ \d+/\d+")


def sidebar_step(phase: str, minutes: int) -> str:
    """사이드바 $step 글: 막대 · 완료/전체 · 몇 분째. step 이름은 뺀다(기본 폭 26칸에서 잘려서).
    몇 분째는 상태판 트랙 줄 「n분」과 같은 값이다. 단계를 못 읽으면 몇 분째만."""
    parts = str(phase or "").split(" ")
    head = " ".join(parts[:2])
    if len(parts) >= 2 and _PHASE_HEAD_RE.fullmatch(head):
        return f"{head} {minutes}분"
    return f"{minutes}분"


SIDEBAR_W = 26  # herdr 사이드바 기본 폭


def sidebar_label(ws_label, session, name) -> str:
    """사이드바 칸 이름 「워크스페이스:세션 이름」. 세션 이름은 터미널 제목(Claude 세션 이름),
    없으면 herdr 이름, 그것도 없으면 claude. 워크스페이스 label이 없으면 세션 이름만. 폭을 넘으면 자른다."""
    who = _plain(session or "").strip() or _plain(name or "").strip() or "claude"
    ws = _plain(ws_label or "").strip()
    return _fit(f"{ws}:{who}" if ws else who, SIDEBAR_W)


_BLOCKED_WORD = "🔴 승인 창"


# 두 칸과 모든 탭이 같이 쓰는 색 한 벌. 터미널의 기본 색 번호만 쓴다
BOLD, DIM, REVERSE, RED, YELLOW, BLUE = 1, 2, 7, 31, 33, 34


def _sgr(code: int, s: str) -> str:
    """글 조각에 색 신호를 입히고 끝에서 끈다. 칸 폭에 맞춘 맨글에만 쓴다(신호는 폭으로 세지 않는다)."""
    return f"\x1b[{code}m{s}\x1b[0m" if s else s


WORD_WORKING, WORD_SHELL, WORD_USER, WORD_IDLE, WORD_ENDED = "일하는 중", "명령 도는 중", "답 기다림", "쉼", "끝남"
WORD_STALLED, WORD_HELD, WORD_NO_PANE, WORD_STUCK = "멈춤", "대기", "칸 없음", "막힘"  # 트랙을 묶을 때(track_groups)만 붙인다
# 화면에 쓰는 말. 급한지 · 색 · 차례는 위의 상태값으로 가르고, 화면에 쓰는 마지막 자리에서만 screen_word로 한 번 바꾼다.
# 두 번 거치면 안 된다: 「쉼」이 「멈춤」을 지나 「오래 멈춤」이 된다
_SCREEN_WORDS = {WORD_WORKING: "진행 중", WORD_USER: "응답 대기", WORD_IDLE: "멈춤", WORD_STALLED: "오래 멈춤"}
LABEL_TURN, LABEL_DUE, LABEL_NOW, LABEL_REST = "내 차례", "기한", "지금", "빈 워크트리"
LABEL_READY, LABEL_LATER, LABEL_DATED = "바로 가능", "나중에", "날짜를 정해 둔 것"
LABEL_AGAIN = "재발"
LABEL_NO_PLAN, LABEL_PLANNED, LABEL_TRIAL, LABEL_RULE_ONLY = f"{LABEL_AGAIN} · 방법 못 정함", "고칠 예정", "고치고 확인 중", "규칙만 적음"
LABEL_SIDE = "그 밖"  # 순서 밖 일
LABEL_NO_REPO, LABEL_NO_ROLE = "레포 모름", "모름"
LABEL_TRACK_COLUMNS = "영역 · 하는 일"  # 트랙 줄의 맨 앞 두 칸이 무엇인지
_KIND_LABEL = {"temp": "임시", "phase": "phase"}  # 영역 워크트리는 영역만 쓴다
_CONDUCTOR_WORD = {"idle": WORD_IDLE, "done": WORD_IDLE, "working": WORD_WORKING, "blocked": "승인 창"}
PHASE_CLOSING = "마무리"  # 이 브랜치가 만든 단계 묶음을 지운 뒤의 단계 글


def screen_word(word: str) -> str:
    """상태값 → 화면의 말. 표에 없으면 그대로 쓴다."""
    return "상태 모름" if word == "?" else _SCREEN_WORDS.get(word, word)


def track_words(panes: List[dict]) -> List[str]:
    """트랙 칸들 → 칸마다 상태말. 화면에만 쓰고 깨우기 판정(Board)에는 쓰지 않는다.
    칸: {track, role, state(herdr), session(Claude 상태 파일 값 또는 None), stopped, asked(열린 질문), ended(끝난 트랙인가)}.
    사용자를 기다린다는 말은 승인 창이나 열린 질문이 있을 때만 쓴다. 근거가 없으면 「쉼」, 끝난 트랙이면 「끝남」."""
    def base(p: dict) -> Optional[str]:
        if p.get("state") == "blocked":
            return _BLOCKED_WORD
        if p.get("state") == "working" or p.get("session") == "busy":
            return WORD_WORKING
        return WORD_SHELL if p.get("session") == "shell" else None

    bases = [base(p) for p in panes]
    out = []
    for i, p in enumerate(panes):
        word = bases[i]
        if word is None and p.get("stopped"):
            word = WORD_USER
        if word is None:
            mate = next((q for j, q in enumerate(panes) if j != i and q.get("track") == p.get("track")
                         and bases[j] in (WORD_WORKING, WORD_SHELL)), None)
            if mate is not None:
                word = f"{_ROLE_LABEL.get(mate.get('role'), '다른 칸')} 기다림"
        if word is None and p.get("asked"):
            word = WORD_USER
        rest = WORD_ENDED if p.get("ended") else WORD_IDLE
        out.append(word or (rest if p.get("state") in ("idle", "done") else "?"))
    return out


def _short_track(track: str, prefixes) -> str:
    for p in prefixes or []:
        if track.startswith(p + "-") and len(track) > len(p) + 1:
            return track[len(p) + 1:]
    return track


def _hhmm(epoch) -> str:
    return datetime.fromtimestamp(epoch).strftime("%H:%M") if epoch is not None else "-"


def _fold(parts: List[str], width: int, sep: str = " · ") -> List[str]:
    """sep 단위로 칸 너비에 맞춰 여러 줄로 접는다. 색을 입힌 글은 width에 맞춰 잘라서 넘긴다."""
    out: List[str] = []
    for part in parts:
        if out and display_width(_plain(out[-1] + sep + part)) <= width:
            out[-1] += sep + part
        else:
            out.append(part if "\x1b" in part else _fit(part, width))
    return out


def _mem_text(use) -> str:
    """세션 하나의 {mem: 바이트} → 「0.5G」. 못 읽었으면 「모름」."""
    return f"{use['mem'] / 2**30:.1f}G" if isinstance(use, dict) and _num(use.get("mem")) else "모름"


def _rpad(s: str, w: int) -> str:
    """오른쪽 맞춤."""
    s = _fit(s, w)
    return " " * (w - display_width(s)) + s


_PHASE_TEXT_RE = re.compile(r"[▓░]+ (\d+/\d+)(?: (.*))?")
_ROLE_W = 4
_STATE_W = 19  # 칸 줄의 상태말(왼쪽)과 시간(오른쪽)이 같이 쓰는 폭
_PANE_PHASE_KEEP = 14  # 단계 열이 이보다 좁아지면 메모리, CPU 차례로 뺀다
_PANE_PHASE_MIN = 6  # 둘을 다 빼도 단계 열이 이보다 좁으면 단계도 뺀다


def _state_cell(word: str, age: str, w: int) -> tuple:
    """상태값의 화면 말은 왼쪽, 시간은 오른쪽에 둔 _columns의 칸 하나. 좁으면 말을 줄인다."""
    said = screen_word(word)
    text = _pad(said, max(1, w - display_width(age) - bool(age))) + (" " + age if age else "")
    color = RED if word == _BLOCKED_WORD else BLUE if word == WORD_WORKING else DIM if word == WORD_ENDED else 0
    return text, w, "<", (lambda cut: cut.replace(said, _sgr(color, said), 1)) if color else 0


def _pane_line(t: dict, width: int) -> str:
    """트랙 칸 하나 → 표 한 줄 「    검증  멈춤   20분  단계 이름   0% 0.1G」. 좁으면 뒤의 것부터(메모리 → CPU → 단계) 뺀다."""
    phase = _plain(t.get("phase") or "-")
    m = _PHASE_TEXT_RE.fullmatch(phase)
    if m:
        phase = m.group(2) or ""  # 끝난 수는 이름 줄에 있다
    elif phase in ("-", "단계 ?"):
        phase = "단계 모름"
    use = t.get("use")
    cpu = f"{use['cpu']:.0f}%" if isinstance(use, dict) and _num(use.get("cpu")) else "모름"
    room = width - (4 + _ROLE_W + 2 + _STATE_W) - 2  # 단계 열과 그 뒤
    tail = [(f"{cpu} {_mem_text(use)}", 10), (cpu, 4)]
    while tail and room - 2 - tail[0][1] < _PANE_PHASE_KEEP:
        tail.pop(0)
    room -= 2 + tail[0][1] if tail else 0
    cells = [(_ROLE_LABEL.get(t.get("role"), "-"), _ROLE_W, "<", DIM),
             _state_cell(_plain(t.get("word") or "?"), wait_age(t.get("minutes", 0)), max(8, min(_STATE_W, _STATE_W + room + 2)))]
    if room >= _PANE_PHASE_MIN:
        cells += [(phase, room, "<", 0)] + [(text, w, ">", DIM) for text, w in tail[:1]]
    return _columns(cells, width, indent=4)


@dataclass
class TrackGroup:
    """트랙 하나. 상태판과 「트랙」 탭이 같이 쓴다."""
    kind: str  # "urgent"(막힘 · 답 기다림 · 멈춤) · "run" · "away"(칸 없음) · "held"(대기)
    track: str
    short: str
    name: str  # 제목. 없으면 짧은 이름
    panes: List[dict]  # 모형의 칸들. word는 상태값이다
    pr: str
    stage: str
    count: str  # 체크리스트의 끝난 수/전체. 체크리스트가 없으면 끝난 step/전체이고, 모르면 ""
    note: str  # 이름 줄 끝에 붙일 글: 칸 없음(급한 트랙만) · 장부 이름 못 찾음 · 머지 안 된 PR · 할 일 모름
    word: str  # 한 줄로 접었을 때의 상태값과 시간. 급한 트랙은 급한 까닭이다
    age: str
    names: Sequence[str] = ()  # 장부에서 찾을 이름들
    stuck: Sequence[str] = ()  # 장부 「막힌 것」의 글과 기다린 시간


def _urgency(g: TrackGroup) -> int:
    """작을수록 급하다: 막힘 · 승인 창 · 멈춤 → 답 기다림 → 나머지."""
    return 2 if g.kind != "urgent" else 1 if g.word == WORD_USER else 0


def _stage_pane(panes: List[dict]) -> Optional[dict]:
    """단계를 읽은 첫 칸. 없으면 None. 끝난 수와 step 이름을 같은 칸에서 읽으려고 따로 둔다."""
    return next((t for t in panes if _plain(t.get("phase") or "-") not in ("-", "단계 ?")), None)


def _track_stage(panes: List[dict]) -> Tuple[str, str]:
    """트랙의 칸들 → (단계, 끝난 step/전체). 단계를 읽은 첫 칸을 본다."""
    pane = _stage_pane(panes)
    if pane is None:
        return "단계 모름", ""
    phase = _plain(pane["phase"])
    m = _PHASE_TEXT_RE.fullmatch(phase)
    if m:
        done, total = map(int, m.group(1).split("/"))
        return ("리뷰" if 0 < total <= done else "구현"), m.group(1)
    return ("설계" if phase == "설계 중" else phase), ""


def track_groups(model: dict) -> List[TrackGroup]:
    """board.json 모형 → 급한 것부터 줄 세운 트랙들. 답을 기다리는 트랙은 막힌 트랙 뒤다. 나머지는 상태와 상관없이 모형의 차례다."""
    ledger, at = model.get("ledger"), model.get("at")
    listed = running_names(ledger)[1]
    try:
        running = _running_tracks(ledger["state"])
    except Exception:  # noqa: BLE001 — 장부가 없거나 결과 꼴이 다르다. 왜인지는 ledger_rows가 보인다
        running = {}
    stuck: Dict[Any, List[str]] = {}  # 장부 이름 → 막힌 것의 글들
    for x in _ledger_items(model, "막힌 것")[0]:
        stuck.setdefault(x.get("트랙"), []).append(_plain(x.get("글")) + _stuck_age(x, at))
    panes_of: Dict[str, List[dict]] = {}  # 트랙 → 칸들(처음 나온 순)
    for t in model.get("tracks") or []:
        if isinstance(t, dict):
            panes_of.setdefault(str(t.get("track") or ""), []).append(t)
    out: List[TrackGroup] = []
    shown: set = set()
    for track, panes in panes_of.items():
        short = _short_track(track, model.get("repo_prefixes"))
        linked = panes[0].get("ledger_track", False)
        # 옛 코드가 쓴 board.json에는 이은 이름이 없다. 트랙 이름과 짧은 이름으로 찾는다
        names = [track, short] if linked is False else [linked] if linked else []
        shown.update(names)
        pr, note = next((running[n] for n in names if n in running), ("PR 모름", ""))
        if linked is None and listed:
            note = "장부 이름 못 찾음"
        held = panes[0].get("held")
        held = held if _num(held) else None
        if held is None:  # 대기 전에 난 시간 초과는 멈춤으로 보지 않는다
            panes = [dict(t, word=WORD_STALLED) if t.get("timed_out") and t.get("word") in (WORD_IDLE, "?") else t for t in panes]
        words = [str(t.get("word") or "?") for t in panes]
        busy = next((i for w in (WORD_WORKING, WORD_SHELL) for i, x in enumerate(words) if x == w), None)
        whys = [text for n in names for text in stuck.get(n, [])]
        blocked = any(t.get("blocked") for t in panes) or bool(whys)
        asked = busy is None and any(t.get("asked", t.get("word") == WORD_USER) for t in panes)
        why = next((w for w, yes in ((_BLOCKED_WORD, _BLOCKED_WORD in words), (WORD_STUCK, blocked), (WORD_USER, asked),
                                     (WORD_STALLED, WORD_STALLED in words)) if yes), None)  # 급한 까닭
        kind = "urgent" if why else "run" if held is None else "held"
        lead = busy if busy is not None else next((i for i, t in enumerate(panes) if t.get("role") == "verify"), 0)
        if why in words:
            lead = words.index(why)
        age = wait_age(panes[lead].get("minutes", 0))
        if why == WORD_STUCK:
            age = ""
        elif kind == "held":
            age = wait_age((at - held) / 60) if _num(at) else "모름"
        word = why or (WORD_HELD if kind == "held" else words[lead])
        stage, count = _track_stage(panes)
        done, total = _checklist_count(_track_check(model, track))
        count = f"{done}/{total}" if total else count  # 트랙을 펴면 보이는 단계와 같은 수다
        out.append(TrackGroup(kind, track, _plain(short), _plain(next((t["title"] for t in panes if t.get("title")), "")) or _plain(short),
                              panes, pr, stage, count, note, _plain(word), age,
                              names, whys))
    for name, (pr, note) in running.items():
        if name not in shown:
            kind, word = ("urgent", WORD_STUCK) if name in stuck else ("away", WORD_NO_PANE)
            if kind == "urgent":
                note = " · ".join(x for x in (WORD_NO_PANE, note) if x)
            out.append(TrackGroup(kind, name, _plain(name), _plain(name), [], pr, "단계 모름", "", note, word, "",
                                  names=[name], stuck=stuck.get(name, [])))
    return sorted(out, key=_urgency)


def _worktree_rows(model: dict) -> List[Tuple[str, dict]]:
    """[(레포, 워크트리 줄)]. 못 읽었거나 옛 코드가 쓴 board.json이면 []."""
    try:
        return [(_plain(r["name"]), x) for r in model["worktrees"]["repos"] for x in r["rows"]]
    except (KeyError, TypeError):
        return []


def track_places(model: dict) -> Dict[str, Tuple[str, str, str]]:
    """트랙 → (레포, 영역, 종류의 말). 여기 없는 트랙은 레포를 모르는 것이다."""
    return {track: (repo, _plain(x.get("role")) or LABEL_NO_ROLE, _KIND_LABEL.get(x.get("kind"), ""))
            for repo, x in _worktree_rows(model) for track in x.get("tracks") or []}


def tracks_by_repo(model: dict) -> List[Tuple[Optional[str], List[TrackGroup]]]:
    """[(레포, 그 레포의 트랙들)]. 급한 트랙이 든 레포가 먼저고, 나머지는 모은 레포의 차례다. 레포를 모르는 트랙은 맨 끝에 None으로 묶는다."""
    places = track_places(model)
    order = list(dict.fromkeys(repo for repo, _ in _worktree_rows(model)))
    out: Dict[Optional[str], List[TrackGroup]] = {}
    for g in track_groups(model):
        out.setdefault(places[g.track][0] if g.track in places else None, []).append(g)
    return sorted(out.items(), key=lambda p: (True, 0, 0) if p[0] is None else (False, _urgency(p[1][0]), order.index(p[0])))


def _repo_tag(repo: str, repos: Sequence[str]) -> str:
    """레포를 가르는 말: 이름의 마디 가운데 다른 레포에 없는 것. 남는 것이 없으면 레포 이름 전체."""
    others = {part for r in repos if r != repo for part in r.split("-")}
    return "-".join(part for part in repo.split("-") if part not in others) or repo


def role_labels(model: dict, groups: List[TrackGroup], tagged: bool) -> Dict[str, str]:
    """트랙 → 「dotfiles 임시」. tagged면 다른 레포에도 있는 영역에 「plugin(shop)」처럼 레포를 가르는 말을 붙인다."""
    known = track_places(model)
    places = {g.track: known[g.track] for g in groups if g.track in known}
    repos = list(dict.fromkeys(repo for repo, _ in _worktree_rows(model)))
    homes: Dict[str, set] = {}
    for repo, role, _ in places.values():
        homes.setdefault(role, set()).add(repo)
    out = {g.track: LABEL_NO_REPO for g in groups}
    out.update({track: role + (f"({_repo_tag(repo, repos)})" if tagged and len(homes[role]) > 1 else "") + (f" {kind}" if kind else "")
                for track, (repo, role, kind) in places.items()})
    return out


_NAME_W = 20  # 이름 열의 폭. 더 긴 이름이 있고 자리가 남으면 넓힌다
_NAME_MIN = 14  # 이름 열이 이보다 좁아지면 뒤의 열을 뺀다
_NAME_LEAST = 4  # 이름 열이 이보다도 좁으면 이름을 빼고 영역과 상태말만 둔다


def _widest(texts) -> int:
    return max((display_width(x) for x in texts), default=0)


def _group_state(g: TrackGroup, wide: bool) -> str:
    """이름 줄 끝의 상태말. 시간은 넓은 칸에서, 기다리거나 멈춘 트랙에만 붙인다."""
    return screen_word(g.word) + (f" {g.age}" if wide and g.age and g.kind in ("urgent", "held") else "")


def _state_color(g: TrackGroup) -> int:
    if g.kind == "urgent":
        return YELLOW if g.word == WORD_USER else RED
    return DIM if g.kind in ("away", "held") or g.word == WORD_ENDED else BLUE if g.word == WORD_WORKING else 0


def _name_lines(groups: List[TrackGroup], roles: Dict[str, str], width: int, counted: bool) -> Tuple[List[str], bool]:
    """(트랙마다 이름 줄 「  영역  이름  단계  2/4   상태말」, 이름 칸이 있나). 폭이 모자라면 단계 → 이름 → 끝난 수 차례로 줄인다. counted가 거짓이면 끝난 수가 없다."""
    wide = width >= _WIDE_MIN
    states = [_group_state(g, wide) for g in groups]
    w = {"stage": _widest(g.stage for g in groups) if wide else 0, "count": _widest(g.count for g in groups) if counted else 0,
         "state": _widest(states)}
    role_w = min(_widest(roles[g.track] for g in groups), max(1, width - 4 - w["state"]))
    room = 0
    for key, least in (("", _NAME_MIN), ("stage", _FILL_MIN), ("count", 0)):
        if key:
            w[key] = 0
        room = width - 4 - role_w - sum(2 + x for x in w.values() if x)
        if room >= least:
            break
    name_w = room if room >= _NAME_LEAST else 0
    return [_columns([(roles[g.track], role_w, "<", 0), (g.name, name_w, "<", 0), (g.stage, w["stage"], "<", DIM),
                      (g.count, w["count"], "<", 0), (state, w["state"], "<", _state_color(g))], width)
            for g, state in zip(groups, states)], name_w > 0


def _reasons(panes: List[dict]) -> List[str]:
    """막힌 step의 사유들(처음 나온 순, 한 번씩)."""
    out: List[str] = []
    for t in panes:
        blocked = t.get("blocked")
        for why in blocked if isinstance(blocked, list) else []:
            why = _plain(why)  # 바깥 글: 제어 신호 · 줄바꿈을 지워 한 줄로
            if why not in out:
                out.append(why)
    return out


def _check_items(model: dict) -> List[dict]:
    """체크리스트들. 늦게 바뀐 것부터. 같은 이름이 또 있으면 twin이 참이다."""
    items = [i for i in (model.get("checklists") or {}).get("items") or [] if isinstance(i, dict)]
    seen = [_plain(i.get("name")) for i in items]
    items = [dict(i, twin=seen.count(name) > 1) for i, name in zip(items, seen)]
    return sorted(items, key=lambda i: i["updated_at"] if _num(i.get("updated_at")) else 0, reverse=True)


def _track_check(model: dict, track: str) -> dict:
    """그 트랙에 이어진 단계 있는 체크리스트 가운데 가장 늦게 바뀐 것. 없으면 {}."""
    return next((i for i in _check_items(model) if i.get("steps") and i.get("track") == track), {})


def _some_names(names: List[str], width: int) -> str:
    """이름들을 「 · 」로 잇는다. 넘치면 들어가는 만큼만 두고 「외 n개」를 붙인다. 첫 이름은 줄여서라도 둔다."""
    for n in range(len(names), 0, -1):
        more = f" 외 {len(names) - n}개" if n < len(names) else ""
        text = " · ".join(names[:n]) + more
        if display_width(text) <= width:
            return text
        if n == 1:
            return _fit(names[0], max(1, width - display_width(more))) + more
    return ""


def _doing_line(item: dict, width: int) -> str:
    """「지금」 줄: 체크리스트에서 하는 중인 줄. 없으면 ""."""
    steps = [_plain(x.get("step")) for x in item.get("steps") or [] if x.get("status") == "doing"]
    if not steps:
        return ""
    return _columns([(LABEL_NOW, _ROLE_W, "<", DIM), (_some_names(steps, width - _ROLE_W - 6), None, "<", 0)], width, indent=4)


# 상태 → (글자, 색, 흐리게). 줄 바닥에 붙는 글자(▂)는 아래 줄의 막대로 읽혀서 줄 가운데 글자를 쓴다
_BAND = {"done": ("━", BLUE, True), "doing": ("━━", BLUE, False), "waiting": ("━━", YELLOW, False)}


_BAND_INDENT = 4
_TASK_WORD = {"done": "끝남", "doing": "하는 중", "waiting": "기다림"}  # 없는 상태는 막대에서처럼 안 한 것으로 본다


def _band_cell(status: str) -> Tuple[str, int, bool]:
    return _BAND.get(status, ("─", 0, True))


def _band_width(states: List[str]) -> int:
    """막대가 차지하는 폭. 앞의 빈칸을 넣고 마지막 칸 뒤의 빈칸은 뺀다."""
    return _BAND_INDENT + sum(len(_band_cell(x)[0]) + 1 for x in states) - 1


def _progress_band(states: List[str], width: int, on: Optional[int] = None) -> str:
    """작업들의 상태 → 막대 한 줄. 작업 하나가 한 칸이다. 하는 중과 사용자를 기다리는 칸은 두 글자다.
    끝난 칸은 흐린 파랑, 하는 중은 파랑, 기다림은 노랑, 안 한 칸은 흐린 가는 선이다. 폭에 다 안 들어가면 "".
    on째 칸은 글자색과 바탕색을 뒤집는다."""
    if not states or _band_width(states) > width:
        return ""

    def paint(i: int, text: str, color: int, dim: bool) -> str:
        text = _sgr(color, text) if color else text
        text = _sgr(DIM, text) if dim else text
        return _sgr(REVERSE, text) if i == on else text

    return " " * _BAND_INDENT + " ".join(paint(i, *_band_cell(x)) for i, x in enumerate(states))


def _band_at(tasks: Sequence[Task], column: int) -> Optional[int]:
    """화면 열(1부터) → 막대의 몇째 작업인가. 막대 밖이면 None.
    칸 뒤의 빈 글자는 왼쪽 칸으로 본다. 옆으로 훑을 때 이름이 깜박이지 않는다."""
    if column <= _BAND_INDENT or column > _band_width([t.status for t in tasks]):
        return None
    end = _BAND_INDENT
    for i, t in enumerate(tasks):
        end += len(_band_cell(t.status)[0]) + 1
        if column <= end:
            return i
    return None


def _task_when(task: Task) -> str:
    """작업의 때. 안 끝난 것은 그때부터 지금 상태라 「부터」를 붙인다. 안 한 것 · 모르는 때 · 날짜가 안 되는 때는 ""."""
    if task.status not in _TASK_WORD or not _num(task.at):
        return ""
    try:
        when = datetime.fromtimestamp(task.at).strftime("%m-%d %H:%M")
    except (ValueError, OverflowError, OSError):
        return ""
    return when if task.status == "done" else when + "부터"


def _hover_line(tasks: Sequence[Task], on: int, width: int) -> str:
    """마우스를 올린 막대 줄: 올린 칸을 뒤집은 막대와 「이름 · 상태 · 때」.
    자리가 모자라면 때를 빼고, 이름을 줄이고, 상태를 빼고, 끝내 막대만 남긴다."""
    states = [t.status for t in tasks]
    band = _progress_band(states, width, on)
    if not band:
        return ""
    task, gap = tasks[on], "   "
    room = width - _band_width(states) - len(gap)
    word = " · " + _TASK_WORD.get(task.status, "안 함")
    when = _task_when(task)
    for text in ([task.name + word + " · " + when] if when else []) + [task.name + word]:
        if display_width(text) <= room:
            return band + gap + text
    left = room - display_width(word)
    if left >= _FILL_MIN:
        return band + gap + _fit(task.name, left) + word
    return band + gap + _fit(task.name, room) if room >= _FILL_MIN else band


TASK_UNKNOWN = "이름 모름"


def _step_names(g: TrackGroup, done: int, total: int) -> List[str]:
    """step 막대의 칸마다의 이름. 막대는 끝난 수만큼 앞에서부터 칠하므로, 이름과 칸의 짝을 믿을 수 없으면 모두 모름이다:
    안 끝난 step 뒤에 끝난 것이 있다 · 빈 이름이 있다 · 수가 다르다 · 이름이 없다(옛 코드가 쓴 board.json)."""
    steps = [x for x in (_stage_pane(g.panes) or {}).get("steps") or [] if isinstance(x, dict)]
    names = [_plain(x.get("name")).strip() for x in steps]
    if len(names) != total or not all(names) or [bool(x.get("done")) for x in steps] != [i < done for i in range(total)]:
        return [TASK_UNKNOWN] * total
    return names


def _track_tasks(model: dict, g: TrackGroup) -> List[Task]:
    """트랙의 막대에 그릴 작업들. 이름 줄의 끝난 수/전체(count)와 같은 자료다: 그만둔 것을 뺀 체크리스트,
    체크리스트가 없으면 step. step은 안 끝난 첫 것을 하는 중으로 본다. 수를 모르면 []."""
    if not g.count:
        return []
    tasks = [Task(_plain(x.get("step")).strip() or TASK_UNKNOWN, str(x.get("status")), x["at"] if _num(x.get("at")) else None)
             for x in _steps_of(_track_check(model, g.track)) if x.get("status") != "dropped"]
    if tasks:
        return tasks
    done, total = map(int, g.count.split("/"))
    states = (["done"] * done + ["doing"] + ["todo"] * total)[:total]
    return [Task(name, status) for name, status in zip(_step_names(g, done, total), states)]


def _rest_row(model: dict, width: int) -> List[Row]:
    """「빈 워크트리」 한 줄: 도는 트랙이 없는 영역 워크트리의 이름. 못 읽은 것은 「모름」이다."""
    cell = model.get("worktrees") or {}
    names = [_plain(x.get("name")) for _, x in _worktree_rows(model) if x.get("kind") == "role" and not x.get("tracks")]
    if not cell.get("ok"):
        why = "읽는 중" if cell and cell["ok"] is None else _plain(cell.get("why")) or "자료 없음"
        names = [f"모름 ({why})"]
    else:
        names += [f"{_plain(r.get('name'))} 모름" for r in cell.get("repos") or [] if not r.get("ok")]
    if not names:
        return []
    head = f"  {LABEL_REST}  "
    return [Row(ROW_REST, _sgr(DIM, _fit(head + _some_names(names, max(1, width - display_width(head))), width)))]


def _track_rows(model: dict, width: int) -> List[Row]:
    """레포 제목 → 트랙마다 이름 줄과 막대와 「지금」 줄. 레포를 모르는 트랙은 제목 없이 맨 끝이다."""
    parts = tracks_by_repo(model)
    groups = [g for _, gs in parts for g in gs]
    texts, named = _name_lines(groups, role_labels(model, groups, False), width, True)
    bares, bare_named = _name_lines(groups, role_labels(model, groups, True), width, width >= _WIDE_MIN)
    drawn = iter(zip(texts, bares))
    out: List[Row] = []
    for repo, gs in parts:
        if repo is not None:
            out.append(Row(ROW_REPO, _sgr(DIM, _fit(f"  {repo}", width))))
        for g in gs:
            text, bare = next(drawn)
            out.append(Row(ROW_TRACK, text, bare=bare, named=named and bare_named))
            tasks = _track_tasks(model, g)
            band = _progress_band([t.status for t in tasks], width)
            out += [Row(ROW_BAND, band, tasks=tasks)] if band else []
            doing = _doing_line(_track_check(model, g.track), width)
            out += [Row(ROW_DOING, doing)] if doing else []
    return out


def _folder_text(model: dict) -> str:
    """「지울 폴더 n」. 0이면 "". 못 읽었으면 왜 모르는지 붙인다."""
    n = len(model["cleanup"].get("worktrees") or [])
    gh = model.get("gh") or {}
    skipped = ", ".join(_plain(x) for x in gh.get("skipped") or [])  # git이 실패해 못 본 레포
    if gh.get("ok") is False:
        if gh.get("last_ok") is None:
            return "지울 폴더 모름 (GitHub 조회 실패)"
        return f"지울 폴더 모름 ({_hhmm(gh['last_ok'])}에는 {n}{f' · {skipped} 모름' if skipped else ''})"
    if gh.get("last_ok") is None:
        return "지울 폴더 모름 (조회 전)"
    if skipped:
        return f"지울 폴더 {n} ({skipped} 모름)" if n else f"지울 폴더 모름 ({skipped})"
    return f"지울 폴더 {n}" if n else ""


def _verify_text(verify) -> str:
    """검사 도는 수와 상한 → 「검사 1개 도는 중」. 0이면 "", 못 읽었으면(None) 「검사 수 모름」."""
    if verify is None:
        return "검사 수 모름"
    return f"검사 {verify[0]}개 도는 중" if verify[0] else ""


def _machine_rows(model: dict, width: int) -> List[Row]:
    """맨 아래 「이 맥  지휘 진행 중 0.9G · 트랙 세션 3개 2.0G · 검사 1개 도는 중 · 지울 폴더 1」. 넘치면 접는다.
    지휘가 쉬면 상태말을 안 적는다. 트랙 세션은 상태판에 뜬 트랙 칸의 합이다."""
    def memory(text: str) -> str:
        return "메모리 모름" if text == "모름" else text

    cond = model.get("conductor")
    if cond:
        word = _CONDUCTOR_WORD.get(cond.get("state"), "모름")
        parts = [" ".join(["지휘"] + ([] if word == WORD_IDLE else [screen_word(word)]) + [memory(_mem_text(cond.get("use")))])]
    else:
        parts = ["지휘 모름" if model.get("blind") or model.get("conductor_unknown") else "지휘 없음"]
    uses = [t.get("use") for t in model.get("tracks") or [] if isinstance(t, dict)]
    known = [u["mem"] for u in uses if isinstance(u, dict) and _num(u.get("mem"))]
    if uses:
        total = f"{sum(known) / 2**30:.1f}G" if known else "모름"
        missing = f" (모름 {len(uses) - len(known)}개)" if known and len(known) < len(uses) else ""
        parts.append(f"트랙 세션 {len(uses)}개 {memory(total)}{missing}")
    if model.get("cleanup") is not None:
        parts += [x for x in (_verify_text(model["cleanup"].get("verify")), _folder_text(model)) if x]
    first, *rest = _fold([f"이 맥  {parts[0]}"] + parts[1:], width - 2)
    if cond and cond.get("state") == "blocked":
        word = _CONDUCTOR_WORD["blocked"]
        first = first.replace(word, f"\x1b[{RED}m{word}\x1b[39m", 1)
    return [Row(ROW_HOME, _sgr(BOLD, first))] + [Row(ROW_SIDE, _sgr(BOLD, "  " + x), "이 맥의 뒷줄") for x in rest]


def render_board(model: dict, width: int, rows: Optional[int] = None) -> List[Row]:
    """board.json 모형 → 상태판의 줄들. 끝난 것과 0인 것은 줄이 없고, 못 읽은 것은 「모름」으로 보인다.
    rows(칸 높이)를 넘으면 덜 급한 것부터 뺀다. 차례는 ROW_* 값이다."""
    return fit_rows(_board_rows(model, width), width, rows)


def _count_line(model: dict, stuck: int, width: int) -> str:
    """첫 줄 「막힘 n  내 차례 n  기한 n」과 오른쪽 끝의 기준 시각. 한 번도 못 읽은 수는 「?」, 일부만 알면 뒤에 「?」."""
    def known(n: int, ok: bool) -> str:
        return str(n) if ok else f"{n or ''}?"

    late, late_ok = _ledger_items(model, "날짜 지남")
    cells = [(WORD_STUCK, known(stuck, _ledger_items(model, "막힌 것")[1]), RED), (LABEL_TURN, _turn_count(model), YELLOW),
             (LABEL_DUE, known(len(late), late_ok), YELLOW)]
    plain = "  ".join(f"{name} {n}" for name, n, _ in cells)
    if display_width(plain) > width:
        return _fit(plain, width)
    text = "  ".join(f"{name} {n}" if n in ("?", "0?") else _sgr(DIM if n == "0" else color, f"{name} {n}") for name, n, color in cells)
    clock = f"{_hhmm(model['at'])} 기준" if model.get("at") is not None else ""
    gap = width - display_width(plain) - display_width(clock)
    return text + (" " * gap + _sgr(DIM, clock) if clock and gap >= 2 else "")


_LABEL_W = 10  # 급한 줄의 이름표 열


def _urgent_text(text: str, right: str, width: int, role: str) -> str:
    return _columns([(WORD_STUCK, _LABEL_W, "<", RED), (role, display_width(role), "<", DIM), (text, None, "<", 0),
                     (right, display_width(right), ">", 0)], width)


def _stuck_rows(model: dict, groups: List[TrackGroup], width: int) -> List[Row]:
    """막힌 것마다 한 줄. 트랙 하나가 한 줄이고, 도는 트랙이 없는 막힌 일은 뒤에 하나씩 둔다. 줄 수가 첫 줄의 막힘 수다.
    넓은 칸에서는 이름 앞에 아래 트랙 줄과 같은 영역을 붙인다. 레포 제목이 빠지면 영역도 같이 바뀐다(bare)."""
    items, at, wide = _ledger_items(model, "막힌 것")[0], model.get("at"), width >= _WIDE_MIN
    linked = {n for g in groups for n in g.names}

    def said(xs: List[dict], room: int) -> str:
        more = f" 외 {len(xs) - 1}개" if len(xs) > 1 else ""
        return _squeeze("", xs[0].get("글"), more + (_stuck_age(xs[0], at) if wide else ""), room)

    def line(g: Optional[TrackGroup], x: Optional[dict], role: str) -> str:
        own = [y for y in items if y.get("트랙") in g.names] if g else [x]
        why = _reasons(g.panes) if g else []
        right = ""
        if g and own:
            right = f"{g.word} {g.age}" if g.word == _BLOCKED_WORD else ""
        elif g and g.word != WORD_STUCK:
            right = " ".join(y for y in (screen_word(g.word), g.age) if y)
        room = width - 4 - _LABEL_W
        if role:  # 까닭을 줄이고 영역과 오른쪽 글은 남긴다
            room -= 2 + display_width(right) if right else 0
            role = _fit(role, max(1, room - 2 - _FILL_MIN))
            room -= 2 + display_width(role)
        text = said(own, room) if own else _some_names(why, room) if why and not right else g.name
        return _urgent_text(text, right, width, role)

    plain, tagged = (role_labels(model, groups, t) if wide else {} for t in (False, True))
    out = [Row(ROW_KEEP, line(g, None, plain.get(g.track, "")), bare=line(g, None, tagged.get(g.track, "")))
           for g in groups if _urgency(g) == 0]
    return out + [Row(ROW_KEEP, line(None, x, "")) for x in items if x.get("트랙") not in linked]


def _board_rows(model: dict, width: int) -> List[Row]:
    """위에서부터 수 셋 → 경고와 장부 알림 → 막힘 줄 → 레포마다 일하는 트랙 → 빈 워크트리 → 이 맥."""
    blank = [Row(ROW_BLANK, "")]
    groups = track_groups(model)
    top, lost = ledger_rows(model.get("ledger"), width)
    stuck = _stuck_rows(model, groups, width)

    out = [Row(ROW_KEEP, _count_line(model, len(stuck), width))]
    out += [Row(ROW_KEEP, _fit(f"⚠ {_plain(w)}", width)) for w in model.get("warnings") or []]
    if model.get("blind") or model.get("cleanup") is None:
        lost_too = ["지휘", "트랙"] if model.get("blind") else ["지휘 설정 못 읽음"]
        out += [Row(ROW_KEEP, x) for x in _fold(lost_too + ["순서", "장부", "지울 폴더 모름"], width)]
    out += top + stuck + blank

    away = [Row(ROW_SIDE, _fit("  " + lost, width), "칸 없는 트랙")] if lost else []
    if groups:
        held = sum(g.kind == "held" for g in groups)
        head = f"일하는 트랙 {len(groups) - held}" + (f" · 대기 {held}" if held else "")
        out += [Row(ROW_HOME, _styled_head(head, "", width), head=True)] + _track_rows(model, width) + away
    elif not model.get("blind"):
        head = "일하는 트랙 " + ("모름" if _tracks_count(model) == "?" else "없음")
        out += [Row(ROW_HOME, _fit(head, width), head=True)] + away
    if not model.get("blind"):
        out += blank + _rest_row(model, width)
    return out + blank + _machine_rows(model, width)


def _line_frame(row: int, text: str) -> str:
    """화면의 row째 줄(1부터)을 덮어쓰는 글."""
    return f"\x1b[{row};1H\x1b[2K{text}\x1b[0m"


def board_frame(lines: List[str], rows: int) -> str:
    """상태판 줄들의 글 → 화면에 쓸 글. 화면 지우기 없이 줄마다 덮어쓰고, 칸 높이를 넘는 줄은 빼고, 남은 아래를 지운다."""
    lines = lines[:max(rows, 0)]
    body = "".join(_line_frame(i, l) for i, l in enumerate(lines, 1))
    if len(lines) < rows:  # 칸을 다 채웠는데 아래를 지우면 마지막 줄이 지워진다(herdr 칸 실측)
        body += f"\x1b[{len(lines) + 1};1H\x1b[J"
    return body


# ---- 상태판의 마우스: 받은 신호 → 보일 자리와 마우스 받기 (입출력 없음) ----

HOVER_HOLD_S = 5.0  # 마지막 움직임 뒤 이만큼 이름을 보인다. 마우스가 칸을 떠난 것은 신호로 오지 않는다
MOUSE_BACK_S = 10.0  # 누른 뒤 이만큼 지나면 마우스를 다시 받는다. 그 사이에 herdr가 글자를 골라 준다
_SIGNAL_RE = re.compile(rb"\x1b\[[0-?]*[ -/]*[@-~]")
_SIGNAL_HEAD_RE = re.compile(rb"\x1b(?:\[[0-?]*[ -/]*)?")  # 덜 온 신호
_MOUSE_RE = re.compile(rb"\x1b\[<([0-9]+);([0-9]+);([0-9]+)M")  # 뗌은 끝이 m이라 안 걸린다
_FOCUS_OUT = b"\x1b[O"
_SIGNAL_MAX = 64  # 덜 온 신호를 이보다 길게 이어 두지 않는다
_MOUSE_MOVE = 35  # 버튼 없는 움직임
_MOUSE_MODIFIERS = 4 | 8 | 16  # 누름과 움직임 값에 더해지는 Shift · Alt · Ctrl


class Hover:
    """마우스가 있는 자리와 마우스 받기. 움직임 · 누름 · 다른 칸을 고름만 읽고 나머지 입력은 버린다."""

    def __init__(self):
        self._rest = b""  # 덜 온 신호
        self._spot: Optional[Tuple[int, int]] = None  # (줄, 열)
        self._until = 0.0  # 이때까지 그 자리를 보인다
        self._back_at: Optional[float] = None  # 마우스를 다시 받을 때. None이면 받는 중

    def feed(self, data: bytes, now: float) -> None:
        """받은 바이트를 읽는다. 어떻게 나뉘어 와도 결과가 같다."""
        buf, i = self._rest + data, 0
        self._rest = b""
        while True:
            i = buf.find(b"\x1b", i)
            if i < 0:
                return
            m = _SIGNAL_RE.match(buf, i)
            if m:
                i = m.end()
                if len(m.group(0)) <= _SIGNAL_MAX + 1:  # 나뉘어 왔으면 버렸을 신호는 한꺼번에 와도 버린다
                    self._signal(m.group(0), now)
            elif _SIGNAL_HEAD_RE.fullmatch(buf, i):
                self._rest = buf[i:] if len(buf) - i <= _SIGNAL_MAX else b""
                return
            else:
                i += 1

    def _signal(self, signal: bytes, now: float) -> None:
        if signal == _FOCUS_OUT:
            self._back_at = None
            return
        m = _MOUSE_RE.fullmatch(signal)
        if not m:
            return
        button, column, row = map(int, m.groups())
        button &= ~_MOUSE_MODIFIERS
        if button in (0, 1, 2):
            self._spot, self._back_at = None, now + MOUSE_BACK_S
        elif button == _MOUSE_MOVE and self.listening(now):  # 받기를 끄기 전에 떠난 움직임은 버린다
            self._spot, self._until = (row, column), now + HOVER_HOLD_S

    def listening(self, now: float) -> bool:
        """지금 마우스 받기를 켜 두어야 하나."""
        return self._back_at is None or now >= self._back_at

    def spot(self, now: float) -> Optional[Tuple[int, int]]:
        """지금 이름을 보일 (줄, 열). 둘 다 1부터다. 없으면 None."""
        return self._spot if self.listening(now) and now < self._until else None

    def wake_at(self, now: float) -> Optional[float]:
        """시간이 지나 listening이나 spot의 답이 바뀌는 가장 이른 때. 없으면 None."""
        if not self.listening(now):
            return self._back_at
        return self._until if self.spot(now) else None


# ---- 오른쪽 칸: 내 일과 지난 일 (입출력 없음) ----

_STRAY_ESC_RE = re.compile(r"\x1b\[[0-9;:?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-Z\\-_]?|\x07")


def _plain(s) -> str:
    """바깥 글 → 화면에 낼 맨글. safe_term으로 거른 뒤 남은 신호(색 · 링크)와 BEL도 지운다."""
    return _STRAY_ESC_RE.sub("", safe_term(str(s if s is not None else "")))


def wait_age(minutes) -> str:
    """기다린 분 → 「n분」(60 미만) · 「n시간」(하루 미만) · 「n일」. 모두 버림. 음수 · 숫자 아님은 「0분」."""
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or minutes < 0:
        return "0분"
    m = int(minutes)
    if m < 60:
        return f"{m}분"
    if m < 1440:
        return f"{m // 60}시간"
    return f"{m // 1440}일"


_PANEL_KIND = {"blocked": (0, _BLOCKED_WORD), "question": (1, "질문"), "doc": (2, "설계서"), "merge": (3, "머지")}
_TURN_WHAT_MAX = 24  # 「기다리는 것」 열의 폭 상한
_TURN_WHAT_MIN = 11  # 이름 자리를 내려고 줄여도 이만큼은 남긴다(「🔴 승인 창」이 들어간다)
_TURN_NAME_MIN = 14  # 이름이 이보다 좁아지면 「기다리는 것」 열을 줄인다
_FILL_MIN = 8  # 줄에서 남는 폭을 쓰는 칸(이름 · 무슨 일)이 이보다 좁아지지 않게 뒤 열을 뺀다
_WIDE_MIN = 70  # 칸이 이보다 좁으면 막대를 줄이고 「오늘 한 일」의 오른쪽 열을 뺀다


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _styled_head(left: str, right: str, width: int, extra: str = "", color: int = 0) -> str:
    """굵은 left(+ 맨 extra) · 오른쪽 끝 흐린 right. right가 들어가지 않으면 뺀다. color는 left의 색(0이면 없음)."""
    plain = _fit(left + extra, width)
    whole = plain == left + extra
    head = left if whole else plain
    styled = _sgr(BOLD, _sgr(color, head) if color else head) + (extra if whole else "")
    gap = width - display_width(plain) - display_width(right)
    if right and gap >= 1:
        styled += " " * gap + _sgr(2, right)
    return styled


def _bar(value, top, width: int) -> str:
    """값 → 가장 큰 값(top)을 width칸으로 견준 막대. 0이나 숫자 아님은 빈 글이고, 0보다 크면 한 칸은 그린다."""
    if not _num(value) or not _num(top) or value <= 0 or top <= 0 or width < 1:
        return ""
    return "█" * max(1, min(width, round(width * value / top)))


def _gauge(done: int, total: int, width: int) -> str:
    """진행 막대: 끝난 몫 █ · 남은 몫 ░. 덜 끝났으면 끝까지 채우지 않는다."""
    filled = len(_bar(done, total, width))
    if done < total:
        filled = min(filled, width - 1)
    return "█" * filled + "░" * (width - filled)


def _gauge_color(bar: str) -> str:
    """진행 막대에 색을 입힌다: 끝난 몫 파랑 · 남은 몫 흐리게."""
    n = bar.count("█")
    return _sgr(BLUE, bar[:n]) + _sgr(DIM, bar[n:])


def _columns(cells, width: int, gap: int = 2, indent: int = 2) -> str:
    """(글, 폭, 맞춤 "<" · ">", 색 번호 · 색 입히는 함수 · 0) 칸들 → 폭에 맞춘 한 줄. 폭이 None인 칸 하나가 남는 폭을 쓴다.
    폭 0인 칸은 없는 것으로 본다. 그 칸이 _FILL_MIN보다 좁아지면 뒤의 칸부터 뺀다."""
    cells = [c for c in cells if c[1] != 0]

    def left() -> int:
        return width - indent - gap * (len(cells) - 1) - sum(c[1] or 0 for c in cells)

    while len(cells) > 1 and left() < (_FILL_MIN if any(c[1] is None for c in cells) else 0):
        cells.pop(next(i for i in reversed(range(len(cells))) if cells[i][1] is not None))
    out = []
    for text, w, align, code in cells:
        w = max(1, left()) if w is None else w
        cut = (_rpad if align == ">" else _pad)(text, w)
        out.append(code(cut) if callable(code) else _sgr(code, cut) if code else cut)
    return " " * indent + (" " * gap).join(out)


_STEP_MARK = {"done": "✓", "doing": "●", "waiting": "⏸", "todo": "○", "dropped": "✕"}
_STEP_CLOSED = ("done", "dropped")
_CHECK_INDENT = 6  # 「    ✓ 」
_RECENT_SIDE_MAX = 30  # 「오늘 한 일」 오른쪽 열의 폭 상한


def _wrap(s: str, w: int) -> List[str]:
    """글을 줄이지 않고 폭 w마다 다음 줄로 접는다. 되도록 빈칸에서 접는다."""
    out: List[str] = []
    line, used = "", 0
    for c in s:
        cw = display_width(c)
        if line and used + cw > w:
            cut = line.rfind(" ")
            if c == " " or cut <= 0:
                out.append(line.rstrip())
                line = ""
            else:
                out.append(line[:cut].rstrip())
                line = line[cut + 1:]
            used = display_width(line)
            if c == " " and not line:
                continue
        line += c
        used += cw
    return out + [line] if line or not out else out


def _step_lines(st: dict, width: int, now: float) -> List[str]:
    """체크리스트 한 줄 → 화면 줄들. 끝난 줄은 오른쪽에 끝난 시각, 하는 중인 줄은 굵게."""
    status = st.get("status")
    text = _plain(st.get("step"))
    note = _plain(st.get("note")) if st.get("note") else ""
    if note:
        text += f" · {note}"
    stamp = ""
    if status == "done" and _num(st.get("at")):
        d = datetime.fromtimestamp(st["at"])
        stamp = d.strftime("%H:%M" if d.date() == datetime.fromtimestamp(now).date() else "%m-%d")
    parts = _wrap(text, max(2, width - _CHECK_INDENT - (len(stamp) + 1 if stamp else 0)))
    out = []
    for i, part in enumerate(parts):
        plain = (f"    {_STEP_MARK.get(status, '?')} " if i == 0 else " " * _CHECK_INDENT) + part
        line = _sgr(BOLD, plain) if status == "doing" else plain
        if i == 0 and status == "doing":
            line = "    " + _sgr(BOLD, _sgr(BLUE, _STEP_MARK["doing"])) + _sgr(BOLD, plain[5:])
        if i == 0 and stamp:
            line += " " * max(1, width - display_width(plain) - len(stamp)) + _sgr(2, stamp)
        out.append(line)
    return out


def _checklist_count(item: dict) -> Tuple[int, int]:
    """(끝난 줄 수, 전체 줄 수). 그만둔 줄은 Inbox처럼 전체에서 뺀다."""
    marks = [x.get("status") for x in item.get("steps") or [] if isinstance(x, dict)]
    return marks.count("done"), len(marks) - marks.count("dropped")


def _checklist_name(item: dict) -> str:
    name = _plain(item.get("name")) or "이름 없음"
    if item.get("twin"):  # 같은 이름의 스레드가 다른 프로젝트에도 있다
        name += f" ({_plain(item.get('project')) or '프로젝트 모름'})"
    return name


def turn_groups(my_turn) -> List[List[dict]]:
    """내 차례 항목들 → Inbox 스레드 하나가 한 묶음. 스레드가 없는 항목은 혼자 한 묶음.
    급한 종류(승인 창 → 질문 → 설계서 → 머지)가 든 묶음 먼저, 같으면 질문을 오래 기다린 묶음 먼저."""
    groups: Dict[Any, List[dict]] = {}
    for i, f in enumerate(f for f in my_turn or [] if isinstance(f, dict)):
        thread = f.get("thread")
        groups.setdefault(thread if isinstance(thread, str) and thread else i, []).append(f)

    def order(g: List[dict]):
        sinces = [f["since"] for f in g if f.get("kind") == "question" and _num(f.get("since"))]
        return (min(_PANEL_KIND.get(f.get("kind"), (4, ""))[0] for f in g), (0, min(sinces)) if sinces else (1, 0))

    return sorted(groups.values(), key=order)


def _turn_what(group: List[dict]) -> str:
    """묶음 하나 → 「🔴 승인 창 · 질문 2 · 설계서 · 머지 1」."""
    n = {kind: sum(1 for f in group if f.get("kind") == kind) for kind in _PANEL_KIND}
    parts = [_BLOCKED_WORD] if n["blocked"] else []
    parts += [f"질문 {n['question']}"] if n["question"] else []
    parts += ["설계서"] if n["doc"] else []
    parts += [f"머지 {n['merge']}"] if n["merge"] else []
    return " · ".join(parts) or "?"


def _turn_wait(group: List[dict], now: float) -> str:
    """묶음에서 가장 오래 기다린 시간. 잴 것이 없으면 ""."""
    mins = [(now - f["since"]) // 60 for f in group if f.get("kind") in ("question", "doc") and _num(f.get("since"))]
    mins += [f.get("minutes", 0) for f in group if f.get("kind") == "blocked"]
    return wait_age(max(mins)) if mins else ""


def _turn_names(model: dict, groups: List[List[dict]]) -> List[str]:
    """내 차례 묶음마다 이름: 트랙 제목 → 스레드 이름 → PR 제목 → 트랙이나 프로젝트 이름."""
    name_of = {t.get("id"): _plain(t.get("name")) for t in model.get("threads") or [] if isinstance(t, dict)}
    title_of = {t.get("track"): _plain(t.get("title")) for t in model.get("tracks") or [] if isinstance(t, dict) and t.get("title")}
    out = []
    for g in groups:
        track, thread = g[0].get("track"), g[0].get("thread")
        where = _plain(_short_track(str(track), model.get("repo_prefixes"))) if track else _plain(g[0].get("project"))
        pull = _plain(g[0].get("title")) if g[0].get("kind") == "merge" else ""
        out.append(title_of.get(track) or name_of.get(thread) or pull or where or "이름 없음")
    return out


def _panel_turn(model: dict, width: int, now: float, clock: str) -> Tuple[List[str], List[Optional[str]], List[int]]:
    """내 차례 절 → (줄들, 숫자 키 n마다 스레드 id, 숫자 키 n의 줄이 몇째 줄인지). 스레드 하나가 한 줄이다."""
    inbox = model.get("inbox") or {}
    url = inbox.get("url") if isinstance(inbox.get("url"), str) else None
    groups = turn_groups(model.get("my_turn"))

    count = _turn_count(model)
    lines: List[str] = [_styled_head(f"내 차례 {count}", clock, width, color=YELLOW if count.strip("0?") else 0)]
    if not inbox.get("ok"):
        lines.append("  Inbox 없음")
    if not model.get("docs_ok"):
        lines.append(_fit("  열린 설계서 모름", width))
    merges = model.get("merges") or {}
    if not merges.get("ok"):
        lines.append(_fit("  머지할 PR 모름", width))

    names, whats, waits = _turn_names(model, groups), [_turn_what(g) for g in groups], [_turn_wait(g, now) for g in groups]
    what_w = min(max([display_width(w) for w in whats] or [0]), _TURN_WHAT_MAX)
    wait_w = max([display_width(w) for w in waits] or [0])
    room = width - 2 - 2 - _TURN_NAME_MIN - 2 - (wait_w + 2 if wait_w else 0)  # 좁은 칸: 이름 자리를 먼저 낸다
    what_w = min(what_w, max(_TURN_WHAT_MIN, room))

    row_threads: List[Optional[str]] = []
    key_rows: List[int] = []
    for g, name, what, wait in zip(groups, names, whats, waits):
        thread = g[0].get("thread") if isinstance(g[0].get("thread"), str) and g[0].get("thread") else None
        key = ""
        if thread and len(row_threads) < 9:
            row_threads.append(thread)
            key_rows.append(len(lines))
            key = str(len(row_threads))
        styled = _columns([(f"{key or ' '} {name}", None, "<", 0), (what, what_w, "<", 0), (wait, wait_w, ">", 0)], width)
        if what.startswith(_BLOCKED_WORD) and _BLOCKED_WORD in styled:
            head, _, tail = styled.rpartition(_BLOCKED_WORD)  # 이름에 같은 글이 있어도 「기다리는 것」 열만 빨갛게
            styled = head + _sgr(31, _BLOCKED_WORD) + tail
        if thread and url:
            styled = f"\x1b]8;;{url}#thread={_plain(thread)}\x1b\\{styled}\x1b]8;;\x1b\\"
        lines.append(styled)
    if not groups and inbox.get("ok") and model.get("docs_ok") and merges.get("ok"):
        lines.append(_sgr(DIM, "  없음"))
    if merges.get("unjudged"):
        lines.append(_sgr(DIM, _fit(f"  머지 판정이 없는 PR {merges['unjudged']} (수에 안 넣음)", width)))
    return lines, row_threads, key_rows


_LEFT_MARK = {"🟡": "●", "❔": "❔"}  # 남은 순서의 표시. 나머지는 ○


def _left_row(mark: str, name: str, todo: str, width: int, indent: int) -> str:
    """남은 순서의 한 줄: 표시 · 이름 · 흐린 할 일. 할 일은 넓은 칸에서만, 이름과 다를 때만 쓴다."""
    sign = _LEFT_MARK.get(mark, "○")
    head = " " * indent + (_sgr(BLUE, sign) if mark == "🟡" else sign) + " " * (3 - display_width(sign))
    room = max(1, width - indent - 3)
    name = _fit(name, room)
    left = room - display_width(name) - 2
    return head + name + (_sgr(DIM, "  " + _fit(todo, left)) if width >= _WIDE_MIN and todo not in ("", name) and left >= _NAME_MIN else "")


def _panel_order(model: dict, width: int, room: int) -> List[str]:
    """남은 순서 절(앞 빈 줄 포함): 안 끝난 단계마다 한 줄, 지금 단계 밑에 안 끝난 하위 줄 → 「그 밖」. 순서 파일이 없으면 [].
    room줄을 넘으면 뒤를 「… 단계 n개 더」로 줄인다. 막대와 도는 트랙은 위 칸에 있다."""
    progress = model.get("progress")
    if not progress:
        return []
    if "why" in progress:
        return ["", _order_unknown(progress, width)]
    rows: List[Tuple[str, int]] = []  # (줄, 이 줄이 나타내는 단계 수)
    for step, now in zip(progress["steps"], _now_steps(progress["steps"])):
        left = [c for c in step if c["mark"] != "✅"]
        if not left:
            continue
        names = [_known_name(c) + (f"  {c['sub'][0]}/{c['sub'][1]}" if now and c.get("sub") else "") for c in left]
        mark = next((m for m in _LEFT_MARK if any(c["mark"] == m for c in left)), "")
        rows.append((_left_row(mark, " · ".join(names), " · ".join(_plain(c["todo"]) for c in left if c.get("todo")), width, 2), 1))
        parts = [x for c in left for x in c.get("parts") or [] if x["mark"] != "✅"] if now else []
        rows += [(_left_row(x["mark"], _known_name(x), _plain(x.get("todo") or ""), width, 5), 0) for x in parts]
    n = sum(k for _, k in rows)
    side = [_known_name(c) for mark in ("🟡", "❔", "⬜") for c in progress["side"] if c["mark"] == mark]
    if not rows:
        rows.append((_sgr(DIM, "  모두 끝남"), 0))
    if side:
        rows.append((f"  {_sgr(DIM, LABEL_SIDE)}  " + _some_names(side, max(1, width - 4 - display_width(LABEL_SIDE))), 0))
    room = max(1, room - 2)
    if len(rows) > room:
        more = sum(k for _, k in rows[room - 1:])
        rows = rows[:room - 1] + [(_sgr(DIM, f"  … 단계 {more}개 더" if more else "  … 더 있음"), 0)]
    return ["", _styled_head(f"남은 순서 {n}", "", width, "  " + _plain(progress["title"]))] + [text for text, _ in rows]


_DONE_KIND = ("머지", "닫힘")  # 「오늘 한 일」에 쓰는 종류. 옛 코드가 쓴 board.json에는 시작과 깨움도 있다


def _recent_cells(text) -> Tuple[str, str, str]:
    """recent_lines가 지은 글 → (종류, 무슨 일, 오른쪽에 붙일 것). 주제를 모르면 트랙 이름만 무슨 일 자리에 둔다."""
    kind, _, rest = _plain(text).partition(" ")
    pr = re.match(r"(\S*#\d+) (.+)", rest) if kind == "머지" else None
    if pr:
        return kind, pr.group(2), pr.group(1)
    if kind != "닫힘":
        return kind, rest, ""
    side, dot, title = rest.partition(" · ")
    if dot:
        return kind, title, side
    track, _, side = rest.partition(" ")  # 역할 · 걸린 시간은 오른쪽
    return kind, track, side


def _panel_recent(model: dict, width: int, now: float) -> List[str]:
    """오늘 한 일 절(앞 빈 줄 포함, 최신 먼저). 오늘 머지한 것과 끝낸 것만 쓴다."""
    done = model.get("done_today") or {}
    n = [str(done[k]) if _num(done.get(k)) else "?" for k in ("decisions", "merges")]
    head = ["", _styled_head("오늘 한 일", "", width, f"  끝난 결정 {n[0]} · 머지 {n[1]}")]
    today = datetime.fromtimestamp(now).date()
    rows = []
    for r in reversed(model.get("recent") or []):
        rat = r.get("at") if isinstance(r, dict) else None
        if not _num(rat) or datetime.fromtimestamp(rat).date() != today:
            continue
        cells = _recent_cells(r.get("text"))
        if cells[0] in _DONE_KIND:
            rows.append((_hhmm(rat), *cells))
    if not rows:
        return head
    wide = width >= _WIDE_MIN
    side_w = min(max(display_width(r[3]) for r in rows), _RECENT_SIDE_MAX) if wide else 0
    return head + [_columns([(stamp, 5, ">", DIM), (kind, 4, "<", 0), (what, None, "<", 0), (side, side_w, ">", DIM)],
                            width, gap=3 if wide else 2) for stamp, kind, what, side in rows]


def _panel_vault(model: dict, width: int) -> List[str]:
    """볼트와 릴리스 절(앞 빈 줄 포함). 0인 줄은 빼고, 보일 것이 없으면 []. 설정 자동 받기는 urgent_line이 보인다."""
    def q(v) -> str:
        return "?" if v is None else _plain(v)

    ahead = (model.get("vault") or {}).get("ahead")
    harness = model.get("harness") or {}
    vault: List[str] = []
    if ahead != 0:
        vault.append(f"볼트 push 안 한 커밋 {q(ahead)}")
    if harness.get("unreleased") != 0:
        vault.append(f"하네스 릴리스 대기 PR {q(harness.get('unreleased'))} · 설치본 {q(harness.get('installed'))}")
    gh = model.get("gh") or {}
    if not vault and gh.get("ok") is not False:
        return []
    extra = f"  gh 실패(마지막 {_hhmm(gh.get('last_ok'))})" if gh.get("ok") is False else ""
    return ["", _styled_head("볼트와 릴리스", "", width, extra)] + [_fit("  " + v, width) for v in vault]


def panel_clock(model: dict, now: float) -> str:
    """「17:00 기준」. 값이 오래됐거나 시각을 모르면 "". 오래된 것은 급한 경고 줄이 알린다."""
    at = model.get("at")
    return f"{_hhmm(at)} 기준" if _num(at) and now - at <= BAR_STALE_S else ""


def _keys_hint(wide: str, narrow: str, width: int) -> str:
    """맨 아래 키 안내. wide · narrow는 그 탭에만 있는 키."""
    parts = ["Tab 다음 탭", wide if width >= _WIDE_MIN else narrow]
    return _sgr(2, _short_keys(" · ".join(p for p in parts if p), width))


def _short_keys(keys: str, width: int) -> str:
    """키 안내를 폭에 맞춘다. 들어가기(→)와 나오기(←)가 있으면 그 둘을 끝까지 두고, 「↑ ↓」의 설명과 뒤의 다른 말부터 뺀다."""
    parts = keys.split(" · ")
    if display_width(keys) > width and any(p[0] in "→←" for p in parts):
        parts = ["↑ ↓" if p.startswith("↑ ↓") else p for p in parts]
        while display_width(" · ".join(parts)) > width and any(p[0] not in "→←" for p in parts):
            parts.pop(max(i for i, p in enumerate(parts) if p[0] not in "→←"))
    return _fit(" · ".join(parts), width)


def render_panel(model: dict, width: int, rows: int, now: float, clock: Optional[str] = None) -> Tuple[List[str], List[Optional[str]]]:
    """board.json 모형 → (보는 칸 줄들, 숫자 키 n마다 스레드 id). 줄 수는 rows 이하.
    절을 내 차례(급한 순) → 남은 순서 → 오늘 한 일(최신 먼저) → 볼트와 릴리스 순으로 쌓는다.
    넘치면 「오늘 한 일」의 옛 줄 → 「남은 순서」의 뒤 단계 순으로 빼고, 그래도 넘치면 뒤부터 자른다.
    clock은 「내 차례」 오른쪽에 둘 시각이다. 탭 줄이 이미 보이면 ""를 준다."""
    lines, row_threads, key_rows = _panel_turn(model, width, now, panel_clock(model, now) if clock is None else clock)
    recent = _panel_recent(model, width, now)
    below = _panel_vault(model, width)

    # 높이: 맨 아래 줄은 키 안내
    # 화면에 남은 줄의 숫자 키만 돌려준다(잘린 줄의 숫자는 보이지 않으니 열리지도 않아야 한다)
    rows = max(0, rows)
    kept = [t for t, i in zip(row_threads, key_rows) if i < rows - 1]
    lines += _panel_order(model, width, rows - 1 - len(lines) - len(below) - 2)
    room = rows - 1 - len(lines) - len(below)
    lines += recent[:max(2, room)] + below  # 앞의 두 줄은 빈 줄과 제목이다
    if not rows:
        return [], []
    body = lines[:rows - 1]
    body += [""] * (rows - 1 - len(body))
    hint = ("숫자 키 = 그 줄의 Inbox 스레드 열기", "숫자 = 스레드 열기") if kept else ("", "")
    return body + [_keys_hint(*hint, width)], kept


# ---- 아래 칸의 탭 (입출력 없음) ----

def _stale_text(gone: float) -> str:
    """상태판 값이 묵은 시간. 1분이 안 됐으면 초로 적는다."""
    return f"상태판 {f'{int(gone)}초' if gone < 60 else f'{int(gone // 60)}분'} 전"


def urgent_line(model: dict, width: int, now: float) -> Optional[str]:
    """어느 탭에서든 탭 줄 아래에 뜨는 급한 경고 한 줄. 없으면 None. 칸을 넘으면 앞의 것부터 보이고 「외 N」을 붙인다."""
    at = model.get("at")
    gone = now - at if _num(at) else 0
    stale = _stale_text(gone) if gone > BAR_STALE_S else None
    warns = [_plain(w) for w in (sync_line(model.get("dotfiles"), now), stale) if w]
    for n in range(len(warns), 0, -1):
        more = f" · 외 {len(warns) - n}" if n < len(warns) else ""
        text = "⚠ " + " · ".join(warns[:n])
        if display_width(text + more) <= width or n == 1:
            return _sgr(31, _fit(text, max(1, width - display_width(more))) + more)
    return None


def _turn_count(model: dict) -> str:
    """내 차례 수. Inbox를 못 읽었으면 「?」, 열린 설계서나 머지할 PR을 모르면 뒤에 「?」. 위 상태판 · 탭 이름 · 탭 줄 오른쪽이 같이 쓴다."""
    if not (model.get("inbox") or {}).get("ok"):
        return "?"
    known = model.get("docs_ok") and (model.get("merges") or {}).get("ok")
    return f"{len(turn_groups(model.get('my_turn')))}{'' if known else '?'}"


def _waiting_count(model: dict) -> str:
    """안 끝낸 부탁 수. 장부 결과가 없거나 꼴이 다르면 「?」. 읽기가 실패했어도 앞 결과가 있으면 그 수다."""
    try:
        state = model["ledger"]["state"]
        if not state["장부"]["있음"]:
            return "0"
        return str(len(own_asks(state))) if state["남은 부탁"]["ok"] else "?"
    except (KeyError, TypeError):
        return "?"


_MISS_AGAIN = "또 난 실수"
_MISS_KINDS = (_MISS_AGAIN, "글로만 막은 실수", "아직 안 막은 실수")  # track_ledger.py가 가른 묶음
_MISS_GROUPS = ((LABEL_NO_PLAN, RED), (LABEL_PLANNED, 0), (LABEL_TRIAL, 0), (LABEL_RULE_ONLY, 0))  # 화면의 묶음 차례와 제목 색


_MISS_CANNOT, _MISS_TRIAL, _MISS_PLANNED = "프로그램으로 못 막음:", "시험 중", "고칠 예정"  # 「고칠 것」의 머리말(conductor 스킬의 references/misses.md)
_MISS_DATE_RE = re.compile(r"\([^)]*?(?<!\d)(?:\d{4}-)?(\d{2}-\d{2})(?!\d)")  # 머리말 바로 뒤의 괄호에 든 날짜


def _miss_group(x: dict) -> str:
    """못 막은 실수 하나 → 화면의 묶음. 「시험 중」과 「프로그램으로 못 막음」이 같이 있으면 「시험 중」이 앞선다."""
    plan = str(x["고칠 것"] or "").strip()
    if not plan:
        return LABEL_NO_PLAN if x["묶음"] == _MISS_AGAIN else LABEL_RULE_ONLY
    cannot = plan.startswith(_MISS_CANNOT)
    if plan.startswith(_MISS_TRIAL) or cannot and f"{_MISS_TRIAL}(" in plan:
        return LABEL_TRIAL
    return LABEL_RULE_ONLY if cannot else LABEL_PLANNED


def _miss_groups(cell: dict) -> Dict[str, List[dict]]:
    """「실수」 칸 → {화면의 묶음: 실수들}. 장부의 「묶음」과 「고칠 것」으로 가른다. 모르는 「묶음」이면 KeyError."""
    out: Dict[str, List[dict]] = {name: [] for name, _ in _MISS_GROUPS}
    for x in cell["items"]:
        if x["묶음"] not in _MISS_KINDS:
            raise KeyError(x["묶음"])
        out[_miss_group(x)].append(x)
    return out


def _misses_count(model: dict) -> str:
    """프로그램으로 못 막은 실수 수. 못 읽은 줄이 있으면 뒤에 「?」, 칸이 없거나 못 읽었으면 「?」."""
    try:
        cell = model["ledger"]["state"]["실수"]
        if not cell["ok"]:
            return "?"
        return f"{sum(map(len, _miss_groups(cell).values()))}{'?' if cell['못 읽은 줄'] else ''}"
    except (KeyError, TypeError):
        return "?"


def _draw_todo_tab(model: dict, width: int, rows: int, now: float, view, clock: str):
    return render_panel(model, width, rows, now, clock)  # 넘기지도 고르지도 않는다


_FOLD_KEEP = 3  # 목록을 줄여 보일 때 남는 자리를 한 묶음에 몰아주기 전에 묶음마다 채우는 줄 수
_BODY_MIN = 10  # 편 글의 칸이 이보다 좁으면 두 칸만 들여 쓴다


@dataclass(eq=False)
class _Line:
    """묶음의 줄 하나. 고를 수 있는 줄은 두 칸 들여 쓴 글이다(고르면 그 자리에 ▶가 온다)."""

    text: str
    count: int = 0  # 이 줄이 나타내는 건수(「… N개 더」를 셀 때 쓴다)
    key: Any = None  # 고른 줄을 기억할 이름(장부 번호). None이면 고를 수 없다
    body: str = ""  # 펴면 보일 글. 바깥 글 그대로다
    indent: int = 2  # 편 글의 들여쓰기
    drawn: Sequence["_Line"] = ()  # 이미 그려 둔 편 줄들. 있으면 body 대신 색까지 그대로 쓴다
    auto: bool = False  # 여럿을 펴는 목록에서, 이런 줄 가운데 맨 앞 하나는 저절로 편다
    mark: int = -1  # 여럿을 펴는 목록에서 펴짐 표시(▸ · ▾)를 둘 자리. 음수면 표시가 없다
    pin: bool = False  # 편 글이 자리를 넘어도 먼저 남기는 줄
    thread: str = ""  # 숫자 키로 여는 설계서 줄이면 그 스레드 id. 글은 목록이 번호와 함께 적는다


@dataclass
class _Group:
    """목록 탭의 묶음 하나."""

    head: str
    lines: List[_Line]

    def folded(self, room: int) -> List[_Line]:
        """room줄 안의 줄들. 넘치면 마지막 줄은 「… N개 더 (↓)」."""
        if len(self.lines) <= room:
            return self.lines
        if room < 1:
            return []
        n = sum(x.count for x in self.lines[room - 1:])
        return self.lines[:room - 1] + [_Line(_sgr(DIM, f"  … {n}개 더 (↓)" if n else "  … 더 있음 (↓)"))]


def _fold_groups(first: List[_Line], groups: List[_Group], foot: List[_Line], room: int) -> Tuple[List[_Line], int]:
    """칸보다 긴 목록의 줄인 모양 → (줄들, 첫 PgDn이 넘길 줄 수). 맨 아래 줄(foot)은 남긴다."""
    sizes = [len(g.lines) for g in groups]
    left = room - len(first) - 2 * len(groups) + 1 - len(foot)  # 묶음 제목과 사이 빈 줄
    gap = [_Line("")]
    if left < sum(min(n, 2) for n in sizes):  # 묶음마다 한 줄과 「… N개 더」가 안 들어가면 빈 줄부터 뺀다
        left += len(groups) - 1 + sum(not x.text for x in foot)
        gap, foot = [], [x for x in foot if x.text]
    give = [0] * len(groups)

    def grow(i: int, upto: int) -> None:
        nonlocal left
        more = max(0, min(sizes[i], upto, give[i] + left) - give[i])
        give[i] += more
        left -= more

    if len(groups) > 2:  # 묶음마다 「… N개 더」 한 줄부터
        for i in range(len(groups)):
            grow(i, 1)
    for upto in (2, _FOLD_KEEP + 1):  # 묶음마다 첫 줄까지, 그다음 앞 묶음부터 세 줄까지
        for i in range(len(groups)):
            grow(i, upto)
    for i in range(len(groups)):  # 남는 자리는 앞 묶음부터
        grow(i, sizes[i])
    lines, at, page = list(first), len(first), None
    for i, g in enumerate(groups):
        lines += (gap if i else []) + [_Line(g.head)] + g.folded(give[i])
        at += (2 if i else 1) + sizes[i]
        if page is None and give[i] < sizes[i]:
            # 첫 PgDn은 다 편 목록에서 이어서 보인 줄의 다음 줄로 간다. 한 화면을 넘기면 「… N개 더」에 숨은 줄을 건너뛴다
            page = at - sizes[i] + give[i] - 1
    cut = room - len(foot) if room > len(foot) + 1 else room
    return (lines[:cut] + foot)[:room], max(1, min(room, room if page is None else page))


def _bottom_line(keys: str, where: str, width: int) -> str:
    """맨 아래 줄: 왼쪽에 키 안내, 오른쪽 끝에 where(「보이는 줄 / 전체」)."""
    hint = _keys_hint(keys, keys, max(1, width - display_width(where) - 2) if where else width)
    if where:
        hint += " " * max(1, width - display_width(_plain(hint)) - display_width(where)) + _sgr(DIM, where)
    return hint


class _PageView:
    """고르지 않고 넘겨만 보는 탭의 넘긴 자리. 칸보다 길면 줄이지 않고 뒤를 자른다."""

    keys = ("up", "down", "pgup", "pgdn", "enter")  # 이 탭이 받는 키

    def __init__(self):
        self.top = 0
        self.moves: List[str] = []  # 아직 처리하지 않은 키

    def draw(self, lines: List[str], width: int, rows: int) -> List[str]:
        room = max(1, rows - 1)  # 맨 아래는 키 안내
        last = max(0, len(lines) - room)
        self.top = min(self.top, last)
        for k in self.moves:
            step = {"up": -1, "down": 1, "pgup": -room, "pgdn": room}.get(k, 0)
            self.top = min(max(0, self.top + step), last)
        self.moves = []
        shown = lines[self.top:self.top + room]
        where = f"{self.top + 1}–{self.top + len(shown)} / {len(lines)}" if last else ""
        body = (shown + [""] * (room - len(shown)))[:max(0, rows - 1)]
        return (body + [_bottom_line("↑ ↓ 넘겨 보기", where, width)])[:max(0, rows)]


class _ListView:
    """목록 탭 하나의 넘긴 자리 · 고른 줄 · 편 줄. 키는 쌓아 두었다가 그릴 때 그 칸의 크기로 처리한다."""

    keys = ("up", "down", "pgup", "pgdn", "enter", "right", "left", "esc")  # 이 탭이 받는 키
    hint = "↑ ↓ 줄 고르기 · → 펴기 · ← 접기"
    over = 0  # PgUp · PgDn으로 넘길 때 겹쳐 보일 줄 수

    def __init__(self):
        self.top = 0  # 0이면 맨 위(칸보다 길면 줄인 모양), 아니면 다 편 목록에서 첫 줄의 자리
        self.picked: Any = None  # 고른 줄의 이름
        self.opened: List[Any] = []  # 편 줄의 이름들. 이 목록은 하나까지만 편다. 바깥 값이라 집합에 못 넣는 꼴도 온다
        self.moves: List[str] = []  # 아직 처리하지 않은 키
        self._full: List[_Line] = []  # 다 편 목록
        self._at: Optional[int] = None  # 지난번 고른 줄의 자리. 앞줄이 늘거나 줄면 그만큼 따라 옮긴다

    def draw(self, first: List[str], groups: List[_Group], width: int, rows: int, foot: str = "") -> List[str]:
        """first는 묶음 위에, foot은 빈 줄을 두고 목록의 맨 아래에 놓는다."""
        self._first, self._groups, self._width = [_Line(l) for l in first], groups, width
        self._foot = [_Line(""), _Line(foot)] if foot else []
        self._room = max(1, rows - 1)  # 맨 아래는 키 안내
        self._lay()
        for k in self.moves:
            self._move(k)
        self.moves = []
        shown = self._screen()
        lines = [_sgr(BLUE, "▶") + x.text[1:] if x.key is not None and x.key == self.picked else x.text for x in shown]
        lines = (lines + [""] * (self._room - len(lines)))[:max(0, rows - 1)]
        where = f"{self.top + 1}–{self.top + len(shown)} / {len(self._full)}" if self.top else ""
        return (lines + [_bottom_line(self.hint, where, width)])[:max(0, rows)]

    def _lay(self) -> None:
        """편 글을 끼워 줄 목록을 다시 만들고 넘긴 자리를 맞춘다. 고른 줄 · 편 줄이 없어졌으면 푼다."""
        keys = [x.key for x in self._items() if x.key is not None]
        if self.picked not in keys:
            self._drop()
        self.opened = [key for key in self.opened if key in keys]
        groups, full = self._spread()
        self._full = full
        self._short, self._page = full[:self._room], self._room
        if len(full) > self._room and groups:
            self._short, self._page = self._fold(groups)
        at, self._at = self._at, None
        if self.picked is not None:
            self._at = self._span()[0]
            if self.top and at is not None:
                self.top = max(1, self.top + self._at - at)
        self.top = min(self.top, self._last_top())
        if self.picked is not None and not self._seen():
            self._show()

    def _items(self) -> List[_Line]:
        """지금 고를 수 있는 줄이 든 줄들."""
        return [x for g in self._groups for x in g.lines]

    def _fold(self, groups: List[_Group]) -> Tuple[List[_Line], int]:
        """칸보다 긴 목록의 줄인 모양 → (줄들, 첫 PgDn이 넘길 줄 수)."""
        return _fold_groups(self._first, groups, self._foot, self._room)

    def _spread(self) -> Tuple[List[_Group], List[_Line]]:
        """편 글을 끼운 (묶음들, 목록 전체의 줄들)."""
        groups = [_Group(g.head, [y for x in g.lines for y in [x] + self._body(x)]) for g in self._groups]
        full = list(self._first)
        for i, g in enumerate(groups):
            full += ([_Line("")] if i else []) + ([_Line(g.head)] if g.head else []) + g.lines
        return groups, full + self._foot

    def _drop(self) -> None:
        """고름과 펴기를 같이 푼다. 넘긴 자리보다 앞에 펴 있던 글만큼 자리를 당겨 보던 줄이 밀리지 않게 한다."""
        self.top -= sum(min(len(self._body(x)), max(0, self.top - i - 1)) for i, x in enumerate(self._full))
        self.picked, self.opened = None, []

    def _turn(self, fold: bool) -> bool:
        """고른 줄을 펴거나 접는다. 돌려줌: 바뀌었나."""
        want = [] if fold else [self.picked]
        changed = want != self.opened
        self.opened = want
        return changed

    def _body(self, x: _Line) -> List[_Line]:
        if x.key is None or x.key not in self.opened:
            return []
        if x.drawn:
            return list(x.drawn)
        indent = x.indent if self._width - x.indent >= _BODY_MIN else 2
        return [_Line(" " * indent + _sgr(DIM, l)) for part in x.body.splitlines()
                for l in _wrap(_plain(part), max(2, self._width - indent))]

    def _last_top(self) -> int:
        return max(0, len(self._full) - self._room)

    def _shown(self) -> List[_Line]:
        return self._full[self.top:self.top + self._room] if self.top else self._short

    def _screen(self) -> List[_Line]:
        """화면에 그릴 줄들."""
        return self._shown()

    def _span(self) -> Tuple[int, int, int]:
        """고른 줄의 자리, 편 글까지 센 끝, 화면에 보여야 할 끝(뒤에 고를 줄이 없으면 목록의 끝)."""
        p = next(i for i, x in enumerate(self._full) if x.key is not None and x.key == self.picked)
        e = p + len(self._body(self._full[p]))
        return p, e, e if any(x.key is not None for x in self._full[e + 1:]) else len(self._full) - 1

    def _seen(self, whole: bool = False) -> bool:
        """고른 줄이나 그 편 글이 화면에 있나. whole이면 보여야 할 끝까지 다 있나."""
        p, e, end = self._span()
        shown = set(self._shown())
        return all(x in shown for x in self._full[p:end + 1] if x.text) if whole else any(x in shown for x in self._full[p:e + 1])

    def _show(self, up: bool = False) -> None:
        """고른 줄이 편 글까지 보이게 되도록 조금만 넘긴다. 글이 칸보다 길면 첫 줄부터(up이면 끝줄까지) 보인다."""
        if self._seen(whole=True):
            return
        p, e, end = self._span()
        if up and self.top:
            self.top = min(self.top, max(p, e - self._room + 1))
        else:
            self.top = min(p, max(self.top, end - self._room + 1))
        self.top = min(max(1, self.top), self._last_top())

    def _move(self, k: str) -> None:
        if k in ("pgup", "pgdn"):
            room = max(1, self._room - self.over)
            step = -room if k == "pgup" else room if self.top else max(1, self._page - self.over)
            self.top = min(max(0, self.top + step), self._last_top())
            if self.picked is not None and not self._seen():
                self.picked = next((x.key for x in self._shown() if x.key is not None), None)
                if self.picked is None:
                    self._drop()
                    self._lay()
        elif k in ("enter", "right", "left", "esc"):
            fold = k in ("left", "esc") or (k == "enter" and self.picked in self.opened)
            if self.picked is not None and self._turn(fold):
                self._lay()
                self._show()
        elif self.picked is None:
            if k == "down":  # 넘겨 본 뒤면 화면에 보이는 첫 줄부터
                self.picked = next((x.key for x in self._full[self.top:] if x.key is not None), None)
                if self.picked is not None:
                    self._show()
        else:
            self._step(k == "up")
        self._at = self._span()[0] if self.picked is not None else None

    def _step(self, up: bool) -> None:
        """앞뒤 줄을 고른다. 편 글이 화면 밖에 남았으면 줄을 옮기지 않고 한 줄 넘긴다."""
        p, e, end = self._span()
        if not up and not self.top and not self._seen(whole=True):  # 줄인 모양에서 편 글이나 목록의 끝이 잘렸다
            self._show()
            return
        if e > p and self.top and (p < self.top if up else self.top < e and end >= self.top + self._room):
            self.top += -1 if up else 1
            return
        near = self._full[:p][::-1] if up else self._full[p + 1:]
        key = next((x.key for x in near if x.key is not None), None)
        if key is not None:
            self.picked = key
            self._show(up)
        elif up:
            self._drop()
            self.top = 0
            self._lay()


def _shift(lines: Sequence[_Line], by: int, width: int) -> List[_Line]:
    """줄들과 그 밑의 줄들을 by칸 들여 쓴다. 폭을 넘으면 자른다."""
    for x in lines:
        if x.text:
            x.text = " " * by + x.text
            x.text = x.text if display_width(_plain(x.text)) <= width else clip_ansi(x.text, width)
        x.indent += by
        x.mark += by if x.mark >= 0 else 0
        _shift(x.drawn, by, width)
    return list(lines)


def _cut_body(body: List[_Line], room: int, what: str) -> List[_Line]:
    """편 글을 room줄로 줄인다. pin인 줄을 먼저 남기고, 가린 자리에 「… n개 더 (↓)」를 둔다."""
    if len(body) <= room:
        return body
    if room < 1:
        return []
    order = [x for x in body if x.pin] + [x for x in body if not x.pin]
    if room == 1 and order[0].pin and order[0].key is None:  # 막힌 까닭은 접지 않는다
        return order[:1]
    kept = set(order[:room - 1])
    n = sum(x.count for x in body if x not in kept)
    more = _Line(_sgr(DIM, f"      … {what}{n}개 더 (↓)" if n else "      … 더 있음 (↓)"))
    at = next(i for i, x in enumerate(body) if x not in kept)
    return body[:at] + [more] + [x for x in body[at:] if x in kept]


class _ManyView(_ListView):
    """여러 줄을 같이 펴는 목록. 첫 묶음은 이름 줄들이고, 뒤 묶음은 맨 아래에 접어 두는 줄들이다.
    편 줄 밑에 또 펼 줄이 있을 수 있다. 사용자가 펴거나 접은 줄만 기억하고, 나머지는 auto인 맨 앞 줄 하나만 편다."""

    over = 1  # 화면의 첫 줄은 고른 줄에 가릴 수 있다(_screen)

    def __init__(self):
        super().__init__()
        self.chosen: Dict[Any, bool] = {}  # 사용자가 바꾼 줄의 이름 → 폈나. 목록을 한 번 못 읽어도 풀리지 않게, 없는 이름도 지우지 않는다
        self._docs: List[_Line] = []  # 번호를 받은 설계서 줄들
        self._read = False  # 줄인 모양을 떠나 편 글을 이어 읽는 중인가

    def _all(self) -> List[Tuple[_Line, Optional[_Line]]]:
        """(고를 수 있는 줄, 그 줄을 품은 줄)들. 접힌 줄의 밑까지 다 센다."""
        def walk(lines: Sequence[_Line], parent: Optional[_Line]):
            for x in lines:
                if x.key is not None:
                    yield x, parent
                yield from walk(x.drawn, x)
        return list(walk([x for g in self._groups for x in g.lines], None))

    def _items(self) -> List[_Line]:
        return self._spread()[1]

    def _picked(self) -> Tuple[Optional[_Line], Optional[_Line]]:
        """(고른 줄, 그 줄을 품은 줄)."""
        return next(((x, up) for x, up in self._all() if x.key == self.picked), (None, None))

    def _lay(self) -> None:
        up = self._picked()[1] if self.picked is not None else None
        if up is not None:  # 안쪽 줄을 보고 있으면 트랙의 차례가 바뀌어도 접지 않는다
            self.chosen.setdefault(up.key, True)
        lines = [x for x, _ in self._all()]
        first = next((x.key for x in lines if x.auto), None)
        self.opened = [x.key for x in lines if self.chosen.get(x.key, x.key == first)]
        for x in lines:
            if x.mark >= 0:
                x.text = x.text[:x.mark] + ("▾" if x.key in self.opened else "▸") + x.text[x.mark + 1:]
        self._docs = [x for x in self._spread()[1] if x.thread][:9]
        for i, x in enumerate(self._docs, 1):
            x.text = " " * x.indent + f"{i} 설계서"
        self.hint = _ListView.hint + (" · 숫자 = 설계서 열기" if self._docs else "")
        super()._lay()

    def _fold(self, groups: List[_Group]) -> Tuple[List[_Line], int]:
        """이름 줄을 먼저 다 두고 남은 자리를 편 줄에 준다. 고른 트랙이 먼저고 나머지는 위에서부터다."""
        names, tail = self._groups[0].lines, [x for g in self._groups[1:] for x in g.lines]
        top = self._first + [_Line(self._groups[0].head)]
        free = self._room - len(top) - len(names) - len(tail)
        if free < 0:
            lines = (top + _Group("", names + tail).folded(self._room - len(top)))[:self._room]
        else:
            x, up = self._picked()
            bodies = {y: self._body(y) for y in names + tail if y.key in self.opened}
            order = sorted(bodies, key=lambda y: y is not x and y is not up)
            whole = sum(map(len, bodies.values()))
            gap = [_Line("")] if tail and free - 1 >= min(whole, _FOLD_KEEP) else []  # 편 글이 아주 좁아지면 빈 줄을 뺀다
            free -= len(gap)
            give = {}
            for y in order:  # 편 줄마다 한 줄부터
                give[y] = min(1, len(bodies[y]), free)
                free -= give[y]
            for y in order:
                more = min(len(bodies[y]) - give[y], free)
                give[y] += more
                free -= more
            lines = list(top)
            for part, what in ((names, "남은 단계 "), (tail, "")):
                lines += gap if part is tail else []
                for y in part:
                    lines += [y] + (_cut_body(bodies[y], give[y], what) if y in bodies else [])
        shown = set(lines)
        page = next((i for i, y in enumerate(self._full) if i >= len(top) and y.text and y not in shown), self._room)
        return lines, max(1, min(self._room, page))

    def _body(self, x: _Line) -> List[_Line]:
        return [z for y in super()._body(x) for z in [y] + (self._body(y) if y.key is not None else [])]

    def _span(self) -> Tuple[int, int, int]:
        """안쪽에 고를 줄이 있으면 그 앞까지가 이 줄의 글이다."""
        p, e, end = super()._span()
        inner = next((i for i in range(p + 1, e + 1) if self._full[i].key is not None), None)
        return (p, e, end) if inner is None else (p, inner - 1, inner - 1)

    def _show(self, up: bool = False) -> None:
        """줄인 모양에서는 안쪽에 펼 줄이 있는 줄(트랙)을 골라도 넘기지 않는다. 다른 트랙이 화면에서 밀리지 않게 한다."""
        x = self._picked()[0]
        if not self.top and not self._read and x in self._short and any(y.key is not None for y in x.drawn):
            return
        super()._show(up)

    def _step(self, up: bool) -> None:
        self._read = not up and not self.top and not self._seen(whole=True)
        super()._step(up)
        self._read = False

    def _move(self, k: str) -> None:
        """고른 줄이 바뀌면 그 키 안에서 다시 배치한다. 자리는 고른 줄이 먼저 받아서, 미루면 키 없이 다음 그리기에서 화면이 바뀐다."""
        was = self.picked
        super()._move(k)
        if self.picked is not None and self.picked != was:
            self._lay()

    def _screen(self) -> List[_Line]:
        """편 글을 넘겨 고른 줄이 위로 나갔으면 화면의 첫 줄에 고른 줄을 붙여 둔다."""
        shown = self._shown()
        if self.top and self.picked is not None and self._span()[0] < self.top:
            return [self._full[self._span()[0]]] + shown[1:]
        return shown

    def threads(self) -> List[Optional[str]]:
        """숫자 키 n마다 스레드 id. 화면에 없는 줄의 자리는 None이다."""
        shown = set(self._screen())
        return [x.thread if x in shown else None for x in self._docs]

    def _drop(self) -> None:
        """고름만 푼다. 편 줄은 그대로 둔다."""
        self.picked = None

    def _turn(self, fold: bool) -> bool:
        """한 단계 펴거나 접는다. 이미 편 줄을 또 펴면 안쪽의 첫 줄로 내려가 편다. 접힌 안쪽 줄을 접으면 품은 줄을 접는다."""
        x, up = self._picked()
        inner = [y for y in x.drawn if y.key is not None]
        if not fold:
            if self.picked in self.opened:
                if not inner:
                    return False
                self.chosen[self.picked] = True
                self.picked = inner[0].key
            self.chosen[self.picked] = True
            return True
        if self.picked in self.opened or up is not None:  # 접으면 줄인 모양으로 돌아간다
            self.top, self._at = 0, None
        if self.picked in self.opened:
            open_inner = [y.key for y in inner if y.key in self.opened]
            for key in open_inner or [self.picked]:
                self.chosen[key] = False
            return True
        if up is None:
            return False
        self.picked = up.key
        self.chosen[up.key] = False
        return True


def _waiting_text(x: dict) -> str:
    return _plain(x.get("제목") or x.get("글"))


_LATER_RE = re.compile(r"\s*할 때:\s*(.*?)(?:(?<=[.!?])\s+|\n\s*|$)(.*)", re.DOTALL)


def _later(x: dict) -> Optional[Tuple[str, str]]:
    """글이 「할 때:」로 시작하는 부탁 → (제목, 그때). 그때는 그 뒤 첫 문장이다. 제목이 없으면 나머지 글이 제목이다. 다른 부탁이면 None."""
    m = _LATER_RE.match(str(x.get("글") or ""))
    if not m:
        return None
    when, rest = _plain(m.group(1)), _plain(m.group(2))
    title = _plain(x.get("제목")) or rest
    return (title, when) if title else (when, "")


def _asks_groups(state: dict, width: int) -> List[_Group]:
    """안 끝낸 부탁 → 「바로 가능」(맡긴 날과 제목)과 「나중에」(제목과 그때). 실수노트에 있는 것은 빼고 뺀 수를 적는다.
    오래된 것이 위다. 시각이 없는 줄(옛 플러그인의 결과)은 맨 앞에 번호순으로 둔다."""
    cell, own = state["남은 부탁"], own_asks(state)
    if not cell["ok"]:
        return [_Group(_styled_head(f"{LABEL_READY} · {LABEL_LATER} ?", "", width), [_Line(_fit(f"  모름 ({_plain(cell['why'])})", width))])]
    items = sorted(((_epoch_of(x.get("시각")), x) for x in own),
                   key=lambda p: (p[0] is not None, p[0] or 0, p[1]["번호"]))
    gap = 5 if width >= _WIDE_MIN else 2
    ready, later = [], []
    for at, x in items:
        said = _later(x)
        if said:
            later.append((x, *said))
            continue
        day = datetime.fromtimestamp(at).strftime("%m-%d") if at is not None else ""
        ready.append(_Line(_columns([(day, 5, "<", 2), (_waiting_text(x), None, "<", 0)], width, gap=gap),
                           1, x.get("번호"), str(x.get("글") or ""), 2 + 5 + gap))
    when_w = min(_widest(when for _, _, when in later), max(0, (width - 4) // 2))  # 그때는 절반까지다. 전체는 펴면 나온다
    waits = [_Line(_columns([(title, None, "<", 0), (when, when_w, "<", DIM)], width), 1, x.get("번호"), str(x.get("글") or ""))
             for x, title, when in later]
    moved = len(cell["items"]) - len(own)
    extra = f"  실수노트에 있는 것 {moved}건은 뺌" if moved else ""
    return [_Group(_styled_head(f"{name} {len(lines)}", "", width, more), lines or [_Line(_sgr(2, "  없음"))])
            for name, lines, more in ((LABEL_READY, ready, extra), (LABEL_LATER, waits, ""))]


def _promise_lines(rows: List[Tuple[str, int, dict]], cell: dict, width: int) -> List[_Line]:
    """(날짜 칸, 색, 약속)들 → 줄들. 칸을 못 읽었으면 「모름」과 까닭이 뒤에 붙는다."""
    day_w = max([display_width(d) for d, _, _ in rows] or [0])
    lines = [_Line(_columns([(day, day_w, "<", code), (_waiting_text(x), None, "<", 0)], width),
                   1, x.get("번호"), str(x.get("글") or ""), 2 + day_w + 2) for day, code, x in rows]
    return lines if cell["ok"] else lines + [_Line(_fit(f"  모름 ({_plain(cell['why'])})", width))]


def _late_groups(state: dict, width: int, now: float) -> List[_Group]:
    """날짜가 지났거나 오늘인 약속의 묶음. 하나도 없으면 묶음이 없다.
    장부가 센 「오늘」이 지금 날짜와 다르면(앞 값이 묵었다) 「오늘」을 쓰지 않는다. 앞으로의 것의 「내일」도 같다."""
    cell, rows = state["날짜 지남"], []
    fresh = state["장부"]["오늘"] == datetime.fromtimestamp(now).date().isoformat()
    for x in cell["items"]:
        day = x["날짜"][5:]
        if x.get("오늘"):
            rows.append(("오늘", YELLOW, x) if fresh else (day, DIM, x))
        else:
            rows.append((f"{day} 지남", RED, x))
    head = f"{LABEL_DUE} {len(rows) if cell['ok'] else '?'}"
    lines = _promise_lines(rows, cell, width)
    return [_Group(_styled_head(head, "", width, color=YELLOW), lines)] if lines else []


def _promises_group(state: dict, width: int, now: float) -> _Group:
    """앞으로 다시 확인할 것: 가까운 날 순 → 날짜 없는 것의 수."""
    coming = state["다음 약속"]
    fresh = state["장부"]["오늘"] == datetime.fromtimestamp(now).date().isoformat()
    tomorrow = (date.fromisoformat(state["장부"]["오늘"]) + timedelta(days=1)).isoformat()
    dated = sorted((x for x in coming["items"] if "날짜" in x), key=lambda x: (x["날짜"], x["번호"]))
    rows = [("내일", YELLOW, x) if fresh and x["날짜"] == tomorrow else (x["날짜"][5:], DIM, x) for x in dated]
    lines = _promise_lines(rows, coming, width)
    undated = len(coming["items"]) - len(dated)
    if undated:
        lines.append(_Line(_sgr(2, _fit(f"  날짜 없는 것 {undated}건", width)), undated))
    extra = "  가까운 날 순" if width >= _WIDE_MIN else ""
    return _Group(_styled_head(LABEL_DATED, "", width, extra), lines or [_Line(_sgr(2, "  없음"))])


def _ledger_top(ledger, width: int, now: float, name: str = "") -> Tuple[List[str], Optional[dict]]:
    """장부 현황 {ok, why, at, state} → (맨 위 줄들, 그릴 state). state가 None이면 맨 위 줄에 까닭만 있다. name은 「모름」 앞에 붙는다."""
    if not isinstance(ledger, dict):
        return [_fit(f"{name}모름 (장부 결과 없음)", width)], None
    state = ledger.get("state")
    if state is None:
        return ["읽는 중" if ledger.get("ok") is None else _fit(f"{name}모름 ({_plain(ledger.get('why'))})", width)], None
    if ledger.get("ok"):
        return [], state
    return [_squeeze("⚠ 장부 못 읽음: ", ledger.get("why"), f" ({_when(ledger.get('at'), now)}에 읽은 값)", width)], state


_ENDED_OLD = "플러그인이 옛 판이라 끝난 것을 받지 못함"
_MOVED_OLD = "플러그인이 옛 판이라 옮긴 것을 받지 못함"


def _moved_places(state: dict) -> Dict[int, str]:
    """장부 줄 번호 → 옮긴 일이 간 곳의 이름: 열린 부탁 · 약속의 제목이나 도는 트랙의 이름. 못 읽은 칸은 건너뛴다."""
    out: Dict[int, str] = {}
    for name in ("남은 부탁", "날짜 지남", "다음 약속", "도는 트랙"):
        cell = state.get(name)
        for x in cell["items"] if isinstance(cell, dict) and cell.get("ok") else []:
            text = f"트랙 {_plain(x['트랙'])}" if name == "도는 트랙" else _waiting_text(x)
            if text and x.get("번호") is not None:
                out[x["번호"]] = text
    return out


def _moved_group(state: dict, width: int, now: float) -> _Group:
    """다른 줄로 옮긴 부탁 · 약속: 옮긴 날 · 제목 · 간 곳. 늦게 옮긴 것이 위다. 간 곳을 못 찾으면 장부의 줄 번호다. 펴면 맡긴 글과 간 곳이다.
    「옮긴 것」 칸이 없으면(옛 플러그인의 결과) 「없음」이 아니라 「모름」이다."""
    cell = state.get("옮긴 것")
    if not isinstance(cell, dict) or not cell["ok"]:
        why = _plain(cell["why"]) if isinstance(cell, dict) else _MOVED_OLD
        return _Group(_styled_head("옮긴 것 ?", "", width), [_Line(_fit(f"  모름 ({why})", width))])
    places = _moved_places(state)
    today = datetime.fromtimestamp(now).date()
    rows = []
    for at, x in sorted(((_epoch_of(x.get("닫은 시각")), x) for x in cell["items"]),
                        key=lambda p: (p[0] is None, -(p[0] or 0), -p[1]["번호"])):
        end = datetime.fromtimestamp(at) if at is not None else None
        day = "" if end is None else "오늘" if end.date() == today else end.strftime("%m-%d")
        rows.append((day, x, places.get(x["마지막 줄"]) or f"장부 {x['마지막 줄']}번 줄"))
    gap = 5 if width >= _WIDE_MIN else 2
    room = width - 2 - 5 - 2 * gap  # 제목과 간 곳이 나눠 쓰는 폭. 간 곳은 절반까지다
    place_w = min(max([display_width(p) + 2 for _, _, p in rows] or [0]), max(0, room // 2))
    lines = [_Line(_columns([(day, 5, "<", 2), (_waiting_text(x), None, "<", 0), (f"→ {place}", place_w, "<", 0)], width, gap=gap),
                   1, ("옮긴 것", x["번호"]), f"맡긴 글: {x.get('글') or ''}\n간 곳: {place}", 2 + 5 + gap)
             for day, x, place in rows]
    return _Group(_styled_head(f"옮긴 것 {len(rows)}", "", width), lines or [_Line(_sgr(2, "  없음"))])


def _ended_group(state: dict, width: int, now: float) -> _Group:
    """끝난 부탁 · 약속: 닫은 날과 제목. 늦게 닫은 것이 위다. 약속은 제목 앞에 「약속」을 붙인다. 펴면 맡긴 글 · 끝난 시각 · 닫을 때 적은 글이다.
    「끝난 것」 칸이 없으면(옛 플러그인의 결과) 「없음」이 아니라 「모름」이다."""
    cell = state.get("끝난 것")
    if not isinstance(cell, dict) or not cell["ok"]:
        why = _plain(cell["why"]) if isinstance(cell, dict) else _ENDED_OLD
        return _Group(_styled_head("끝난 것 ?", "", width), [_Line(_fit(f"  모름 ({why})", width))])
    today = datetime.fromtimestamp(now).date()
    items = sorted(((_epoch_of(x.get("닫은 시각")), x) for x in cell["items"]),
                   key=lambda p: (p[0] is None, -(p[0] or 0), -p[1]["번호"]))
    gap = 5 if width >= _WIDE_MIN else 2
    lines = []
    for at, x in items:
        end = datetime.fromtimestamp(at) if at is not None else None
        day = "" if end is None else "오늘" if end.date() == today else end.strftime("%m-%d")
        promise = x.get("종류") == "약속"
        body = "\n".join((f"맡긴 글: {x.get('글') or ''}", f"끝난 시각: {end.strftime('%m-%d %H:%M') if end else '모름'}",
                          f"어떻게 끝났나: {x.get('닫는 글') or '적지 않음'}"))
        text = (("약속 " if promise else "") + _waiting_text(x), None, "<",
                (lambda cut: _sgr(DIM, cut[:2]) + cut[2:]) if promise else 0)
        lines.append(_Line(_columns([(day, 5, "<", 2), text], width, gap=gap), 1, x.get("번호"), body, 2 + 5 + gap))
    return _Group(_styled_head("끝난 것", "", width, f"  최근 {cell['며칠']}일"), lines or [_Line(_sgr(2, "  없음"))])


class _PairView:
    """d로 바꾸는 화면 둘(지휘 대기 탭의 남은 것 · 끝난 것, 실수노트 탭의 고칠 것 · 고친 것).
    넘긴 자리 · 고른 줄 · 편 줄은 화면마다 따로 기억한다. 새로 켜면 앞의 것이다."""

    keys = _ListView.keys + ("d",)

    def __init__(self):
        self.ended = False  # 뒤의 화면(끝난 것 · 고친 것)을 보고 있나
        self.lists = (_ListView(), _ListView())  # 앞의 화면, 뒤의 화면
        self.moves: List[str] = []  # 아직 처리하지 않은 키

    def take(self) -> _ListView:
        """쌓인 키를 차례로 나눈다: d는 화면을 바꾸고 다른 키는 그때 보던 화면의 목록에 넘긴다. 돌려줌: 지금 화면의 목록."""
        for k in self.moves:
            if k == "d":
                self.ended = not self.ended
            else:
                self.lists[self.ended].moves.append(k)
        self.moves = []
        self.lists[not self.ended].moves = []  # 안 보이는 화면에 남은 키는 버린다(돌아왔을 때 줄이 저절로 움직이지 않게)
        return self.lists[self.ended]


def _pair_pick(pair: Tuple[str, str], ended: bool, width: int) -> str:
    """화면 둘의 이름(pair)에서 고르는 줄. 보고 있는 화면은 [ ]와 굵은 글씨다. 좁으면 들여쓰기, 키 안내 차례로 뺀다."""
    names = [f"[{n}]" if i == ended else n for i, n in enumerate(pair)]
    used, hint = sum(map(display_width, names)) + 2, "d 바꾸기"
    indent = 2 if used + 2 + 2 + display_width(hint) <= width else 0
    left = width - indent - used - display_width(hint)
    if left < 2:
        return _fit("  ".join(names), width)
    line = "  ".join(_sgr(BOLD, n) if i == ended else n for i, n in enumerate(names))
    return " " * indent + line + " " * min(left, 10) + _sgr(DIM, hint)


def _draw_pair(pair: Tuple[str, str], view: _PairView, shown: _ListView, first: List[str], groups: List[_Group],
               width: int, rows: int, foot: str = "") -> List[str]:
    """고르는 줄과 지금 화면의 목록. 고르는 줄은 목록 밖에 그려, 목록을 넘겨도 남는다."""
    top = [_pair_pick(pair, view.ended, width)] + ([""] if rows >= _TAB_GAP_ROWS - 2 else [])  # 탭 줄 아래 빈 줄과 대략 같은 높이에서 띄운다(경고 줄이 있으면 한 줄 어긋난다)
    return (top + shown.draw(first, groups, width, max(0, rows - len(top)), foot))[:max(0, rows)]


def _draw_waiting_tab(model: dict, width: int, rows: int, now: float, view: _PairView, clock: str):
    """지휘 대기 탭."""
    shown = view.take()
    groups: List[_Group] = []
    try:
        first, state = _ledger_top(model.get("ledger"), width, now)
        if state is not None and not state["장부"]["있음"]:
            first = first + ["장부 아직 없음"]
        elif state is not None and view.ended:
            groups = [_ended_group(state, width, now), _moved_group(state, width, now)]
        elif state is not None:
            groups = _late_groups(state, width, now) + _asks_groups(state, width) + [_promises_group(state, width, now)]
    except (KeyError, TypeError, ValueError, AttributeError):  # 플러그인의 결과 꼴이 바뀌어도 칸은 돈다
        first, groups = ["모름 (결과 꼴이 다름)"], []
    return _draw_pair(("남은 것", "끝난 것"), view, shown, first, groups, width, rows), []


_MISS_NONE = "기록 없음"


def _miss_day(day: Optional[str], today: str, now: float) -> str:
    """마지막으로 난 날. 장부가 센 「오늘」이 지금 날짜와 다르면(앞 값이 묵었다) 「오늘」 · 「어제」를 쓰지 않는다."""
    if day is None:
        return ""
    if today == datetime.fromtimestamp(now).date().isoformat():
        if day == today:
            return "오늘"
        if day == (date.fromisoformat(today) - timedelta(days=1)).isoformat():
            return "어제"
    return day[5:]


def _miss_body(x: dict, row: str) -> str:
    """편 글: 원인 전체(줄 row에서 잘렸을 때만) · 가장 최근 기록 · 고칠 것. 옛 플러그인의 결과에는 「최근 기록」이 없어 원인과 고칠 것만 적는다."""
    cause = str(x["원인"])
    parts = [cause]
    if "최근 기록" in x:
        parts = [] if _plain(cause) in _plain(row) else [cause]
        parts.append(_MISS_NONE if x["최근 기록"] is None else f"최근 {x['마지막'][5:]}: {x['최근 기록']}")
    if x["고칠 것"]:
        parts.append(f"고칠 것: {x['고칠 것']}")
    return "\n".join(parts)


def _miss_side(x: dict, group: str, today: str, now: float) -> str:
    """줄 오른쪽의 날짜. 고칠 예정과 고치고 확인 중은 「고칠 것」 머리말의 괄호 안 날짜이고(없으면 빈칸), 나머지는 마지막으로 난 날이다."""
    if group not in (LABEL_PLANNED, LABEL_TRIAL):
        return _miss_day(x["마지막"], today, now)
    plan = str(x["고칠 것"]).strip()
    # 「고칠 예정」은 맨 앞의 머리말만 본다. 뒤에 적힌 셀 날을 고칠 날로 읽지 않는다
    word, tail, at = (_MISS_TRIAL, " 셈", plan.find(f"{_MISS_TRIAL}(")) if group == LABEL_TRIAL else (_MISS_PLANNED, "까지", 0)
    m = _MISS_DATE_RE.match(plan, at + len(word)) if at >= 0 and plan.startswith(word, at) else None
    return "" if m is None else m.group(1) + tail


def _miss_row(x: dict, side: Tuple[str, int, int], mark: str, count_w: int, width: int) -> Tuple[str, str, int]:
    """실수 한 줄 → (줄, 줄에 적힌 이름, 이름이 시작하는 자리). side는 오른쪽 글 · 그 폭 · 색이고, 0번이면 횟수를 비운다."""
    text, side_w, color = side
    lead = 2 + (count_w + 2 if count_w else 0)
    room = width - lead - (side_w + 2 if side_w else 0)
    if room < _FILL_MIN:  # 날짜를 빼거나, 기록이 없는 줄이면 빈 횟수 칸을 뺀다
        side_w, lead = (0, lead) if x["횟수"] else (side_w, 2)
        room = width - lead - (side_w + 2 if side_w else 0)
    name = _fit(_plain(x["원인"]), max(1, room - display_width(mark)))
    count = " " * (count_w - display_width(f"{x['횟수']}번")) + f"{x['횟수']}번  " if x["횟수"] else " " * (lead - 2)
    line = "  " + count + name + (_sgr(RED, mark) if mark else "") + " " * max(0, room - display_width(name + mark))
    return line + (f"  {' ' * (side_w - display_width(text))}{_sgr(color, text)}" if side_w else ""), name, lead


def _miss_lines(items: List[dict], group: str, count_w: int, today: str, width: int, now: float) -> List[_Line]:
    """못 막은 실수 한 묶음의 줄들: 횟수 · 이름 · 날짜. 많이 난 것, 늦게 난 것이 위다. 막은 뒤 또 난 실수는 이름 뒤에 「재발」을 붙인다(첫 묶음은 제목에 있다)."""
    out = []
    sides = {x["ID"]: _miss_side(x, group, today, now) for x in items if x["횟수"]}
    day_w = _widest(sides.values())
    for x in sorted(sorted(items, key=lambda x: x["마지막"] or "", reverse=True), key=lambda x: -x["횟수"]):
        # 기록이 없으면 원장과 「기록」이 어긋난 것이다. 횟수를 비우고 날짜 자리에 적는다. 좁아도 이름보다 먼저 지킨다
        side = (sides[x["ID"]], day_w, DIM) if x["횟수"] else (_MISS_NONE, display_width(_MISS_NONE), YELLOW)
        mark = f"  {LABEL_AGAIN}" if group != LABEL_NO_PLAN and x["묶음"] == _MISS_AGAIN else ""
        line, name, lead = _miss_row(x, side, mark, count_w, width)
        out.append(_Line(line, 1, x["ID"], _miss_body(x, name), lead))
    return out


def _fixed_lines(items: List[dict], width: int) -> List[_Line]:
    """막은 실수의 줄들: 횟수 · 이름 · 고친 날, 그 아래에 막는 것. 늦게 고친 것이 위다. 펴면 줄에서 잘린 이름의 전체가 나온다."""
    out = []
    count_w = _widest(f"{x['횟수']}번" for x in items if x["횟수"])
    sides = [f"{x['장치 날짜'][5:]} 고침" for x in items]
    side_w = _widest(sides)
    for x, side in sorted(zip(items, sides), key=lambda p: p[0]["장치 날짜"], reverse=True):
        line, name, lead = _miss_row(x, (side, side_w, DIM), "", count_w, width)
        cause, indent = _plain(x["원인"]), lead if width - lead >= _BODY_MIN else 2
        out.append(_Line(line, 1, x["ID"], cause if name != cause else "", lead))
        out += [_Line(" " * indent + _sgr(DIM, l)) for l in _wrap(f"막는 것: {_plain(x['놓인 자리'])}", max(2, width - indent))]
    return out


def _fixed_count(model: dict) -> str:
    """막은 실수 수. 칸이 없거나(옛 플러그인) 못 읽었으면 「모름」. 못 읽은 줄이 있으면 뒤에 「?」."""
    try:
        cell = model["ledger"]["state"]["실수"]
        return f"{len(cell['막은 것'])}{'?' if cell['못 읽은 줄'] else ''}" if cell["ok"] else "모름"
    except (KeyError, TypeError):
        return "모름"


def _misses_body(state: dict, fixed: bool, width: int, now: float) -> Tuple[List[str], List[_Group], str]:
    """장부 현황의 「실수」 칸 → (묶음 위 줄들, 묶음들, 맨 아래 줄). fixed면 고친 것이다."""
    if not state["장부"]["있음"]:
        return [_fit("실수노트 모름 (장부 아직 없음)", width)], [], ""
    if "실수" not in state:
        return [_fit("실수노트 모름 (플러그인이 옛 판임)", width)], [], ""
    cell, today = state["실수"], state["장부"]["오늘"]
    if not cell["ok"]:
        return [_fit(f"실수노트 모름 ({_plain(cell['why'])})", width)], [], ""
    if fixed and "막은 것" not in cell:
        return [_fit("고친 것 모름 (플러그인이 옛 판임)", width)], [], ""
    if fixed:
        done = cell["막은 것"]
        groups = [_Group(_styled_head(f"고친 것 {len(done)}", "", width), _fixed_lines(done, width))] if done else []
    else:
        count_w = _widest(f"{x['횟수']}번" for x in cell["items"] if x["횟수"])
        by_name = _miss_groups(cell)
        groups = [_Group(_styled_head(f"{name} {len(by_name[name])}", "", width, color=color),
                         _miss_lines(by_name[name], name, count_w, today, width, now))
                  for name, color in _MISS_GROUPS if by_name[name]]
    broken = cell["못 읽은 줄"]
    if broken:
        row_w = max(display_width(f"원장 {x['행']}행") for x in broken)
        head, extra = f"못 읽은 줄 {len(broken)}", "  원장을 고치면 사라진다"
        groups.append(_Group(_styled_head(head, "", width, extra if display_width(head + extra) <= width else ""), [
            _Line(_columns([(f"원장 {x['행']}행", row_w, "<", 0), (_plain(x["이유"]), None, "<", 0)], width),
                  1, ("행", x["행"]), str(x["이유"]), 2 + row_w + 2) for x in broken]))
    week = cell["최근 7일"]
    foot = f"최근 7일 발생 {week['새로 난 실수']} · 해결 {week['막아 끝낸 실수']}"
    none = "프로그램으로 막은 실수 없음" if fixed else "프로그램으로 못 막은 실수 없음"
    return [] if groups else [_fit(none, width)], groups, _fit(foot, width)


def _draw_misses_tab(model: dict, width: int, rows: int, now: float, view: _PairView, clock: str):
    """실수노트 탭."""
    shown = view.take()
    groups: List[_Group] = []
    foot = ""
    try:
        first, state = _ledger_top(model.get("ledger"), width, now, "실수노트 ")
        if state is not None:
            more, groups, foot = _misses_body(state, view.ended, width, now)
            first = first + more
    except (KeyError, TypeError, ValueError, AttributeError):  # 플러그인의 결과 꼴이 바뀌어도 칸은 돈다
        first, groups, foot = [_fit("실수노트 모름 (결과 꼴이 다름)", width)], [], ""
    left = _misses_count(model)
    pair = (f"고칠 것 {'모름' if left == '?' else left}", f"고친 것 {_fixed_count(model)}")
    return _draw_pair(pair, view, shown, first, groups, width, rows, foot), []


def _when(at, now: float) -> str:
    """시각 → 「16:58」. 오늘이 아니면 날짜도 적는다."""
    day = datetime.fromtimestamp(at) if _num(at) else None
    if day is None:
        return "모르는 때"
    return day.strftime("%H:%M" if day.date() == datetime.fromtimestamp(now).date() else "%m-%d %H:%M")


# 살펴볼 것의 종류(usage_tally.py가 준 이름) → 까닭 · 해 볼 것 · 수 뒤에 붙일 말
_USAGE_WATCH = {
    "압축": ("대화가 길어져 자주 압축된다", "작업이 끝나면 새 대화로 시작한다", ""),
    "처음부터 다시 읽음": ("저장이 풀려 처음부터 다시 읽은 일이 늘었다",
                  "한 시간 넘게 쉰 대화는 이어 가지 말고 새 대화로 시작한다", ""),
    "다시 못 쓴 비율": ("저장해 둔 대화를 다시 쓰는 몫이 줄었다", "같은 일을 하면서 대화를 여러 번 새로 열었는지 본다", " 다시 못 씀"),
    "서브에이전트 몫": ("서브에이전트가 쓰는 몫이 늘었다", "부른 서브에이전트 가운데 직접 해도 되는 일이 있었는지 본다", ""),
}
# 문제없는 것: 종류 → 두 기간에서 읽을 칸 · 넓은 칸의 이름 · 좁은 칸의 이름 · 단위
_USAGE_FINE = (("다시 못 쓴 비율", "다시 쓴 비율", "저장해 둔 대화를 다시 쓴 비율", "다시 쓴 비율", "%"),
               ("서브에이전트 몫", "서브에이전트 몫", "서브에이전트가 쓴 몫", "서브에이전트가 쓴 몫", "%"),
               ("처음부터 다시 읽음", "처음부터 다시 읽음", "저장이 풀려 처음부터 다시 읽음", "처음부터 다시 읽음", "번"),
               ("압축", "압축", "대화가 길어져 압축됨", "압축", "번"))
_MODEL_RE = re.compile(r"claude-([a-z]+)-(\d{1,2})(?:-(\d{1,2}))?(?:-\d{8})?")
WEEK_OLD_S = 3600  # 주간 한도 파일이 이보다 오래 안 바뀌었으면 몇 시간 전 값인지 적는다


def _tokens_text(n) -> str:
    """토큰 수 → 「30억」 · 「3.4억」 · 「120만」 · 「9,999」. 반올림하고, 그 단위로 10이 안 되면 소수 한 자리까지 적는다."""
    for unit, name in ((10 ** 8, "억"), (10 ** 4, "만")):
        if round(n / unit * 10 ** 4) >= 10 ** 4:
            v = round(n / unit, 1)
            return (f"{v:g}" if v < 10 else f"{round(n / unit):,}") + name
    return f"{n:,}"


def _usage_value(v, unit: str) -> str:
    """횟수나 비율 → 「8번」 · 「96%」. 비율은 정수로 반올림한다. 그 기간에 쓴 것이 없어 비율이 없으면 「-」."""
    return "-" if v is None else f"{v:,}번" if unit == "번" else f"{v:.0f}%"


def _model_name(raw: str) -> str:
    m = _MODEL_RE.fullmatch(raw)
    return f"{m.group(1).capitalize()} {'.'.join(x for x in m.group(2, 3) if x)}" if m else _plain(raw)


def _usage_bars(new, old, texts: Tuple[str, str], color: int, width: int) -> List[str]:
    """두 기간의 막대와 수. 좁으면 수가 잘리지 않게 막대부터 줄인다."""
    gap, bar_w = (3, 20) if width >= _WIDE_MIN else (2, 10)
    name_w = display_width("최근 7일")
    bar_w = max(0, min(bar_w, width - 2 - name_w - gap - 2 - max(map(display_width, texts))))
    top = max(new or 0, old or 0)
    return [_fit(f"  {_pad(name, name_w)}{' ' * gap}", width).replace("그 전", _sgr(DIM, "그 전"))
            + (_sgr(code, _pad(_bar(v, top, bar_w), bar_w)) + "  " if bar_w else "") + text
            for name, v, code, text in (("최근 7일", new, color, texts[0]), ("그 전", old, DIM, texts[1]))]


def _week_line(model: dict, width: int, now: float) -> str:
    """주간 한도 한 줄. 상태판이 읽어 둔 값만 쓴다. 새로 시작하는 시각을 모르거나 지났으면 「모름」."""
    u = (model.get("machine") or {}).get("usage") or {}
    week, end, at = u.get("week"), u.get("week_end"), u.get("at")
    if not _num(week) or not _num(end) or now >= end:
        return "  주간 한도 모름"
    old = f" ({int((now - at) // 3600)}시간 전 값)" if _num(at) and now - at > WEEK_OLD_S else ""
    day = datetime.fromtimestamp(end).strftime("%m-%d %H:%M" if width >= _WIDE_MIN else "%m-%d")
    line = _fit(f"  주간 한도 {week:.0f}% 씀{old} · {day}에 새로 시작", width)
    return line if old else _sgr(DIM, line)  # 묵은 값은 흐리게 하지 않는다


def _usage_watch(x: dict, width: int) -> List[str]:
    """살펴볼 것 하나: 해 볼 것 · 까닭과 두 기간의 값 · 많은 세션(횟수인 둘에만). 좁으면 값을 남기고 까닭을 줄인다."""
    why, todo, tail = _USAGE_WATCH[x["종류"]]
    old, new = (_usage_value(x[k], x["단위"]) for k in ("그 전", "최근 7일"))
    values = f"  {old} → {new}{tail}"
    lines = [_sgr(BOLD, _fit(f"  {todo}", width)),
             _fit("  " + _fit(why, max(1, width - 2 - display_width(values))) + values, width).replace(new + tail, _sgr(YELLOW, new + tail))]
    if x.get("많은 세션"):
        head = "  많은 세션: "
        lines.append(_sgr(DIM, _fit(head + _usage_many(x["많은 세션"], max(1, width - display_width(head))), width)))
    return lines


def _usage_many(sessions: List[dict], width: int) -> str:
    """많은 세션 → 「이름 12번 (대화 2개) · …」. 이름이 같은 대화는 횟수를 더해 한 번만 쓴다. 많은 것이 앞이다. 받은 것만 더한다.
    넘치면 뒤의 것을 「외 n개」로 줄이고, 하나도 안 들어가면 그 이름을 줄여 횟수를 남긴다."""
    by_name: Dict[str, List[int]] = {}
    for x in sessions:
        by_name.setdefault(_plain(x["이름"]), []).append(x["횟수"])
    room = width - (display_width(f" 외 {len(by_name) - 1}개") if len(by_name) > 1 else 0)
    texts = []
    for name, ns in sorted(by_name.items(), key=lambda p: -sum(p[1])):
        tail = f" {sum(ns):,}번" + (f" (대화 {len(ns)}개)" if len(ns) > 1 else "")
        texts.append(_fit(name, max(1, room - display_width(tail))) + tail)
    return _some_names(texts, width)


def _usage_fine(new: dict, old: Optional[dict], watch: List[str], width: int) -> List[str]:
    """문제없는 것: 살펴볼 것이 아닌 종류를 두 기간의 수로. 다 살펴볼 것이면 빈 목록."""
    wide = width >= _WIDE_MIN
    rows = [(long if wide else short, _usage_value(new[key], unit), _usage_value(old[key], unit) if old else "")
            for kind, key, long, short, unit in _USAGE_FINE if kind not in watch]
    if not rows:
        return []
    heads = ("최근 7일", "그 전")
    widths = [max(display_width(t) for t in [h] + [r[i + 1] for r in rows]) for i, h in enumerate(heads)]
    gap = 5 if wide else 2

    def row(name: str, a: str, b: str, color: int = 0) -> str:
        return _columns([(name, None, "<", 0), (a, widths[0], ">", 0), (b, widths[1], ">", color)], width, gap=gap)

    if wide:  # 견줄 그 전이 없으면 나빠지지 않았다고 말하지 않는다
        extra = "  그 전 7일보다 2배 넘게 나빠지지 않았다" if old else ""
        top = [_styled_head("문제없는 것", "", width) + _sgr(DIM, extra), _sgr(DIM, row("", *heads))]
    else:
        cols = row("", *heads).strip()
        top = [_styled_head("문제없는 것", cols, width)]
    return top + [row(*r, color=DIM) for r in rows]


def _usage_models(new: dict, width: int) -> List[str]:
    """최근 7일의 모델별 몫. 1%에 못 미치는 것은 「그 밖」으로 묶는다."""
    by_name: Dict[str, int] = {}
    for raw, n in new["모델별"].items():
        by_name[_model_name(raw)] = by_name.get(_model_name(raw), 0) + n
    total = new["토큰"]
    big = [(name, n) for name, n in sorted(by_name.items(), key=lambda x: (-x[1], x[0])) if n * 100 >= total]
    parts = [f"{name} {100 * n / total:.0f}%" for name, n in big if n]
    rest = sum(by_name.values()) - sum(n for _, n in big)
    if rest:
        parts.append(f"그 밖 {100 * rest / total:.0f}%" if rest * 100 >= total else "그 밖 1% 미만")
    return ["  " + line for line in _fold(parts, max(2, width - 2))] or ["  쓴 것 없음"]


def _usage_body(r: dict, week: str, width: int, clock: str) -> List[str]:
    """usage_tally.py의 「다 셈」 결과 → 줄들. 값과 살펴볼 것은 받은 그대로 쓴다. 꼴이 다르면 KeyError 등을 낸다."""
    new, old, watch = r["최근 7일"], r["그 전"], r["살펴볼 것"]
    if watch is None:
        lines = [_styled_head("살펴볼 것 모름", "", width, "  견줄 그 전 7일이 없다")]
    elif not watch:
        lines = [_styled_head("살펴볼 것 없음", "", width)]
    else:
        lines = [_styled_head(f"살펴볼 것 {len(watch)}", "", width, "  그 전 → 최근 7일", YELLOW)]
        by_kind = {x["종류"]: x for x in r["견준 것"]}
        for i, kind in enumerate(watch):
            lines += ([""] if i else []) + _usage_watch(by_kind[kind], width)
    bars = _usage_bars(new["토큰"], old and old["토큰"], (f"{_tokens_text(new['토큰'])} 토큰",
                                                    f"{_tokens_text(old['토큰'])} 토큰" if old else ""), BLUE, width)
    if not old:
        none = _fit(f"  {_pad('그 전', 8)}{' ' * (3 if width >= _WIDE_MIN else 2)}모름 (그 기간의 기록이 없다)", width)
        bars[1] = none.replace("그 전", _sgr(DIM, "그 전"), 1)
    lines += ["", _styled_head("얼마나 썼나", clock, width)] + bars + [week]
    lines += ["", _styled_head("어디에 썼나", "", width)] + _usage_models(new, width)
    fine = _usage_fine(new, old, watch or [], width)
    lines += [""] + fine if fine else []
    files, rows = r["못 읽은 파일"], r["못 읽은 줄"]
    if files or rows:
        what = f"못 읽은 대화 기록 {files:,}개" if files else f"대화 기록에서 못 읽은 줄 {rows:,}개"
        more = f" (다른 기록에서 못 읽은 줄 {rows:,}개도)" if files and rows else ""
        lines += ["", _fit(f"{what} · 위 숫자에 빠져 있다{more}", width)]
    return lines


_USAGE_ODD = (KeyError, TypeError, ValueError, AttributeError, IndexError, ZeroDivisionError, OverflowError)


def _usage_of(model: dict) -> dict:
    u = model.get("usage")
    return u if isinstance(u, dict) else {}


def _usage_count(model: dict) -> str:
    """살펴볼 것이 있으면 「!」, 결과가 없이 실패했거나 꼴이 다르면 「?」. 실패했어도 앞 결과가 있으면 그것으로 가른다."""
    u = _usage_of(model)
    if u.get("result") is None:
        return "?" if u.get("why") else ""
    try:
        _usage_body(u["result"], "", _WIDE_MIN, "")
        return "!" if u["result"]["살펴볼 것"] else ""
    except _USAGE_ODD:
        return "?"


def _usage_clock(model: dict, now: float) -> str:
    u = _usage_of(model)
    if u.get("result") is None or not _num(u.get("at")) or _usage_count(model) == "?":
        return ""
    return _when(u["at"], now) + ("에 센 값" if u.get("why") else "에 셈")


def _draw_usage_tab(model: dict, width: int, rows: int, now: float, view: _PageView, clock: str):
    """사용량 탭."""
    u = _usage_of(model)
    why, got = u.get("why"), u.get("result")
    if got is None and why:
        lines = [_fit(f"사용량 모름 ({_plain(why)})", width)]
    elif got is None:
        p = u.get("progress")
        read = (f" (읽은 파일 {p['read']:,} / {p['total']:,})"
                if isinstance(p, dict) and _num(p.get("read")) and _num(p.get("total")) else "")
        lines = [_fit("사용량 세는 중" + read, width)]
    else:
        lines = [_squeeze("⚠ 사용량 못 셈: ", why, f" · 아래는 {_when(u.get('at'), now)}에 센 값", width)] if why else []
        try:
            lines += _usage_body(got, _week_line(model, width, now), width, clock)
        except _USAGE_ODD:  # 플러그인의 결과 꼴이 바뀌어도 칸은 돈다
            lines = [_fit("사용량 모름 (결과 꼴이 다름)", width)]
    return view.draw(lines, width, rows), []


def _away_unknown(model: dict, width: int, now: float) -> List[str]:
    """칸 없는 트랙을 다 못 읽었으면 까닭을 적은 줄. 다 읽었으면 []."""
    name, ledger = "칸 없는 트랙 ", model.get("ledger")
    if ledger is None:
        return [_fit(name + "모름 (지휘 설정 못 읽음)", width)]
    try:
        lines, state = _ledger_top(ledger, width, now, name)
        if state is None:
            return lines if ledger.get("ok") is not None else [_fit(name + "읽는 중", width)]
        _running_tracks(state)
        lost = ledger_rows(ledger, width)[1]
        return lines + ([_fit(lost, width)] if lost else [])
    except (KeyError, TypeError, ValueError, AttributeError):  # 플러그인의 결과 꼴이 바뀌어도 칸은 돈다
        return [_fit(name + "모름 (결과 꼴이 다름)", width)]


def _tracks_count(model: dict) -> str:
    """칸 없는 트랙까지 센 트랙 수. 못 읽었거나, 하나도 안 보이는데 칸 없는 트랙을 모르면 「?」."""
    if model.get("blind") or "tracks" not in model:
        return "?"
    return str(len(track_groups(model)) or ("?" if _away_unknown(model, _WIDE_MIN, 0) else 0))


def _check_heads(items: List[dict], width: int) -> List[str]:
    """체크리스트들 → 열을 맞춘 이름 줄 「  ▸ 이름  ████░  2/4」. 좁으면 막대부터 뺀다."""
    counts = [_checklist_count(i) for i in items]
    texts = [f"{done}/{total}" if total else "" for done, total in counts]
    count_w = _widest(texts)
    bar_w = 10 if width >= _WIDE_MIN else 5
    if width - 4 - 2 - bar_w - 2 - count_w < _NAME_MIN:
        bar_w = 0
    return ["  ▸ " + _columns([(_checklist_name(i), None, "<", BOLD), (_gauge(done, total, bar_w) if total else "", bar_w, "<", _gauge_color),
                               (text, count_w, "<", 0)], width, indent=4)[4:] for i, (done, total), text in zip(items, counts, texts)]


def _step_rows(steps: List[dict], width: int, now: float, count: int = 0) -> List[_Line]:
    """단계들 → 줄들. count는 단계 하나를 몇으로 셀지다(접은 단계를 건너뛰고 남은 단계만 세려고 둔다)."""
    return [_Line(text, 0 if i else count) for st in steps for i, text in enumerate(_step_lines(st, width, now))]


def _doc_rows(item: dict) -> List[_Line]:
    """승인한 설계서가 있으면 숫자 키로 여는 줄."""
    return [_Line("    설계서", indent=4, thread=item["thread"])] if item.get("doc") and isinstance(item.get("thread"), str) else []


def _steps_of(item: dict) -> List[dict]:
    return [st for st in item.get("steps") or [] if isinstance(st, dict)]


def _track_body(g: TrackGroup, checks: List[dict], folders: List[str], width: int, now: float) -> List[_Line]:
    """트랙 하나를 편 줄들: 막힌 까닭 → 하는 중인 단계 → 남은 단계 → 접은 줄 하나.
    접은 줄을 펴면 한 줄에 다 못 쓴 막힌 까닭 → 세션 → PR과 끝 글 → 설계서 → 폴더 → 끝난 단계다. 끝난 단계는 길 수 있어 맨 뒤에 둔다."""
    reasons = [f"    ⏸ {why}" for why in [*g.stuck, *_reasons(g.panes)]]
    out = [_Line(_fit(why, width - 2), pin=True) for why in reasons]
    deep = width - 4  # 접은 줄 안쪽의 폭
    whole = [_wrap(why[6:], max(2, deep - 10)) for why in reasons if display_width(why) > width - 2]
    done_rows: List[_Line] = []
    done = 0
    order = {"doing": 0, "waiting": 1}
    for item in checks:
        steps = _steps_of(item)
        left = sorted((st for st in steps if st.get("status") not in _STEP_CLOSED), key=lambda st: order.get(st.get("status"), 2))
        closed = [st for st in steps if st.get("status") in _STEP_CLOSED]
        name = f"    {_checklist_name(item)}"
        many = len(checks) > 1  # 체크리스트가 여럿이면 어느 것의 단계인지 적는다
        out += [_Line(_sgr(BOLD, _fit(name, width - 2)))] if many and left else []
        out += _step_rows(left, width - 2, now, 1)
        done_rows += [_Line(_sgr(BOLD, _fit(name, deep)))] if many and closed else []
        done_rows += _step_rows(closed, deep, now)
        done += len(closed)
    roles = "·".join(dict.fromkeys(_ROLE_LABEL.get(t.get("role"), "다른 칸") for t in g.panes))
    docs = [x for item in checks for x in _doc_rows(item)]
    said = [f"끝난 단계 {done}" if done else "", f"세션 {len(g.panes)}({roles})" if g.panes else "", "설계서" if docs else "",
            "폴더" if folders else "폴더 모름"]
    inside = [_Line("    " + (" " * 4 if i else _sgr(DIM, WORD_STUCK)) + "  " + x) for part in whole for i, x in enumerate(part)]
    inside += [_Line("    " + _sgr(DIM, "세션") + _pane_line(t, deep - 6)[2:]) for t in g.panes]
    pr = " · ".join(x for x in (g.pr, g.note) if x)
    inside += [_Line("    " + _sgr(DIM, _pad("PR", 4)) + "  " + _fit(pr.removeprefix("PR ") or "모름", max(1, deep - 10)))] + docs
    inside += [_Line("    " + (" " * 4 if i else _sgr(DIM, "폴더")) + "  " + x) for i, x in enumerate(folders or ["모름"])]
    fold = _Line("    ▸ " + _sgr(DIM, _fit(" · ".join(x for x in said if x), max(1, width - 8))), 0, ("접은 것", g.track),
                 drawn=_shift(inside + done_rows, 2, width - 2), mark=4, pin=True)
    return _shift(out + [fold], 2, width)


def _fold_line(label: str, key: str, inside: List[_Line], width: int) -> _Line:
    """맨 아래에 접어 두는 줄 하나. inside는 width - 4에 맞춘 줄들이다."""
    return _Line(_fit(f"  ▸ {label}", width), 0, ("아래", key), drawn=_shift(inside, 4, width), mark=2)


def _loose_line(model: dict, loose: List[dict], width: int, now: float) -> List[_Line]:
    """「트랙 없는 체크리스트 n」 줄. 0이고 못 읽은 것이 없으면 []."""
    cl, deep = model.get("checklists") or {}, width - 4
    stalled = cl.get("stalled") or 0
    lost = ["Inbox 없음"] if not (model.get("inbox") or {}).get("ok") else []
    lost += [f"{cl['bad']}줄 못 읽음"] if cl.get("bad") else []
    lost += [f"파일 {cl['failed']}개 못 읽음"] if cl.get("failed") else []
    n = len(loose) + stalled
    if not n and not lost:
        return []
    inside = [_Line(head, 1, ("체크리스트", i.get("thread")), drawn=_step_rows(_steps_of(i), deep, now) + _doc_rows(i), mark=2)
              for head, i in zip(_check_heads(loose, deep), loose)]
    inside += [_Line(_sgr(DIM, _fit(f"  멈춘 체크리스트 {stalled}개", deep)))] if stalled else []
    inside += [_Line(_fit(f"  {x}", deep)) for x in lost]
    return [_fold_line(" · ".join([f"트랙 없는 체크리스트 {n or '모름'}"] + lost), "체크리스트", inside, width)]


def _tracks_groups(model: dict, width: int, now: float) -> List[_Group]:
    """트랙 탭의 묶음 둘: 레포 제목과 트랙들, 맨 아래에 접어 두는 줄들(트랙 없는 체크리스트 · 빈 워크트리)."""
    parts, items = tracks_by_repo(model), _check_items(model)
    groups = [g for _, gs in parts for g in gs]
    folders, rest = _worktree_parts(model, width, now)
    names, named = _name_lines(groups, role_labels(model, groups, False), width - 2, True)
    heads = iter(names)
    lines: List[_Line] = []
    for repo, gs in parts:
        if repo is not None:
            lines.append(_Line(_sgr(DIM, _fit(f"  {repo}", width))))
        for g in gs:
            checks = [i for i in items if i.get("track") == g.track]
            lines.append(_Line("  ▸ " + next(heads)[2:], 1, ("트랙", g.track), auto=True, mark=2,
                               drawn=_track_body(g, checks, folders.get(g.track, []), width, now)))
    count = _tracks_count(model)
    tracks = {g.track for g in groups}
    tail = _loose_line(model, [i for i in items if i.get("track") not in tracks], width, now) + rest
    head = _styled_head(f"트랙 {count}", "", width)
    out = [_Group(_with_columns(head, width) if groups and named else head, lines or [_Line(_sgr(DIM, "  모름" if count == "?" else "  없음"))])]
    return out + ([_Group("", tail)] if tail else [])


def _draw_tracks_tab(model: dict, width: int, rows: int, now: float, view: _ManyView, clock: str):
    """트랙 탭: 트랙마다 단계 · 세션 · 폴더를 한 묶음으로 펴고 접는다."""
    if model.get("blind") or "tracks" not in model:
        return view.draw(["트랙 모름"], [], width, rows), []
    first = _away_unknown(model, width, now)
    lines = view.draw(first + [""] if first else [], _tracks_groups(model, width, now), width, rows)
    return lines, view.threads()


BEHIND_MANY = 10  # 기준 브랜치보다 이만큼 뒤처지면 노랗다(사용자가 정함, 2026-12-24)
FETCH_OLD_S = 24 * 3600  # 기준 브랜치를 받은 지 이보다 오래면 뒤처짐을 그대로 믿기 어렵다
WORK_EMPTY, WORK_NO_BRANCH = "비어 있음", "브랜치 없음"  # 브랜치 이름이 아닌 「하는 일」
_WT_KIND = {"role": "영역 워크트리", "temp": "임시 워크트리", "phase": "phase 워크트리"}


def _subject(name: str) -> str:
    """이름 뒤에 「이」나 「가」를 붙인다. 영어 글자와 숫자는 읽는 소리로 가른다."""
    last = name[-1:].lower()
    closed = (ord(last) - ord("가")) % 28 != 0 if "가" <= last <= "힣" else last in tuple("lmnr013678")
    return name + ("이" if closed else "가")


def _folder_cells(x: dict, files: bool) -> List[Tuple[str, int]]:
    """워크트리 하나 → [(글, 색)]. None은 못 읽은 것이라 「모름」이다. 뒤처짐과 안 올림은 0이어도 적는다. files면 환경 파일의 이름도 적는다."""
    def known(value) -> str:
        return "모름" if value is None else str(value)

    env, ports = x["env"], x["ports"]
    out = [(_plain(x["name"]), 0), (f"뒤처짐 {known(x['behind'])}", YELLOW if (x["behind"] or 0) >= BEHIND_MANY else 0),
           (f"안 올림 {known(x['ahead'])}", 0)]
    if x["dirty"] != 0:
        out.append((f"변경 {known(x['dirty'])}", 0))
    if env is None:
        out.append(("환경 파일 모름", 0))
    elif env != "-":
        off = [f"{word} {env[k]}" for k, word in (("diff", "다름"), ("missing", "없음")) if env[k]]
        names = f" ({', '.join(map(_plain, env['files']))})" if files else ""
        if off:
            out.append((f"환경 파일 {' · '.join(off)}{names}", YELLOW))
    if ports != []:
        out.append(("서버 " + ("모름" if ports is None else ", ".join(map(str, ports))), 0))
    marks = (("임시", x["kind"] == "temp"), ("phase", x["kind"] == "phase"), ("머지됨", x["merged"]))
    return out + [(word, DIM) for word, on in marks if on]


def _worktree_body(x: dict, cut: bool) -> str:
    """줄을 펴면 나오는 까닭. 환경 파일은 이름만 낸다."""
    out = [f"하는 일 {_plain(x['work'])}"] if cut else []
    env, ports = x["env"], x["ports"] or []
    if isinstance(env, dict):
        files = [_plain(f) for f in env["files"]]
        diff, missing = files[:env["diff"]], files[env["diff"]:]
        if diff:
            out.append(f"{_subject(', '.join(diff))} 원본과 다르다. 값은 안 보인다")
        if missing:
            out.append(f"{_subject(', '.join(missing))} 원본에는 있는데 여기에 없다")
    elif env is None:
        out.append("환경 파일을 원본과 견주지 못했다")
    if len(ports) > 1:
        out.append("서버 " + ", ".join(map(str, ports)))
    if (x["behind"] or 0) >= BEHIND_MANY:
        out.append(f"원격 기준 브랜치보다 {x['behind']} 커밋 뒤처졌다")
    out.append(_WT_KIND.get(x["kind"], "워크트리 종류 모름") + (" · 머지됨" if x["merged"] else ""))
    return "\n".join(out)


def _fetched_text(at, now: float) -> str:
    """기준 브랜치를 받은 때. 하루가 넘었으면 노랗고 아니면 흐리다."""
    days = _days_since(at, now)
    if days is None:
        return _sgr(DIM, "받은 때 모름")
    text = "오늘 받음" if not days else "어제 받음" if days == 1 else f"{days}일 전 받음"
    return _sgr(YELLOW if now - at > FETCH_OLD_S else DIM, text)


def _folder_lines(x: dict, width: int) -> List[str]:
    """트랙이 쓰는 워크트리 하나 → 「폴더」 뒤에 둘 줄들."""
    return _fold([_sgr(color, _fit(text, width)) if color else text for text, color in _folder_cells(x, True)], width)


def _rest_line(repo: str, x: dict, width: int) -> _Line:
    """빈 워크트리 하나 → 한 줄. 하는 일이 맨 뒤라 좁으면 먼저 잘린다. 지워도 되는 것은 줄 전체가 흐리다."""
    gone = x["removable"] is True
    cells = [c for c in _folder_cells(x, False) if not (gone and c[0] == "머지됨")]
    work = "하는 일 모름" if x["work"] is None else _plain(x["work"])
    cells.append(("머지됨, 지워도 됨", DIM) if gone else (work, DIM if work == WORK_EMPTY else 0))
    plain = "  " + " · ".join(text for text, _ in cells)
    if gone:
        line = "  " + _sgr(DIM, _fit(plain[2:], max(1, width - 2)))
    else:
        line = clip_ansi("  " + " · ".join(_sgr(color, text) if color else text for text, color in cells), width)
    cut = x["work"] is not None and (gone or display_width(plain) > width)
    return _Line(line, 1, ("폴더", repo, _plain(x["name"])), _worktree_body(x, cut), 6)


def _rest_lines(repos: List[dict], width: int, now: float) -> List[_Line]:
    """레포마다 이름과 받은 때, 그 아래 빈 워크트리. repos의 rows는 빈 것뿐이다."""
    out = []
    for r in repos:
        name = _sgr(DIM, _fit(_plain(r["name"]), max(1, width - 18)))
        old = _num(r["fetched_at"]) and now - r["fetched_at"] > FETCH_OLD_S
        if not r["ok"]:
            out.append(_Line(clip_ansi(f"  {name}  모름 ({_plain(r['why'])})", width)))
        elif r["rows"] or old:
            out.append(_Line(clip_ansi(f"  {name}  {_fetched_text(r['fetched_at'], now)}", width)))
        out += [_rest_line(r["name"], x, width) for x in sorted(r["rows"], key=lambda x: x["removable"] is True)]
    return out


def _worktree_parts(model: dict, width: int, now: float) -> Tuple[Dict[str, List[str]], List[_Line]]:
    """워크트리 값 → (트랙 이름마다 「폴더」 줄들, 맨 아래 「빈 워크트리」 줄). 못 읽었으면 폴더가 없고 줄에 까닭이 있다. 볼 것이 없으면 줄이 없다."""
    cell = model.get("worktrees") or {"ok": None}  # 옛 코드가 쓴 board.json이면 칸이 없다
    folders: Dict[str, List[str]] = {}

    def unknown(why: str) -> Tuple[dict, List[_Line]]:
        return {}, [_Line(_fit(f"  {LABEL_REST} 모름 ({why})", width))]

    try:
        if not cell["ok"]:
            return unknown("읽는 중" if cell["ok"] is None else _plain(cell.get("why")))
        for x in (x for r in cell["repos"] for x in r["rows"]):
            for track in x.get("tracks") or []:
                folders.setdefault(track, []).extend(_folder_lines(x, max(1, width - 14)))
        repos = [dict(r, rows=[x for x in r["rows"] if not x.get("tracks")]) for r in cell["repos"]]
        kinds = [x["kind"] for r in repos for x in r["rows"]]
        lost = [f"{_plain(r['name'])} 모름" for r in repos if not r["ok"]]
        if not kinds and not lost:
            return folders, []
        said = [f"{LABEL_REST} {kinds.count('role')}"]  # 위 칸처럼 영역 워크트리만 세고, 나머지는 따로 적는다
        said += [f"{word} {kinds.count(kind)}" for kind, word in (*_KIND_LABEL.items(), (None, "종류 모름")) if kinds.count(kind)]
        lines = [_Line(_sgr(DIM, _fit(f"  {_when(cell['at'], now)}에 잼", width - 4)))] + _rest_lines(repos, width - 4, now)
        if (model.get("gh") or {}).get("ok") is False:
            lines.append(_Line(_fit("  지워도 되는지 모름 (GitHub 조회 실패)", width - 4)))
        return folders, [_fold_line(" · ".join(said + lost), LABEL_REST, lines, width)]
    except (KeyError, TypeError, ValueError, AttributeError, IndexError, OverflowError):
        return unknown("결과 꼴이 다름")


MEMORY_OLD_DAYS = 60  # 이보다 오래 안 고친 노트를 노랗게 센다. 언제 마지막으로 쓰였는지는 기록이 없다
LABEL_OLD = f"{MEMORY_OLD_DAYS}일 지남"
_MEMORY_SPLIT = 50  # 칸이 이보다 넓으면 프로젝트와 노트를 나란히, 아니면 한 칸씩 본다
_MEMORY_TYPE_MIN = 40  # 칸이 이보다 좁으면 노트의 종류 열을 뺀다
_NOTE_TYPE = {"user": "나", "feedback": "지침", "project": "프로젝트", "reference": "참고", "link": "링크"}
_LINK_TEXT = "링크라 읽지 않음"
ASK_S = 5.0  # x를 누른 뒤 이만큼 y가 없으면 그만둔다


def _days_since(at, now: float) -> Optional[int]:
    """고친 날부터 지난 날수. 시각을 모르면 None."""
    return max(0, (datetime.fromtimestamp(now).date() - datetime.fromtimestamp(at).date()).days) if _num(at) else None


def _is_old(note: dict, now: float) -> bool:
    return (_days_since(note["mtime"], now) or 0) > MEMORY_OLD_DAYS


def _old_count(p: dict, now: float) -> int:
    return sum(_is_old(n, now) for n in p["notes"] or [])


def _note_name(n: dict) -> str:
    """목록과 내용 머리에 보일 이름. 옛 board.json이나 설명도 목록 줄도 없는 노트면 title이다."""
    return _plain(n.get("about")) or _plain(n["title"])


def _object_mark(word: str) -> str:
    """받침이 없는 한글로 끝나면 「를」, 아니면 「을」."""
    last = word[-1:]
    return "를" if "가" <= last <= "힣" and (ord(last) - ord("가")) % 28 == 0 else "을"


def _project_gap(p: dict) -> str:
    """노트를 보일 수 없는 프로젝트의 까닭. 보일 수 있으면 ""."""
    if p["link"]:
        return _LINK_TEXT
    return f"모름 ({_plain(p.get('why'))})" if p["notes"] is None else ""


class _MemoryView:
    """메모리 탭의 고른 자리. 줄 번호가 아니라 프로젝트 폴더 이름과 파일 이름으로 기억해, 목록이 새로 와도 같은 노트를 고른 채다."""

    def __init__(self):
        self.moves: List[str] = []  # 아직 처리하지 않은 키. 물음을 그만두게 하려고 이 탭이 안 쓰는 키도 받는다
        self.asked: Optional[dict] = None  # x를 누른 노트: project · file · mark · title · 누른 시각(at) · 물음을 그렸나(shown)
        self.said: Tuple[str, Optional[float]] = ("", None)  # 지우기의 결과 문구와 지울 시각(None이면 다음 키까지)
        self.sent = ""  # 그 문구가 휴지통으로 보낸 노트의 것이면 그 이름
        self.notice = ""  # 맨 아래 줄을 대신할 글
        self.flush = False  # 이번에 그리며 물음을 띄웠거나 지우기를 했나. 그리기 전에 쌓인 키를 버리게 한다
        self._gone: Dict[Tuple[str, str], float] = {}  # 지운 노트 → 지운 시각. 그 뒤에 훑은 결과가 올 때까지 숨긴다
        self.inside = False  # 노트 층이나 문서 층에 있나. 아니면 프로젝트 층이다
        self.reading = False  # 문서 층에 있나(inside일 때만 참이다)
        self.project: Optional[str] = None  # 고른 프로젝트의 폴더 이름
        self.file: Optional[str] = None  # 고른 노트의 파일 이름
        self.note: Optional[dict] = None  # 화면에 보이는 노트의 내용(read_note의 결과)
        self._seen_as: Optional[tuple] = None  # 그 내용을 읽은 노트와 그때의 표식
        self._at = {"projects": 0, "notes": 0}  # 고른 줄의 자리. 고른 것이 사라지면 그 자리의 것을 고른다
        self._tops = {"projects": 0, "notes": 0}  # 칸마다 첫 줄의 자리
        self._scroll = 0  # 내용을 넘긴 줄 수
        self._text: Tuple[Any, List[str]] = (None, [])  # 접은 내용

    def leave(self) -> None:
        """탭을 떠나거나 목록이 없어졌다. 물음과 남은 키를 버린다: 돌아왔을 때 뒤늦게 지워지지 않게."""
        self.moves, self.asked, self.said, self.notice = [], None, ("", None), ""

    def take(self, memory: dict, width: int, rows: int, now: float) -> List[dict]:
        """쌓인 키를 처리하고 맨 아래 줄의 글을 정한다. 돌려줌: 그릴 프로젝트들(지운 노트는 뺀 것)."""
        projects = self._left(memory)
        moves, self.moves = self.moves, []
        if self.asked:
            self.asked["shown"] = True  # 지난번에 그렸다
        if self.said[1] is not None and now >= self.said[1]:
            self.said = ("", None)
        if projects:
            self._layout(projects, rows, now)
            self._settle(projects)
        a = self.asked
        if a and (now - a["at"] >= ASK_S or (a["project"], a["file"]) != (self.project, self.file) or not projects):
            self.asked = None
        for k in moves if projects else []:
            if k == "x" and self.asked:
                continue  # 누르고 있는 것과 두 번 누른 것을 터미널은 못 가른다
            if k == "y" and not (self.asked and self.asked["shown"]):
                continue  # 물음을 보기 전에 온 y로는 지우지 않는다. 물음이 없으면 앞 문구도 안 지운다
            asked, self.asked = self.asked, None
            self.said, self.sent = ("", None), ""
            if k == "x":
                self._ask(projects, now)
            elif k == "y":
                self._trash(asked)
                projects = self._left(memory)
                if projects:
                    self._settle(projects)
                break  # 지우는 동안과 직후에 온 키는 버린다
            else:
                self._move(k, projects, width)
                self._layout(projects, rows, now)  # 문서 층을 드나들면 내용의 줄 수가 바뀐다
        self.notice = self._question(self.asked["title"], width) if self.asked else self._told(width)
        return projects

    def _left(self, memory: dict) -> List[dict]:
        at = memory.get("at") or 0
        self._gone = {x: t for x, t in self._gone.items() if t >= at}
        if not self._gone:
            return memory["projects"]
        left = [dict(p, notes=[n for n in p["notes"] if (p["dir"], n["file"]) not in self._gone]) if p["notes"] else p
                for p in memory["projects"]]
        return [p for p, was in zip(left, memory["projects"]) if p["notes"] or not was["notes"]]

    # ── 지우기 ──
    def _ask(self, projects: List[dict], now: float) -> None:
        if not self.inside:
            return
        if self._seen_as is None or self._seen_as[:2] != (self.project, self.file):
            self._load()
        mark = self.note["mark"]  # 화면에 보인 내용의 표식이다. 여기서 다시 읽지 않는다
        if mark is None:
            self.said = ("링크라 지우지 않음" if self.note["why"] == _LINK_TEXT else "못 지움 (내용을 못 읽음)", None)
            return
        n = next(x for x in self._project(projects)["notes"] if x["file"] == self.file)
        self.asked = {"project": self.project, "file": self.file, "mark": mark, "title": _note_name(n), "at": now,
                      "shown": False}
        self.flush = True

    def _trash(self, asked: dict) -> None:
        ok, text = trash_note(asked["project"], asked["file"], asked["mark"])
        self.flush = True
        if ok:
            self._gone[(asked["project"], asked["file"])] = time.time()
        self.said = (text, time.time() + VIEW_MSG_S if text == TRASHED else None)
        self.sent = asked["title"] if ok else ""

    def _told(self, width: int) -> str:
        """지우기의 결과 글. 휴지통으로 보냈으면 노트 이름을 앞에 붙인다. 좁으면 이름을 줄이고, 거의 안 남으면 이름을 뺀다."""
        text = self.said[0]
        if not text or not self.sent:
            return text
        tail = (_object_mark(self.sent) if text.startswith(TRASHED) else "") + " " + text
        room = width - display_width(tail) - 4
        return "「" + _fit(self.sent, room) + "」" + tail if room >= _FILL_MIN else text

    @staticmethod
    def _question(title: str, width: int) -> str:
        what = _object_mark(title)
        tails = (f"{what} 휴지통으로 보낸다 · y 지우기 · 다른 키는 그만둔다", f"{what} 휴지통으로 · y 지우기", " y 지우기")
        tail = next((t for t in tails if width - display_width(t) - 4 >= 12), tails[-1])
        return _sgr(YELLOW, _fit("「" + _fit(title, max(1, width - display_width(tail) - 4)) + "」" + tail, width))

    def _layout(self, projects: List[dict], rows: int, now: float) -> None:
        room = max(0, rows - 1)  # 맨 아래는 키 안내
        # 목록의 높이는 고른 프로젝트가 아니라 가장 긴 목록에 맞춘다: 프로젝트를 바꿔도 아래 내용이 오르내리지 않게
        most = max([sum(1 + bool(_old_count(p, now)) for p in projects)] + [len(p["notes"] or []) for p in projects])
        self._room, self._top = room, min(1 + most, max(4, room // 2)) if room >= 8 else room
        if room < 8 and self.inside and self.reading:
            self._top = 0  # 목록과 같이 두면 내용이 안 들어간다
        left = room - self._top - (1 if self._top else 0)  # 내용의 자리(목록 아래의 가로줄은 뺀다)
        self._head = 0 if left < 2 else 1 if left == 2 else 2 if left < 5 else 3  # 설명 → 종류 줄 → 빈 줄
        self._page = max(1, left - self._head)

    def draw(self, projects: List[dict], width: int, rows: int, now: float) -> List[str]:
        self._layout(projects, rows, now)
        room, top, split = self._room, self._top, width > _MEMORY_SPLIT
        self._typed = width >= _MEMORY_TYPE_MIN
        p = self._project(projects)
        left_w = max(18, min(26, width // 3)) if split else width
        lines: List[str] = []
        if split:
            left = self._projects(projects, left_w, top, now)
            right = self._notes(p, width - left_w - 2, top, now)
            lines = [l + _sgr(DIM, "│") + " " + r for l, r in zip(left, right)]
        else:
            lines = self._notes(p, width, top, now) if self.inside else self._projects(projects, width, top, now)
        if room > top > 0:
            lines.append(_sgr(DIM, "─" * left_w + ("┴" + "─" * (width - left_w - 1) if split else "")))
        lines, where = lines + self._detail(p, width, room - top - (1 if top else 0), now), self._where
        lines = (lines + [""] * room)[:room]
        return (lines + [self._bottom(where, width)])[:max(0, rows)]

    # ── 고르기 ──
    def _project(self, projects: List[dict]) -> dict:
        return next(p for p in projects if p["dir"] == self.project)

    def _settle(self, projects: List[dict]) -> None:
        """고른 프로젝트와 노트를 지금 목록에 맞춘다. 사라졌으면 그 자리의 것, 끝이었으면 앞의 것을 고른다."""
        dirs = [p["dir"] for p in projects]
        if self.project not in dirs:
            self.project = dirs[min(self._at["projects"], len(dirs) - 1)]
            self.inside = False
        self._at["projects"] = dirs.index(self.project)
        files = [n["file"] for n in self._project(projects)["notes"] or []]
        if not files:
            self.inside = False
        if not self.inside:
            self.file, self.reading = None, False
            return
        if self.file not in files:  # 보던 노트가 사라졌으면 문서 층에서 나온다
            self.file, self._scroll, self.reading = files[min(self._at["notes"], len(files) - 1)], 0, False
        self._at["notes"] = files.index(self.file)

    def _move(self, k: str, projects: List[dict], width: int) -> None:
        if k in ("pgup", "pgdn") or (self.reading and k in ("up", "down")):
            if self.inside:
                step = self._page if k in ("pgup", "pgdn") else 1
                last = max(0, len(self._body(width)) - self._page)
                self._scroll = min(max(0, self._scroll + (step if k in ("pgdn", "down") else -step)), last)
            return
        if k in ("enter", "right"):
            if self.inside:
                self.reading = True
            else:
                self.inside, self._at["notes"], self._tops["notes"], self._scroll = True, 0, 0, 0
        elif k in ("esc", "left"):
            self.inside, self.reading = self.reading, False  # 문서 → 노트 → 프로젝트
        elif k in ("up", "down"):
            names = [n["file"] for n in self._project(projects)["notes"] or []] if self.inside else [p["dir"] for p in projects]
            here = names.index(self.file if self.inside else self.project)
            there = min(max(0, here + (1 if k == "down" else -1)), len(names) - 1)
            if there != here and self.inside:
                self.file, self._scroll = names[there], 0
            elif there != here:
                self.project, self._tops["notes"] = names[there], 0
        self._settle(projects)

    # ── 그리기 ──
    def _window(self, part: str, lines: List[str], room: int, picked: bool, at: int) -> List[str]:
        """고른 줄(at)이 보이게 room줄을 고른다."""
        top = min(max(self._tops[part], at - room + 1), at) if picked else self._tops[part]
        self._tops[part] = top = max(0, min(top, len(lines) - room))
        return lines[top:top + room]

    def _projects(self, projects: List[dict], width: int, rows: int, now: float) -> List[str]:
        """프로젝트 칸. 줄마다 폭이 정확히 width다. 오래된 노트가 있으면 이름 밑에 그 수를 한 줄로 쓴다(고를 수 없다)."""
        count_w = max(display_width(str(len(p["notes"] or []))) for p in projects)
        lines, at = [], 0
        for p in projects:
            picked = p["dir"] == self.project
            at = len(lines) if picked else at
            mark = "  " if not picked else _sgr(BOLD, "›") + " " if self.inside else _sgr(BLUE, "▶") + " "
            gap = _project_gap(p)
            if gap and width - display_width(gap) - 4 < _FILL_MIN:
                gap = "링크" if p["link"] else "모름"  # 까닭은 노트 칸에 보인다
            tail = gap or _rpad(str(len(p["notes"])), count_w)
            name = _pad(_plain(p["label"]), max(1, width - 2 - 1 - display_width(tail) - 1))
            lines.append(mark + (_sgr(BOLD, name) if picked else name) + " " + tail + " ")
            old = _old_count(p, now)
            if old:
                lines.append(_sgr(YELLOW, _pad(f"    {LABEL_OLD} {old}", width)))
        head = _pad(f"프로젝트 {len(projects)}", width)
        return ([_sgr(BOLD, head)] + self._window("projects", lines, rows - 1, True, at) + [" " * width] * rows)[:rows]

    def _notes(self, p: dict, width: int, rows: int, now: float) -> List[str]:
        """고른 프로젝트의 노트 칸."""
        notes, gap = p["notes"] or [], _project_gap(p)
        label = _plain(p["label"])
        if gap:
            return ([_sgr(BOLD, _fit(label, width)), _fit("  " + gap, width)] + [""] * rows)[:rows]
        old = _old_count(p, now)
        extra = f"  {LABEL_OLD} {old}" if old else ""
        count = f" {len(notes)}"
        name = _fit(label, max(1, width - display_width(count + extra)))
        head = _sgr(BOLD, name + count) + _sgr(YELLOW, extra)
        lines = []
        for n in notes:
            picked = self.inside and n["file"] == self.file
            day = datetime.fromtimestamp(n["mtime"]).strftime("%m-%d") if _num(n["mtime"]) else "모름"
            cells = [(_note_name(n), None, "<", BOLD if picked else 0)]
            if self._typed:
                cells.append((_NOTE_TYPE.get(n["type"], "모름"), 8, "<", DIM))
            line = _columns(cells + [(day, 5, "<", YELLOW if _is_old(n, now) else DIM)], width)
            mark = _sgr(BOLD, "›") if self.reading else _sgr(BLUE, "▶")
            lines.append(mark + line[1:] if picked else line)
        return ([head] + self._window("notes", lines, rows - 1, self.inside, self._at["notes"]) + [""] * rows)[:rows]

    def _load(self) -> dict:
        """고른 노트의 내용. 노트나 목록 파일이 바뀌었을 때만 다시 읽는다."""
        seen = (self.project, self.file, note_marks(self.project, self.file))
        if self.note is None or seen != self._seen_as:
            self.note, self._seen_as = read_note(self.project, self.file), seen
        return self.note

    def _body(self, width: int) -> List[str]:
        note = self._load()
        key = (self._seen_as, width)
        if self._text[0] != key:
            if note["why"]:
                lines = [_fit("  " + _plain(note["why"]), width)]
            else:
                lines = ["  " + l for part in note["text"].strip("\r\n").split("\n") for l in _wrap(_plain(part), max(2, width - 2))]
                lines += [_sgr(DIM, _fit("  뒤는 잘림", width))] if note["cut"] else []
            self._text = (key, lines)
        return self._text[1]

    def _detail(self, p: dict, width: int, room: int, now: float) -> List[str]:
        """고른 노트의 이름 줄 · 종류 줄 · 빈 줄과 내용. 자리가 모자라면 빈 줄부터 빼고 내용을 남긴다."""
        self._where = ""
        if room <= 0:
            return []
        if not self.inside:
            return [_sgr(DIM, _fit("Enter로 노트를 고르면 내용이 보인다", width))] if p["notes"] else []
        n = next(x for x in p["notes"] if x["file"] == self.file)
        body = self._body(width)
        days = _days_since(n["mtime"], now)
        when = "고친 때 모름" if days is None else "오늘 고침" if not days else f"{days}일 전" + ("에 고침" if width >= _MEMORY_TYPE_MIN else "")
        facts = [_NOTE_TYPE.get(n["type"], "모름"), when] + (["목록에 줄 없음"] if self.note["listed"] is False else []) + [_plain(n["file"])]
        mark, pad = (_sgr(BLUE, "▶") + " ", "  ") if self.reading else ("", "")
        left = width - len(pad)
        head = [mark + _sgr(BOLD, _fit(_note_name(n), left)), pad + _sgr(DIM, _fit(" · ".join(facts), left)), ""][:self._head]
        size = max(1, room - len(head))
        self._scroll = min(self._scroll, max(0, len(body) - size))
        shown = body[self._scroll:self._scroll + size]
        if len(body) > size:
            self._where = f"{self._scroll + 1}–{self._scroll + len(shown)} / {len(body)}"
        return head + shown

    def _bottom(self, where: str, width: int) -> str:
        if width >= _WIDE_MIN and not self.inside:
            return _bottom_line("↑ ↓ 고르기 · → 노트", where, width)
        move = "↑ ↓ 넘기기" if self.reading else "↑ ↓ 고르기"
        turn = "← 노트" if self.reading else "→ 내용 · ← 프로젝트" if self.inside else "→ 노트"
        if width < _MEMORY_TYPE_MIN:
            move, turn = "↑ ↓", "→ ←" if self.inside and not self.reading else turn
        hint = _short_keys(("Tab 다음 탭 · " if width >= _WIDE_MIN + 5 else "") + move + " · " + turn
                           + (" · x y 지우기" if self.inside else ""), width)
        gap = width - display_width(hint) - display_width(where)
        return _sgr(DIM, hint + (" " * gap + where if where and gap >= 2 else ""))


def _draw_memory_tab(model: dict, width: int, rows: int, now: float, view: _MemoryView, clock: str):
    """메모리 탭."""
    memory = model.get("memory") or {"ok": None}  # 옛 코드가 쓴 board.json이면 칸이 없다
    try:
        if not memory["ok"]:
            view.leave()
        projects = view.take(memory, width, rows, now) if memory["ok"] else []
        if projects:
            return view.draw(projects, width, rows, now), []
        text = ("읽는 중" if memory["ok"] is None else "메모리 노트 없음" if memory["ok"]
                else f"메모리 모름 ({_plain(memory.get('why'))})")
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        text = "메모리 모름 (결과 꼴이 다름)"
        view.leave()
    return ([_fit(text, width)] + [""] * rows)[:max(0, rows - 1)] + [_keys_hint("", "", width)][:rows], []


@dataclass
class Tab:
    """아래 칸의 탭 하나. 탭을 더하려면 TABS에 한 줄을 더한다."""

    name: str
    count: Any  # (모형) → 이름 뒤에 붙일 글. 못 읽었으면 「?」
    draw: Any  # (모형, 폭, 줄 수, now, 그 탭의 view, 시각 글) → (줄들, 숫자 키마다 스레드 id)
    view: Any = _ListView  # 넘긴 자리를 기억하는 것
    clock: Any = panel_clock  # (모형, now) → 탭 줄 오른쪽 글


def _no_count(model: dict) -> str:
    return ""


TABS = (Tab("할 일", _turn_count, _draw_todo_tab), Tab("트랙", _tracks_count, _draw_tracks_tab, _ManyView),
        Tab("지휘 대기", _waiting_count, _draw_waiting_tab, _PairView), Tab("실수노트", _misses_count, _draw_misses_tab, _PairView),
        Tab("메모리", _no_count, _draw_memory_tab, _MemoryView),
        Tab("사용량", _usage_count, _draw_usage_tab, _PageView, _usage_clock))


_TAB_SHORT = {"실수노트": "실수"}  # 한 글자씩 줄이면 뜻이 깨지는 이름


def _narrow_tabs(names: List[str], counts: List[str], chosen: int, width: int) -> List[str]:
    """한 칸씩 띄워도 폭을 넘는 탭 이름들을 줄인다. 고른 탭은 그대로 두고, 다른 탭은 긴 이름부터 한 글자까지 줄인 뒤 수, 이름, 「!」 차례로 뺀다."""
    names, counts = list(names), list(counts)
    others = [i for i in range(len(names)) if i != chosen]

    def labels() -> List[str]:
        return [x for x in (f"{n} {c}".strip() for n, c in zip(names, counts)) if x]

    def over() -> bool:
        return sum(map(display_width, labels())) + len(labels()) - 1 > width

    while over() and any(len(names[i]) > 1 for i in others):
        i = max(others, key=lambda i: display_width(names[i]))
        names[i] = _TAB_SHORT.get(names[i], names[i][:-1].rstrip())
    for cells, late in ((counts, False), (names, False), (counts, True)):
        for i in reversed(others):
            if over() and (late or cells[i] != "!"):
                cells[i] = ""
    return [f"{n} {c}".strip() for n, c in zip(names, counts)]


def tab_line(model: dict, chosen: int, width: int, clock: str) -> Tuple[str, bool]:
    """(탭 줄, 오른쪽 끝에 clock이 들어갔나). 고른 탭은 바탕을 뒤집고 굵게 그린다. 좁으면 이름 사이 빈칸을 줄이고, 그래도 넘으면 다른 탭의 이름을 줄인다."""
    counts = [t.count(model) for t in TABS]
    names = [f"{t.name} {c}".rstrip() for t, c in zip(TABS, counts)]
    roomy = sum(display_width(n) + 2 for n in names) <= width
    if roomy:
        names = [f" {n} " for n in names]
    else:
        names = _narrow_tabs([t.name for t in TABS], counts, chosen, width)
    names = [n.replace("!", f"\x1b[{YELLOW}m!\x1b[39m") for n in names]
    line = ("" if roomy else " ").join(f"\x1b[1;7m{n}\x1b[0m" if i == chosen else n for i, n in enumerate(names) if n)
    gap = width - display_width(_plain(line)) - display_width(clock)
    if clock and roomy and gap >= 2:
        return line + " " * gap + _sgr(2, clock), True
    return line, False


# ---- 상태판 판정 규칙 (입출력 없음) ----

_WORK_RES = (re.compile(r"\bseat\.py\s+track\b"), re.compile(r"\bherdr\s+pane\s+close\b"))


def transcript_events(line: str) -> list:
    """대화 기록 한 줄 → 도구 부름(tool) · 응답 끝(end) 목록. 곁가지 · assistant 밖 줄은 빈 목록."""
    try:
        obj = json.loads(line)
    except (ValueError, TypeError):
        return []
    if not isinstance(obj, dict) or obj.get("type") != "assistant" or obj.get("isSidechain"):
        return []
    at = _utc_epoch(obj.get("timestamp"))
    msg = obj.get("message")
    if at is None or not isinstance(msg, dict):
        return []
    out = []
    content = msg.get("content")
    for block in content if isinstance(content, list) else []:
        if isinstance(block, dict) and block.get("type") == "tool_use":
            inp = block.get("input") if isinstance(block.get("input"), dict) else {}
            cmd = inp.get("command")
            out.append({"at": at, "kind": "tool", "name": str(block.get("name") or ""),
                        "command": cmd if isinstance(cmd, str) else ""})
    if msg.get("stop_reason") == "end_turn":
        out.append({"at": at, "kind": "end", "name": "", "command": ""})
    return out


def _work_tool(ev: dict) -> bool:
    if ev.get("name") == "SendMessage":
        return True
    return ev.get("name") == "Bash" and any(r.search(ev.get("command") or "") for r in _WORK_RES)


def wake_verdicts(wakes: list, events: list, readable: bool) -> dict:
    """깨움마다 그 뒤 첫 응답 끝까지의 도구로 할 일 있음 · 헛깨움 · 판정 못 함을 센다."""
    idle = unknown = 0
    evs = sorted(events, key=lambda e: e["at"])
    for w in wakes:
        if not readable:
            unknown += 1
            continue
        worked, ended = False, False
        for ev in evs:
            if ev["at"] < w:
                continue
            if ev["kind"] == "end":
                ended = True
                break
            worked = worked or _work_tool(ev)
        if worked:
            continue
        if ended:
            idle += 1
        else:
            unknown += 1
    return {"today": len(wakes), "idle": idle, "unknown": unknown}


def parse_worktrees(porcelain: str) -> list:
    """`git worktree list --porcelain` 글 → path · head · branch · locked · main 목록."""
    out: List[dict] = []
    cur: Optional[dict] = None
    for line in porcelain.splitlines():
        if not line.strip():
            cur = None
            continue
        key, _, val = line.partition(" ")
        if key == "worktree":
            cur = {"path": val, "head": None, "branch": None, "locked": False, "main": not out}
            out.append(cur)
        elif cur is None:
            continue
        elif key == "HEAD":
            cur["head"] = val
        elif key == "branch":
            cur["branch"] = val[len("refs/heads/"):] if val.startswith("refs/heads/") else val
        elif key == "locked":
            cur["locked"] = True
    return out


def head_branch(local: str, upstream_ref: Optional[str]) -> str:
    """머지된 PR을 찾을 브랜치 이름. upstream이 refs/remotes/<원격>/<이름>이면 <이름>, 아니면 로컬 이름."""
    parts = (upstream_ref or "").split("/", 3)
    if len(parts) == 4 and parts[0] == "refs" and parts[1] == "remotes" and parts[3]:
        return parts[3]
    return local


def cleanup_candidates(worktrees: list, merged: dict, dirty: set, seat_dir: str,
                       unfinished: frozenset = frozenset()) -> list:
    """주 worktree 아님 · 지휘 자리 아님 · 잠기지 않음 · 바뀐 파일 없음 · 머지된 PR 머리와 HEAD가 같음 ·
    끝나지 않은(또는 못 읽은) phase가 없음. phase 하나를 PR 둘로 내면 앞 PR 머지 뒤에도 아직 일하는 worktree다.
    임시(폴더 이름에 -tmp-)나 phase(브랜치에 --) 워크트리만 본다. 영역 워크트리는 머지돼도 다음 일에 다시 쓴다."""
    return [w for w in worktrees
            if not w.get("main") and w.get("path") != seat_dir and not w.get("locked")
            and w.get("path") not in dirty and w.get("path") not in unfinished and w.get("branch") in merged
            and merged[w["branch"]] == w.get("head")
            and ("-tmp-" in os.path.basename(w["path"]) or "--" in w["branch"])]


# 검사 수 — 하네스 hooks/lib/verify_busy.py와 같은 규칙(그 파일을 부르지 않고 규칙만 옮긴다)
_VERIFY_ALWAYS = ["pnpm verify", "pnpm run verify", "npm run verify"]
_VERIFY_TRIVIAL = {"true", "false", ":", "exit", "echo", "test", "["}
_VERIFY_HEAD = r"(?:^|[;&|(]\s*|\s-c\s+['\"]?|/|\bnode\s+)"
_VERIFY_HEAD_PATH = r"(?:^|[\s;&|(]|\s-c\s+['\"]?)"


def verify_cmds_of(harness_json_text: Optional[str]) -> List[str]:
    cmds = list(_VERIFY_ALWAYS)
    if harness_json_text is None:
        return cmds
    try:
        v = json.loads(harness_json_text).get("verify") or {}
        groups = [m for k, m in v.items() if not k.startswith("$") and isinstance(m, dict)] or [v]
    except (ValueError, AttributeError):
        return cmds
    for g in groups:
        for k, c in g.items():
            if not k.startswith("$") and isinstance(c, str) and c.strip() and c.strip() not in cmds:
                cmds.append(c.strip())
    return cmds


def _verify_hit(text: str, cmds) -> bool:
    return any(re.search((_VERIFY_HEAD_PATH if c.startswith("./") else _VERIFY_HEAD) + re.escape(c)
                         + r"(?=$|[\s;&|)'\"])", text) for c in cmds)


def verify_running(ps_rows: list, cmds: list) -> int:
    """(pid, ppid, command) 목록에서 검사 실행 수. 조상 중 검사가 있는 줄은 세지 않는다."""
    cmds = [c for c in cmds if c.split() and c.split()[0] not in _VERIFY_TRIVIAL]
    parent = {pid: ppid for pid, ppid, _ in ps_rows}
    hits = {pid for pid, _, c in ps_rows if "verify_busy.py" not in c and _verify_hit(c, cmds)}

    def under_hit(pid):
        seen, p = set(), parent.get(pid)
        while p is not None and p not in seen:
            if p in hits:
                return True
            seen.add(p)
            p = parent.get(p)
        return False

    return sum(1 for pid in hits if not under_hit(pid))


# ---- Inbox 자료 고르기 (입출력 없음). 파일 읽기는 하네스 플러그인의 inbox_read.py가 한다 ----

CHECK_STALL_S = 24 * 3600  # 트랙 없는 체크리스트가 이보다 오래 안 바뀌면 「멈춘 체크리스트」로 센다


def _steps_done(got: Optional[dict]) -> bool:
    """체크리스트에 단계가 하나 이상 있고 모두 닫혔나. 체크리스트가 없거나 못 읽었으면 끝난 것이 아니다."""
    steps = (got or {}).get("steps")
    return bool(steps) and all(x["status"] in _STEP_CLOSED for x in steps)


def thread_done(project: dict, th: dict) -> bool:
    """끝난 스레드인가: 단계가 모두 닫혔고, 열린 질문도 설계서의 열린 코멘트도 없다."""
    return (_steps_done((project.get("steps") or {}).get(str(th.get("id"))))
            and not th.get("open") and not (th.get("doc") or {}).get("open"))


def pick_checklists(projects: List[dict], links: Dict[str, str], by_folder: set, now: float) -> dict:
    """보이는 프로젝트 → {items, stalled, bad, failed}. 보관된 스레드는 뺀다.
    도는 트랙에 이어진 것은 모두, 트랙을 못 찾은 것은 안 끝난 줄이 있을 때만 보인다.
    폴더로만 이어진 스레드(by_folder)의 끝난 체크리스트는 같은 워크트리를 쓴 앞 작업의 것이라 뺀다.
    안 끝난 줄이 있으면 승인한 설계서를 doc에 싣는다. 체크리스트가 없어도 도는 트랙에 이어지고 승인한 설계서가 있으면 steps가 빈 항목이다."""
    out: dict = {"items": [], "stalled": 0, "bad": 0, "failed": 0}
    for pname, p in projects:
        out["bad"] += p.get("steps_bad") or 0
        out["failed"] += 1 if p.get("steps_failed") else 0
        for th in p.get("threads") or []:
            got = (p.get("steps") or {}).get(str(th.get("id")))
            track = links.get(str(th.get("id")))
            doc = th.get("approved_doc")  # 옛 플러그인의 결과에는 이 칸이 없다
            if got is None and doc and track is not None:
                got = {"updated_at": None, "steps": []}
            elif got is not None and all(x["status"] in _STEP_CLOSED for x in got["steps"]):
                doc = None
            if got is None or th.get("archived"):
                continue
            if str(th.get("id")) in by_folder and _steps_done(got):
                continue
            if track is None:
                if all(x["status"] in _STEP_CLOSED for x in got["steps"]):
                    continue
                if got["updated_at"] is not None and now - got["updated_at"] > CHECK_STALL_S:
                    out["stalled"] += 1
                    continue
            out["items"].append(dict(got, thread=str(th.get("id")), name=th.get("name"), track=track, project=pname,
                                     doc=doc))
    return out


track_short = _short_track  # 트랙 이름 → 짧은 이름(레포 이름 앞머리를 뗀 것). 스레드 잇기 · 칸 그리기가 같이 쓴다


def _bare(p) -> str:
    return str(p).rstrip("/") if isinstance(p, str) else ""


_LINK_RULES = (  # 스레드와 트랙을 잇는 규칙. 앞의 것이 먼저다
    lambda th, t: str(th.get("name") or "").startswith(f"{t.get('short')} · "),
    lambda th, t: t.get("branch") is not None
    and any(isinstance(p, dict) and p.get("head") == t.get("branch") for p in th.get("pulls") or []),
    lambda th, t: bool(_bare(t.get("worktree")))
    and any(isinstance(x, str) and (x == _bare(t.get("worktree")) or x.startswith(_bare(t.get("worktree")) + "/"))
            for x in th.get("paths") or []),
)
_LINK_FOLDER = _LINK_RULES[2]


def _thread_links(projects: List[dict], tracks: List[dict]) -> Dict[str, Tuple[str, Any]]:
    """Inbox 스레드 id → (트랙 이름, 이어 준 규칙)."""
    out: Dict[str, Tuple[str, Any]] = {}
    for proj in projects or []:
        info = proj.get("project") if isinstance(proj, dict) else None
        if not isinstance(info, dict) or not _bare(info.get("root")):
            continue
        cands = [t for t in tracks or [] if isinstance(t, dict) and _bare(t.get("repo")) == _bare(info.get("root"))]
        for th in proj.get("threads") or []:
            if not isinstance(th, dict):
                continue
            hit = next(((t, rule) for rule in _LINK_RULES for t in cands if rule(th, t)), None)
            if hit is not None:
                out[str(th.get("id"))] = (str(hit[0].get("track")), hit[1])
    return out


def link_threads(projects: List[dict], tracks: List[dict]) -> Dict[str, str]:
    """Inbox 스레드 id → 트랙 이름. ③으로만 이어진 것(folder_threads)은 앞 작업의 것일 수 있다.
    같은 레포 프로젝트(root == 트랙 repo, 끝 / 뗌)의 트랙만 후보로, 스레드마다 ① 이름 앞머리 「<짧은 이름> · 」
    ② PR 머리 브랜치 == 트랙 브랜치 ③ 첨부 경로가 트랙 worktree 안 순으로 보고, 단계마다 tracks 순서의 첫 트랙."""
    return {th: track for th, (track, _) in _thread_links(projects, tracks).items()}


def folder_threads(projects: List[dict], tracks: List[dict]) -> set:
    """이름이나 브랜치로는 안 이어지고 폴더로만 이어진 스레드의 id들."""
    return {th for th, (_, rule) in _thread_links(projects, tracks).items() if rule is _LINK_FOLDER}


# ---- 최근 일 · 릴리스 재료 (입출력 없음) ----

COMPACT_WAKE_EVERY = 10  # 트랙 세션의 압축이 이만큼 늘 때마다 지휘를 한 번 깨운다(사용자 결정 2026-12-31)
SYNC_WAKE_READS = 4  # 커밋 조회를 이만큼 이어 멈춤으로 보면 지휘를 깨운다
SYNC_STALL_S = 3600  # 새 커밋을 이만큼 못 받으면 보인다. 자동 받기는 15분마다라 네 번 이어 못 받은 것이다

def count_first_parent(commits, sha: Optional[str]) -> Optional[int]:
    """gh api 커밋 목록(최신부터, 항목마다 sha · parents)에서 첫 항목부터 첫 부모를 따라 sha까지 걸음 수.
    머지 커밋 하나가 데려온 브랜치 커밋은 세지 않는다. sha가 None · 빈 목록 · 목록 밖 · 꼴이 틀림 · 고리면 None."""
    if sha is None or not isinstance(commits, list) or not commits:
        return None
    by_sha = {c.get("sha"): c for c in commits if isinstance(c, dict) and c.get("sha")}
    cur = commits[0]
    for steps in range(len(commits)):  # 걸음 수를 목록 길이로 막는다(고리에서 끝없이 돌지 않게)
        if not isinstance(cur, dict):
            return None
        if cur.get("sha") == sha:
            return steps
        parents = cur.get("parents")
        first = parents[0] if isinstance(parents, list) and parents else None
        nxt = first.get("sha") if isinstance(first, dict) else None
        if not nxt or nxt not in by_sha:
            return None
        cur = by_sha[nxt]
    return None


def sync_gap(commits, head: str) -> dict:
    """gh api 커밋 목록(최신부터)과 받는 폴더의 HEAD → {behind, since, lost}.
    behind는 첫 부모로 센 새 커밋 수, since는 그중 가장 오래된 것(HEAD 바로 다음)의 커밋 시각(초).
    lost는 목록에서 HEAD까지 첫 부모로 닿지 못했다는 뜻이다. 머지 커밋이 데려온 옛 커밋의 날짜는 쓰지 않는다."""
    behind = count_first_parent(commits, head)
    if behind is None:
        return {"behind": None, "since": None, "lost": True}
    since = None
    if behind:
        by_sha = {c.get("sha"): c for c in commits if isinstance(c, dict) and c.get("sha")}
        cur = commits[0]
        for _ in range(behind - 1):
            cur = by_sha[cur["parents"][0]["sha"]]  # count_first_parent가 이미 지나간 길이다
        commit = cur.get("commit")
        committer = commit.get("committer") if isinstance(commit, dict) else None
        since = _utc_epoch(committer.get("date")) if isinstance(committer, dict) else None
    return {"behind": behind, "since": since, "lost": False}


def sync_line(dotfiles, now: float) -> Optional[str]:
    """설정 자동 받기 줄. 멈춘 지 SYNC_STALL_S가 안 됐거나 모르면 None. 옛 꼴({behind}뿐)이 와도 죽지 않는다."""
    d = dotfiles if isinstance(dotfiles, dict) else {}
    if d.get("lost") is True:
        return "설정 자동 받기 모름 · 받는 폴더의 커밋이 최근 100개에 없음"
    behind, since = d.get("behind"), d.get("since")
    if not _num(behind) or behind < 1 or not _num(since) or now - since < SYNC_STALL_S:
        return None
    return f"설정 자동 받기 멈춤 · {int((now - since) // 3600)}시간째 · 새 커밋 {behind}"


def _name_role(name: str) -> Tuple[str, Optional[str]]:
    """칸 이름 <트랙>-verify|solo|impl|impl<숫자> → (트랙, 역할 글). 역할이 없으면 (이름, None).
    NAME_MAX자인 이름은 줄인 것일 수 있어(pane_name) 짐작하지 않고 그대로 낸다."""
    if len(name) >= NAME_MAX:
        return name, None
    m = re.search(r"-(verify|impl|solo)\d*$", name)
    if m and (m.group(1) == "impl" or m.end(1) == len(name)):  # 숫자 꼬리는 구현만(둘째 구현 세션 -impl2)
        return name[:m.start()], _ROLE_LABEL[m.group(1)]
    return name, None


def recent_lines(ledger, merged, prefixes, n: int = 40, title_of=None, topic_of=None) -> List[dict]:
    """title_of(트랙) · topic_of(트랙, 시각)은 줄 끝에 붙일 무슨 일을 이 차례로 찾는다.
    장부의 닫힘 · 머지 목록 → {at, text} 시각 순(같은 시각은 들어온 순) 마지막 n개. 시각을 못 읽는 줄은 건너뛴다."""
    rows: List[Tuple[float, str]] = []
    ledger = [r for r in ledger or [] if isinstance(r, dict)]  # 부르는 쪽은 한 번만 돌 수 있는 생성기를 넘긴다. 아래에서 두 번 돈다
    by_session: Dict[str, dict] = {}
    by_name: Dict[str, List[Tuple[float, dict]]] = {}
    for r in ledger:
        if r.get("kind") == "start":
            if r.get("session_id"):
                by_session[r["session_id"]] = r
            began = _epoch_of(r.get("started_at"))
            if began is not None:
                by_name.setdefault(str(r.get("name") or ""), []).append((began, r))

    def pane_of(name, at: float, session_id=None) -> Tuple[str, Optional[str]]:
        """그 시각의 칸 이름 → (트랙, 역할 글). 시작 기록에서 찾고, 없으면 이름에서 읽는다.
        이름은 다시 쓰이므로 at보다 늦지 않은 시작 기록 가운데 가장 늦은 것을 쓴다."""
        name = str(name or "")
        start = by_session.get(session_id) if session_id else None
        if start is None:
            before = [x for x in by_name.get(name, []) if x[0] <= at]
            start = max(before, key=lambda x: x[0])[1] if before else None
        if start is None or not start.get("track"):
            return _name_role(name)
        return str(start["track"]), _ROLE_LABEL.get(start.get("role"))

    def who(track: str, role) -> str:
        return " ".join(x for x in (_short_track(track, prefixes), role) if x)

    def named(track, at: float) -> str:
        """줄 끝에 붙일 트랙 이름. 모르면 빈 글."""
        track = str(track or "")
        title = (title_of(track) if title_of else None) or (topic_of(track, at) if topic_of else None)
        return f" · {title}" if title else ""

    for r in ledger:
        if r.get("kind") == "close":
            at = _epoch_of(r.get("closed_at"))
            if at is not None:
                track, role = pane_of(r.get("name"), at, r.get("session_id"))
                rows.append((at, f"닫힘 {who(track, role)} {fmt_elapsed(r.get('elapsed_s'))}{named(track, at)}"))
    for m in merged or []:
        at = m.get("merged_at") if isinstance(m, dict) else None
        if isinstance(at, (int, float)) and not isinstance(at, bool):
            rows.append((float(at), f"머지 {m.get('repo')}#{m.get('number')} {m.get('title')}"))
    rows.sort(key=lambda x: x[0])  # 안정 정렬: 같은 시각은 들어온 순
    return [{"at": at, "text": text} for at, text in (rows[-n:] if n > 0 else [])]


# ---- 지휘 입력 줄 판정 (입출력 없음) ----

_ESC_RE = re.compile(r"\x1b(?:\[([0-9;:?]*)([@-~])|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-Z\\-_])")
_RULE_RE = re.compile(r"─{3,}")


def _sgr_dim(params: str, dim: bool) -> bool:
    """SGR 파라미터를 읽어 흐림 여부를 돌려준다. 색 지정(38 · 48 · 58) 안의 숫자는 흐림 판정에 쓰지 않는다."""
    parts = params.split(";")  # : 가 든 파라미터(콜론 묶음)는 통째로 하나 — 흐림도 끔도 아니고 뒤를 건너뛰지도 않는다
    i = 0
    while i < len(parts):
        p = parts[i]
        if p in ("38", "48", "58") and i + 1 < len(parts):
            i += {"5": 3, "2": 5}.get(parts[i + 1], 1)  # 5;n · 2;r;g;b 를 건너뛴다
            continue
        if p in ("", "0", "22"):
            dim = False
        elif p == "2":
            dim = True
        i += 1
    return dim


def _cells(raw: str, dim: bool) -> Tuple[List[Tuple[str, bool]], bool]:
    """한 줄의 보이는 글자와 흐림 여부. SGR 2로 흐림을 켜고 0 · 22(또는 빈 SGR)로 끈다."""
    out: List[Tuple[str, bool]] = []
    pos = 0
    for m in _ESC_RE.finditer(raw):
        out += [(c, dim) for c in raw[pos:m.start()] if c != "\r"]
        pos = m.end()
        if m.group(2) == "m":
            dim = _sgr_dim(m.group(1) or "", dim)
    out += [(c, dim) for c in raw[pos:] if c != "\r"]
    return out, dim


def _rule_ends_at(line: str, width: int) -> bool:
    """줄의 width번째 칸이 `─`이고 그다음 칸이 비었나(창 윗줄의 오른쪽 끝이 width인가)."""
    col, last = 0, ""
    for c in line:
        if col >= width:
            return col == width and last == "─" and c.isspace()
        col += display_width(c)
        last = c
    return col == width and last == "─"


def input_state(screen: str) -> str:
    """Claude 화면 글(ANSI)에서 입력창 상태: "empty" · "draft" · "unknown".
    창은 줄 맨 앞에서 시작하는 `─` 줄 둘 사이다. 윗줄에는 세션 이름이 섞일 수 있고, 창 오른쪽에는 그림이 있을 수 있다.
    폭은 아랫줄의 이어진 `─` 길이고, 윗줄이 같은 칸에서 끝날 때만 믿는다. 애매하면 unknown이다(깨우지 않는다)."""
    raws = screen.split("\n")
    plains = [_ESC_RE.sub("", r).replace("\r", "") for r in raws]
    found = top = None
    for i, p in enumerate(plains):
        if not p.lstrip().startswith("❯"):
            continue
        above = next((j for j in range(i - 1, -1, -1) if plains[j].strip()), None)
        if above is not None and plains[above].startswith("─"):
            found, top = i, above
    if found is None:
        return "unknown"
    bottom = next((k for k in range(found + 1, len(plains)) if _RULE_RE.match(plains[k])), None)
    if bottom is None:
        return "unknown"
    width = _RULE_RE.match(plains[bottom]).end()
    if not _rule_ends_at(plains[top], width):
        return "unknown"
    dim = False
    for k in range(found, bottom):
        cells, dim = _cells(raws[k], dim)
        col, prompt = 0, k == found  # prompt: 아직 ❯ 앞이다
        for c, d in cells:
            if col >= width:
                break
            if prompt:
                prompt = c != "❯"
            elif not d and not c.isspace():
                return "draft"
            col += display_width(c)
    return "empty"


# ---- 셸: herdr · 파일 · 시계 (여기부터 입출력이 있다) ----

DOCS_EVERY_S = 10.0  # 열린 설계서를 이만큼마다 읽는다
DOCS_TIMEOUT_S = 2.0
SEAT_LABEL = "seat"
TAB_COMMAND, TAB_BACK = "지휘", "뒤"  # 트랙 탭은 트랙을 열 때 트랙 이름으로 생긴다
ROLES = ("verify", "impl", "solo")
NAME_MAX = 32  # herdr가 받는 칸 이름의 길이
NAME_RE = re.compile(r"[a-z][a-z0-9_-]{0,%d}" % (NAME_MAX - 1))
LONG_NAME_RE = re.compile(r"[a-z][a-z0-9_-]*")  # 줄이기 전 이름: 길이만 빼고 NAME_RE와 같다


class HerdrError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(f"{code}: {message}" if message else code)
        self.code = code


START_WAIT_S = 30  # herdr가 세션이 뜨기를 기다리는 시간(agent start --timeout). 0.9.5의 기본값과 같다
START_GRACE_S = 10  # herdr가 스스로 포기하고 답할 시간. 우리가 먼저 끊으면 뜨는 중인 세션을 실패로 읽는다


class Herdr:
    """herdr CLI 부르기. session이 있으면 늘 `--session`을 붙인다."""

    def __init__(self, session: Optional[str], timeout_s: float = 10.0):
        self.session = session
        self.timeout_s = timeout_s

    def _run(self, args) -> subprocess.CompletedProcess:
        cmd = ["herdr"] + (["--session", self.session] if self.session else []) + list(args)
        limit = START_WAIT_S + START_GRACE_S if tuple(args[:2]) == ("agent", "start") else self.timeout_s
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=limit)
        except subprocess.TimeoutExpired:
            raise HerdrError("timeout", f"herdr {' '.join(args[:2])}가 {limit:g}초 안에 끝나지 않았다")

    def text(self, *args: str) -> str:
        """결과가 JSON이 아닌 명령(pane read · agent read): 성공하면 stdout 그대로."""
        r = self._run(args)
        if r.returncode == 0:
            return r.stdout
        try:
            err = json.loads(r.stdout or r.stderr).get("error") or {}
            code = str(err.get("code"))
        except (ValueError, AttributeError):
            code = "herdr_failed"
        raise HerdrError(code, (r.stderr or r.stdout).strip()[:300])

    def __call__(self, *args: str) -> Any:
        r = self._run(args)
        data = None
        for text in (r.stdout, r.stderr):
            try:
                data = json.loads(text)
                break
            except ValueError:
                continue
        if r.returncode == 0 and isinstance(data, dict) and "result" in data:
            return data["result"]
        if r.returncode == 0 and not r.stdout.strip():  # pane run처럼 성공하면 아무것도 안 쓰는 명령
            return {}
        err = data.get("error") if isinstance(data, dict) else None
        if isinstance(err, dict):
            raise HerdrError(str(err.get("code")), str(err.get("message", "")))
        raise HerdrError("herdr_failed", (r.stderr or r.stdout).strip()[:300])


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _state_dir() -> str:
    return os.environ.get("SEAT_STATE_DIR") or os.path.expanduser("~/.local/state/herdr-seat")


def _claude_json_path() -> str:
    return os.environ.get("SEAT_CLAUDE_JSON") or os.path.expanduser("~/.claude.json")


# 짝 없는 서러게이트는 UTF-8로 못 쓴다. `\ud83d` 꼴로 바꿔 쓰면 JSON이 그대로 읽는다
LONE_SURROGATE = "backslashreplace"


def _append_jsonl(path: str, obj: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", errors=LONE_SURROGATE) as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def _ledger_start(name, track, role, session_id, cwd, pane_id) -> None:
    _append_jsonl(os.path.join(_state_dir(), "tracks.jsonl"), {
        "kind": "start", "name": name, "track": track, "role": role, "session_id": session_id,
        "cwd": cwd, "pane_id": pane_id, "started_at": _now_iso(),
    })


def _warn(msg: str) -> None:
    print(f"seat: {msg}", file=sys.stderr)


def _seat_workspace(h: Herdr) -> Optional[str]:
    for w in h("workspace", "list").get("workspaces", []):
        if w.get("label") == SEAT_LABEL:
            return w.get("workspace_id")
    return None


def write_trust(folder: str) -> bool:
    """신뢰 파일에 folder의 신뢰 값을 쓴다(백업 → 임시 파일 → 이름 바꾸기 → 다시 읽어 확인).

    쓸 것이 없거나 성공하면 True, 실패하면 경고를 쓰고 False. 깨진 파일은 건드리지 않는다.
    """
    path = os.path.realpath(_claude_json_path())  # 링크면 링크가 가리키는 파일을 바꾼다
    try:
        with open(path, encoding="utf-8") as f:
            original = f.read()
            read_stat = os.fstat(f.fileno())
        new = set_trust(original, folder)
    except (OSError, ValueError) as e:
        _warn(f"신뢰 실패: {path}를 읽지 못했다({e}). 파일은 그대로 둔다")
        return False
    if new is None:
        return True
    backup_dir = os.path.join(_state_dir(), "backup")
    tmp = None
    try:
        os.makedirs(backup_dir, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        base = os.path.join(backup_dir, "claude.json." + stamp)
        # 같은 초 백업은 지금 있는 것 중 가장 큰 번호 다음을 쓴다(지워진 번호를 다시 쓰면 시각 순이 꼬인다)
        used = [int(m.group(2) or 0) for m in map(_BACKUP_RE.match, os.listdir(backup_dir))
                if m and m.group(1) == stamp]
        n = max(used) + 1 if used else 0
        backup = f"{base}-{n}" if n else base
        while True:  # 이미 있는 백업은 덮지 않는다
            try:
                fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                break
            except FileExistsError:
                n += 1
                backup = f"{base}-{n}"
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(original)
        mode = os.stat(path).st_mode & 0o7777
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".claude.json.seat-")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), mode)
            f.write(new)
        now_stat = os.stat(path)
        if (now_stat.st_size, now_stat.st_mtime_ns) != (read_stat.st_size, read_stat.st_mtime_ns):
            _warn(f"신뢰 실패: 읽은 뒤 {path}가 바뀌었다. 덮지 않는다")
            os.unlink(tmp)
            return False
        os.replace(tmp, path)
        tmp = None
        with open(path, encoding="utf-8") as f:
            reread = f.read()
    except (OSError, ValueError) as e:  # ValueError: 인코딩할 수 없는 글자 등
        _warn(f"신뢰 실패: 쓰기 중 오류({e.__class__.__name__}: {e})")
        return False
    finally:
        if tmp is not None and os.path.exists(tmp):
            try:
                os.unlink(tmp)
            except OSError:
                pass
    if not trust_only_changed(original, reread, folder):
        _warn(f"신뢰 실패: 다시 읽은 {path}에 신뢰 값 말고도 바뀐 것이 있다. 백업: {backup}")
        return False
    for name in backups_to_delete(os.listdir(backup_dir), TRUST_BACKUP_KEEP):
        try:
            os.unlink(os.path.join(backup_dir, name))
        except OSError:
            pass
    return True


def _agent_start(h: Herdr, name: str, pane: str, *args: str) -> None:
    h("agent", "start", name, "--kind", "claude", "--pane", pane, "--timeout", str(START_WAIT_S * 1000), "--", *args)


def _maybe_up(h: Herdr, name: str, pane: str, e: HerdrError) -> bool:
    """시작이 실패했지만 칸에 세션이 있을 수 있나. True면 칸을 닫지 않는다.
    timeout은 우리가 끊었을 때도, herdr가 포기했을 때도 나온다. 그 칸이 목록에 있으면 떴거나 뜨는 중이고, 목록을 못 읽으면 모른다."""
    if e.code == "agent_not_ready":
        return True
    if e.code != "timeout":
        return False
    try:
        found = next((ag for ag in h("agent", "list")["agents"] if ag.get("pane_id") == pane), None)
        if found is not None and not found.get("name"):  # herdr는 포기할 때 이름을 뗀다. 이름이 없으면 상태판이 닫힌 트랙으로 적는다
            h("agent", "rename", pane, name)
    except (HerdrError, KeyError) as err:
        _warn(f"{pane}의 {name}이 떴는지, 이름이 붙었는지 모른다({err}). 칸을 닫지 않는다")
        return True
    return found is not None


# 지휘의 herdr 이름 = Claude 세션 이름(-n). 꺼진 옛 원격 세션 `conductor`와 겹치지 않게 고유하게 둔다
CONDUCTOR = "conductor-seat"


# 지휘 탭 칸 비율(PRD 「결정」 seat-layout). `pane split --ratio r`이면 원래 칸이 r을 갖는다
UP_CONDUCTOR_SPLIT = 0.5  # 왼쪽 지휘 50 : 오른쪽 열 50
UP_BOARD_RATIO = 0.4  # 오른쪽 열에서 위 상태판 40 : 아래 보는 칸 60


def cmd_up(h: Herdr, a) -> int:
    cwd = os.path.realpath(a.cwd)
    if _seat_workspace(h) is not None:
        _warn("seat 워크스페이스가 이미 있다")
        return 2
    created = h("workspace", "create", "--label", SEAT_LABEL, "--cwd", cwd, "--no-focus")
    ws = created["workspace"]["workspace_id"]
    root_pane = created["root_pane"]["pane_id"]
    h("tab", "rename", created["tab"]["tab_id"], TAB_COMMAND)
    h("tab", "create", "--workspace", ws, "--label", TAB_BACK, "--cwd", cwd, "--no-focus")
    # 오른쪽 열을 먼저 떼어야 지휘 칸이 영역 높이 전체를 갖는다. 다음에 오른쪽 열 아래를 보는 칸으로
    board_pane = h("pane", "split", root_pane, "--direction", "right", "--ratio", f"{UP_CONDUCTOR_SPLIT:g}",
                   "--cwd", cwd, "--no-focus")["pane"]["pane_id"]
    view_pane = h("pane", "split", board_pane, "--direction", "down", "--ratio", f"{UP_BOARD_RATIO:g}",
                  "--cwd", cwd, "--no-focus")["pane"]["pane_id"]
    board_cmd = " ".join(shlex.quote(x) for x in [
        sys.executable, os.path.abspath(__file__), "board", "--conductor", a.conductor,
        "--timeout-min", f"{a.timeout_min:g}", "--interval", f"{a.interval:g}",
        "--gh-interval", f"{a.gh_interval:g}"])
    h("pane", "run", board_pane, board_cmd)
    h("pane", "run", view_pane, " ".join(shlex.quote(x) for x in [sys.executable, os.path.abspath(__file__), "view"]))
    sid = str(uuid.uuid4())
    not_ready = False
    try:
        _agent_start(h, a.conductor, root_pane, "--session-id", sid, "-n", a.conductor, *a.claude_args)
    except HerdrError as e:
        if not _maybe_up(h, a.conductor, root_pane, e):
            raise
        not_ready = True
    _ledger_start(a.conductor, None, "conductor", sid, cwd, root_pane)
    if not_ready:
        print(f"지휘 칸 {root_pane}이 시작 중 막혔다. 그 칸을 확인해 달라")
        return 3
    print(f"seat 준비: 지휘 {root_pane} · 상태판 {board_pane} · 보는 칸 {view_pane}")
    return 0


def pane_name(track: str, tail: str) -> str:
    """herdr 칸 이름 <트랙><꼬리>. NAME_MAX자를 넘으면 트랙 이름의 앞부분만 남기고 꼬리(-verify · -impl2 등)는 그대로 둔다.
    원래 트랙 이름은 시작 기록(_ledger_start)의 track 칸에 있다."""
    if len(track) + len(tail) <= NAME_MAX:
        return track + tail
    return track[:max(0, NAME_MAX - len(tail))].rstrip("-_") + tail


def _track_tail(track: str, role: str, claude_args: List[str]) -> str:
    """칸 이름의 꼬리. 구현은 claude 인자 -n이 <트랙>-impl<숫자>면 -impl<숫자>(같은 트랙 둘째 구현 세션), 아니면 -<역할>."""
    n = None
    for i, x in enumerate(claude_args):
        if x in ("-n", "--name") and i + 1 < len(claude_args):
            n = claude_args[i + 1]
        elif x.startswith("--name="):
            n = x[len("--name="):]
    if role == "impl" and n and re.fullmatch(re.escape(f"{track}-impl") + r"\d+", n):
        return n[len(track):]
    return f"-{role}"


def _track_name(track: str, role: str, claude_args: List[str]) -> str:
    return pane_name(track, _track_tail(track, role, claude_args))


SHELL_WAIT_S = 60  # 새 칸의 셸이 준비되기를 기다리는 시간. 맥이 바쁠 때 6.2초 걸렸다(2026-12 실측)
SHELL_RETRY_S = 0.5


def _start_when_ready(h: Herdr, name: str, pane: str, *args: str) -> None:
    """새 칸에 세션을 띄운다. 셸이 아직 준비되지 않았으면(agent_pane_busy) 첫 시도부터 SHELL_WAIT_S까지 다시 부른다."""
    end = time.monotonic() + SHELL_WAIT_S
    waiting = False
    while True:
        try:
            _agent_start(h, name, pane, *args)
            return
        except HerdrError as e:
            if e.code != "agent_pane_busy" or time.monotonic() + SHELL_RETRY_S > end:
                raise
        if not waiting:
            waiting = True
            _warn(f"{pane}의 셸이 준비되기를 기다린다(최대 {SHELL_WAIT_S}초)")
        time.sleep(SHELL_RETRY_S)


def cmd_track(h: Herdr, a) -> int:
    name = _track_name(a.track, a.role, a.claude_args)
    cwd = os.path.realpath(a.cwd)
    ws = _seat_workspace(h)
    if ws is None:
        _warn("seat 워크스페이스가 없다. seat up을 먼저 부른다")
        return 2
    # 이름 검사는 탭을 만들기 전에 한다
    agents = h("agent", "list").get("agents", [])
    if any(ag.get("name") == name for ag in agents):
        full = a.track + _track_tail(a.track, a.role, a.claude_args)
        _warn(f"{name} 에이전트가 이미 있다" + (f". {full}을 {NAME_MAX}자로 줄인 이름이다" if full != name else ""))
        return 2
    # 트랙 탭 = seat 워크스페이스에서 라벨이 트랙 이름인 탭
    tab = next((t.get("tab_id") for t in h("tab", "list", "--workspace", ws).get("tabs", [])
                if t.get("label") == a.track), None)
    if tab is None and a.role == "impl":
        _warn(f"「{a.track}」 탭이 없다. 검증을 먼저 띄운다")
        return 2

    trust_ok = write_trust(cwd)

    created_tab = None
    if tab is None:  # 검증, 트랙 탭 없음: 새 탭의 첫 칸에 띄운다(더 나누지 않는다)
        created = h("tab", "create", "--workspace", ws, "--label", a.track, "--cwd", cwd, "--no-focus")
        created_tab = created["tab"]["tab_id"]
        new_pane = created["root_pane"]["pane_id"]
    else:
        panes = [p for p in h("pane", "list", "--workspace", ws).get("panes", []) if p.get("tab_id") == tab]
        if a.role == "impl":  # 같은 트랙 검증 칸(없으면 탭 첫 칸)의 오른쪽 반
            vpane = next((ag.get("pane_id") for ag in agents if ag.get("name") == pane_name(a.track, "-verify")), None)
            base = vpane if vpane in {p.get("pane_id") for p in panes} else panes[0]["pane_id"]
            new_pane = h("pane", "split", base, "--direction", "right", "--ratio", "0.5", "--cwd", cwd,
                         "--no-focus")["pane"]["pane_id"]
        else:  # 다시 연 검증(드문 일): 지금 나누기 규칙, 자리는 맞추지 않는다
            direction = "right" if len(panes) % 2 == 1 else "down"
            new_pane = h("pane", "split", panes[-1]["pane_id"], "--direction", direction, "--cwd", cwd,
                         "--no-focus")["pane"]["pane_id"]
    sid = str(uuid.uuid4())
    not_ready = False
    try:
        _start_when_ready(h, name, new_pane, "--session-id", sid, *a.claude_args)
    except HerdrError as e:
        if not _maybe_up(h, name, new_pane, e):
            if created_tab is not None:
                _warn(f"{name} 시작 실패({e}). 이 명령이 만든 탭 {created_tab}을 닫는다")
                try:
                    h("tab", "close", created_tab)
                except HerdrError as close_err:
                    _warn(f"탭 {created_tab} 닫기 실패({close_err})")
                return 1
            _warn(f"{name} 시작 실패({e}). 이 명령이 만든 칸 {new_pane}을 닫는다")
            try:
                h("pane", "close", new_pane)
            except HerdrError as close_err:
                _warn(f"칸 {new_pane} 닫기 실패({close_err})")
            return 1
        not_ready = True
        print(f"{new_pane}에서 확인 필요: {name}이 시작 중 막혔다"
              + (". 프롬프트는 넣지 않았다" if a.prompt else ""))
    if not not_ready and a.prompt:
        try:
            h("agent", "prompt", name, a.prompt)
        except HerdrError as e:
            _warn(f"{name}에 프롬프트를 넣지 못했다({e})")
    _ledger_start(name, a.track, a.role, sid, cwd, new_pane)
    if not trust_ok:
        return 4
    if not_ready:
        return 3
    print(f"{name} 띄움: {new_pane}")
    return 0


def cmd_hold(a) -> int:
    """떠 있는 트랙을 대기로 적거나(기본) 푼다(--off). 상태판이 다음 바퀴에 읽는다."""
    path = os.path.join(_state_dir(), "tracks.jsonl")
    lines = _read_lines(path)
    if not lines and _unreadable(path):
        _warn("트랙 기록을 못 읽었다. 아무것도 적지 않았다")
        return 2
    names = {str(t.get("track") or t.get("name")) for t in open_tracks(lines)}
    if a.track in names:
        found = {a.track}
    else:
        prefixes = [os.path.basename(r.rstrip("/")) for r in (conductor_conf() or {}).get("repos") or []]
        found = {n for n in names if _short_track(n, prefixes) == a.track}
        try:
            with open(os.path.join(_state_dir(), "board.json"), encoding="utf-8") as f:
                found |= {str(t.get("track")) for t in json.load(f)["tracks"] if t.get("ledger_track") == a.track} & names
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            pass  # 상태판이 돈 적이 없으면 장부 이름으로는 못 찾는다
    if len(found) != 1:
        what = f"{len(found)}개가 맞는다. 전체 이름으로 부른다" if found else "떠 있는 트랙에서 못 찾았다"
        some = ", ".join(_plain(n) for n in sorted(found or names))
        _warn(f"{_plain(a.track)}: {what}. 아무것도 적지 않았다" + (f" ({'맞은 것' if found else '떠 있는 트랙'}: {some})" if some else ""))
        return 2
    track = found.pop()
    name, held = _plain(track), track in held_tracks(lines)[0]
    if held != a.off:
        print(f"{name}: " + ("대기가 아니다. 그대로 둔다" if a.off else "이미 대기다. 그대로 둔다"))
        return 0
    rec = {"kind": "unhold" if a.off else "hold", "track": track, "at": _iso(time.time())}
    _append_jsonl(path, dict(rec, by="command") if a.off else rec)
    print(f"{name}: " + ("대기를 풀었다. 시간 초과를 지금부터 다시 잰다" if a.off else "대기로 적었다. 시간 초과로 깨우지 않는다"))
    return 0


def _projects_dir() -> str:
    return os.environ.get("SEAT_CLAUDE_PROJECTS") or os.path.expanduser("~/.claude/projects")


def _read_lines(path: str) -> List[str]:
    try:
        # 못 읽는 바이트는 대체 글자로: 그 줄만 JSON이 아니게 되어 건너뛰고 다른 줄은 그대로 쓴다
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def _unreadable(path: str) -> bool:
    """파일이 있는데 못 읽는가. 없는 것은 못 읽은 것이 아니다."""
    try:
        with open(path, "rb") as f:
            f.read(1)
    except FileNotFoundError:
        return False
    except OSError:
        return True
    return False


class _Transcript(_Tally):
    """대화 기록 하나의 이어 읽기 상태: 읽은 바이트 위치 + 응답 모음(_Tally와 같은 규칙)."""

    def __init__(self):
        super().__init__()
        self.pos = 0
        self.events: List[dict] = []  # 도구 부름 · 응답 끝(헛깨움 판정용)

    def add(self, line) -> None:
        super().add(line)
        self.events.extend(transcript_events(line))

    def feed(self, path: str) -> None:
        size = os.path.getsize(path)
        if size < self.pos:  # 줄어들었으면 처음부터
            self.__init__()
        if size == self.pos:
            return
        with open(path, "rb") as f:
            f.seek(self.pos)
            chunk = f.read()
        end = chunk.rfind(b"\n")
        if end < 0:  # 줄바꿈 없는 끝 줄은 완성된 뒤 센다
            return
        self.pos += end + 1
        for raw in chunk[:end].split(b"\n"):
            try:
                self.add(raw.decode("utf-8"))
            except UnicodeDecodeError:
                continue


class _Compacts:
    """대화 기록 하나의 압축 수. 늘어난 만큼만 이어 읽는다.
    압축 줄의 꼴은 플러그인 `conductor` 스킬의 `scripts/usage_tally.py`와 같다. 같은 uuid는 한 파일 안에서만 한 번으로 센다:
    대화를 갈라 새 세션으로 이으면 베껴진 압축 줄도 새 세션의 것으로 센다."""

    def __init__(self):
        self.pos = 0
        self.count = 0
        self._ids: set = set()

    def feed(self, path: str) -> int:
        size = os.path.getsize(path)
        if size < self.pos:  # 줄어들었으면 처음부터
            self.__init__()
        if size > self.pos:
            with open(path, "rb") as f:
                f.seek(self.pos)
                for raw in f:  # 수백 MB인 기록이 있어 통째로 올리지 않는다
                    if not raw.endswith(b"\n"):  # 쓰는 중인 끝 줄은 완성된 뒤 센다
                        break
                    self.pos += len(raw)
                    if b"compact_boundary" in raw:  # 나머지 줄은 JSON으로 풀지 않는다
                        self._add(raw)
        return self.count

    def _add(self, raw: bytes) -> None:
        try:
            x = json.loads(raw)
        except (ValueError, RecursionError):
            return
        if not isinstance(x, dict) or x.get("type") != "system" or x.get("subtype") != "compact_boundary":
            return
        key = x.get("uuid")
        if isinstance(key, str):
            if key in self._ids:
                return
            self._ids.add(key)
        self.count += 1


META_TTL_MS = 60000  # 칸 메타데이터가 이 시간 뒤 사라진다(상태판이 멈추면 사이드바도 비워진다)
META_REFRESH_S = 30  # 값이 같아도 이 간격으로 다시 보고해 TTL 안에 둔다


LATE_WAIT_S = 60  # herdr가 늦게 답하면 넣은 글이 지휘의 대화 기록에 보일 때까지 이만큼 기다린다


@dataclass
class LatePrompt:
    """herdr가 제때 답하지 않아 들어갔는지 모르는 깨움 글."""
    line: str
    at: float  # 넣으려 한 시각
    path: str  # 지휘의 대화 기록
    pos: int  # 넣기 직전 그 기록의 크기. 이 뒤에 쓰인 줄만 본다
    landed: Callable[[], List[dict]]  # 들어간 것이 확인되면 할 일. 돌려줌: wake.jsonl에 쓸 줄들

    def seen(self) -> Optional[bool]:
        """넣은 글이 대화 기록에 있나. 기록을 못 읽으면 None."""
        try:
            with open(self.path, "rb") as f:
                f.seek(self.pos)
                got = f.read()
        except OSError:
            return None
        return json.dumps(self.line, ensure_ascii=False)[1:-1].encode() in got


class BoardLoop:
    """상태판 한 바퀴: herdr 읽기 → 판정 → 알림 · 깨우기 · 기록 → 그리기."""

    def __init__(self, h: Herdr, conductor: str, timeout_min: float, gh_interval: float = 300):
        self.h = h
        self.gh_interval = gh_interval
        self._gh: Optional[dict] = None  # 마지막 gh_scan 결과(메모리에만)
        self._gh_at: Optional[float] = None
        self._gh_thread: Optional[threading.Thread] = None
        self._meta: Dict[str, Tuple[tuple, float]] = {}  # 칸 → (지난 보고 값, 보고 시각)
        self._late: Optional[LatePrompt] = None  # 들어갔는지 아직 모르는 깨움 글. 있는 동안 다른 글을 넣지 않는다
        self._boss_log: Optional[str] = None  # 이 바퀴 지휘 세션의 대화 기록 경로. 모르면 None
        self._cleanup_sig: Optional[tuple] = None  # (경로, 종류, 이유) 같은 이유가 이어지면 한 번만 쓴다
        self._compacts: Dict[str, _Compacts] = {}  # 떠 있는 트랙 세션의 대화 기록 경로 → 압축 수
        self._compact_sig: Optional[tuple] = None  # (세션 번호, 단, 종류, 이유) 위와 같다
        self._sync_sig: Optional[tuple] = None  # (받는 폴더의 커밋, 종류, 이유) 위와 같다
        self._sync_seen: Tuple[Any, Any] = (None, None)  # 마지막으로 센 조회의 (시각, 받는 폴더의 커밋)
        self._sync_reads = 0  # 그 커밋에서 이어 멈춤으로 보인 조회 수
        self._inbox = InboxReader()
        self._ledger = LedgerState()
        self._usage = UsageState()
        self._memory = MemoryState()
        self._worktrees = WorktreeState()
        self._cpu = CpuMeter()
        self._notes = TodoNotes()
        self._track_marks = TrackMarks()
        self._track_notes = TrackNotes()
        self.stale = False  # 새 코드를 못 읽어 옛 코드로 도는 중
        self._repo_of: Dict[str, Optional[str]] = {}  # worktree → 레포 경로(git 공통 폴더의 부모)
        self._seen_q: set = set()  # 본 Stopped 질문 id
        self._first_q = True  # 첫 바퀴는 이미 있던 질문으로 울리지 않는다
        self._blocked_prev: set = set()  # 지난 바퀴 blocked step이 있던 트랙
        self._unblocked_at: Dict[str, float] = {}  # 트랙 → blocked가 풀린 것을 본 바퀴 시각
        self._docs: Optional[List[dict]] = None  # 마지막으로 읽은 열린 설계서들. 못 읽었으면 None
        self._docs_at: Optional[float] = None
        self._rested: Dict[str, float] = {}  # 대기 뒤에 쉰 것을 본 칸 → 그 대기를 적은 시각
        self.conductor = conductor
        self.timeout_min = timeout_min
        self.board = Board(conductor, timeout_s=timeout_min * 60)
        self.state = _state_dir()
        self.ledger_path = os.path.join(self.state, "tracks.jsonl")
        self.wake_path = os.path.join(self.state, "wake.jsonl")
        self.notify_log = os.environ.get("SEAT_NOTIFY_LOG")
        self._transcripts: Dict[str, _Transcript] = {}
        self._procs: List[Tuple[str, subprocess.Popen]] = []
        # 켤 때 이미 깨운 worktree를 다시 채운다: 다시 켜도 같은 경로로 두 번 깨우지 않는다
        self._woken = {r.get("path") for r in _json_lines(_read_lines(self.wake_path))
                       if r.get("kind") == "delivered" and r.get("wake") == "cleanup" and r.get("path")}
        self._sync_woken = {r.get("head") for r in _json_lines(_read_lines(self.wake_path))
                            if r.get("kind") == "delivered" and r.get("wake") == "sync" and r.get("head")}
        self._compact_woken: Dict[str, int] = {}  # 세션 번호 → 깨운 가장 높은 단(압축 수 // COMPACT_WAKE_EVERY)
        for r in _json_lines(_read_lines(self.wake_path)):
            if r.get("kind") == "delivered" and r.get("wake") == "compact" and _num(r.get("count")):
                self._compact_mark(str(r.get("session_id")), r["count"])

    # ── 알림 ──
    def _notify(self, title: str, body: str, warnings: List[str]) -> None:
        if self.notify_log:
            _append_jsonl(self.notify_log, {"at": _now_iso(), "title": title, "body": body})
            return
        try:
            # 제목 · 본문은 스크립트 글에 끼우지 않고 인자로 넘긴다
            self._procs.append(("osascript", subprocess.Popen(
                ["osascript", "-e", "on run argv",
                 "-e", "display notification (item 2 of argv) with title (item 1 of argv)",
                 "-e", "end run", title, body],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
            self._procs.append(("afplay", subprocess.Popen(
                ["afplay", "/System/Library/Sounds/Glass.aiff"],
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
        except OSError as e:
            warnings.append(f"알림 실패({e.__class__.__name__})")

    def _reap(self, warnings: List[str]) -> None:
        alive = []
        for kind, p in self._procs:
            rc = p.poll()
            if rc is None:
                alive.append((kind, p))
            elif rc != 0 and kind == "osascript":
                warnings.append(f"알림 실패(osascript {rc})")
        self._procs = alive

    # ── 토큰 ──
    def _tokens(self, start: Optional[dict], day_start=None) -> tuple:
        """(total, last_ts). 대화 기록이 없으면 (None, None). 늘어난 만큼만 이어 읽는다."""
        if not start or not isinstance(start.get("session_id"), str) or not isinstance(start.get("cwd"), str):
            return None, None
        path = os.path.join(_projects_dir(), project_dir(start["cwd"]), f"{start['session_id']}.jsonl")
        tr = self._transcripts.setdefault(path, _Transcript())
        try:
            tr.feed(path)
        except OSError:
            self._transcripts.pop(path, None)
            return None, None
        return tr.totals(day_start)

    # ── gh 조회 (뒤에서: 레포 넷에 4초쯤 걸려 바퀴를 멈추지 않게) ──
    def _gh_poll(self, conf: Optional[dict], now: float) -> None:
        if conf is None:
            return
        th = self._gh_thread
        if th is not None:
            if th.is_alive():
                return
            self._gh_thread = None
        if self._gh_at is not None and now - self._gh_at < self.gh_interval:
            return
        self._gh_at = now
        prev = self._gh

        def run():
            try:
                self._gh = gh_scan(conf, prev, now)
            except Exception:  # noqa: BLE001 — 뒤 조회가 죽어도 상태판은 돈다. 실패로 보인다
                self._gh = _gh_failed(prev)

        self._gh_thread = threading.Thread(target=run, daemon=True)
        self._gh_thread.start()

    # ── 대기 ──
    def _worked_again(self, rows: List[dict], held_of: Dict[str, float], names_of: Dict[str, set]) -> List[str]:
        """대기로 적은 뒤 쉰 것을 본 칸이 다시 HOLD_WORK_MIN 넘게 일하는 트랙들. 적을 때부터 하던 일은 세지 않는다."""
        self._rested = {n: at for n, at in self._rested.items() if held_of.get(n) == at}  # 풀렸거나 새로 적은 대기는 다시 본다
        again = set()
        for row in rows:
            name = row["name"]
            if name not in held_of:
                continue
            if row["status"] in READY_STATES:
                self._rested[name] = held_of[name]
            elif row["status"] == "working" and name in self._rested and row["minutes"] >= HOLD_WORK_MIN:
                again.add(name)
        return [track for track, names in names_of.items() if names & again]

    # ── 한 바퀴 ──
    def once(self, now: float, width: int = 80, rows: Optional[int] = None) -> List[Row]:
        """한 바퀴를 돌고 그린 줄들을 돌려준다. 뜻밖의 예외는 밖으로 내지 않고 머리줄 경고로 그린다."""
        try:
            return self._once(now, width, rows)
        except Exception as e:  # noqa: BLE001 — 상태판은 죽지 않고 다음 바퀴에 처음부터 다시 돈다
            return render_board(self._bare_model(now, [f"상태판 오류({e.__class__.__name__})"]), width, rows)

    def _bare_model(self, now: float, warnings: List[str]) -> dict:
        """화면 전체를 못 읽은 바퀴의 빈 모형. blind라 빈 값이 「없음」이 아니라 「모름」으로 보인다."""
        if self.stale:
            warnings = [STALE_MSG] + warnings
        return {"at": now, "blind": True, "conductor": None, "wakes": {"today": 0, "idle": 0, "unknown": 0},
                "output_today": None, "warnings": warnings, "repo_prefixes": [], "projects": [], "my_turn": [],
                "tracks": [], "threads": [], "done_today": {"decisions": 0, "merges": 0},
                "inbox": {"ok": False, "url": None}, "cleanup": None, "gh": {"ok": True, "last_ok": None}}

    def _wakes_today(self, now: float) -> List[float]:
        """오늘(로컬 자정 뒤) 넣은 timeout 깨움 시각들. compact · cleanup · sync 깨움(wake 키 있음)은 빼고 센다."""
        mid = local_midnight(now)
        out = []
        for r in _json_lines(_read_lines(self.wake_path)):
            at = _epoch_of(r.get("at"))
            if r.get("kind") == "delivered" and "wake" not in r and at is not None and at >= mid:
                out.append(at)
        return out

    def _conductor_day(self, starts: List[dict], midnight: float) -> Tuple[Optional[int], list, bool]:
        """(오늘 출력 수, 도구 · 응답 끝, 읽었나). 지휘 시작 줄의 세션 전부를 합친다. 기록이 하나도 없으면 (None, [], False)."""
        paths = {os.path.join(_projects_dir(), project_dir(r["cwd"]), f"{r['session_id']}.jsonl"): r for r in starts
                 if isinstance(r.get("session_id"), str) and isinstance(r.get("cwd"), str)}
        day, events, readable = _Tally(), [], False
        for path, start in paths.items():
            try:
                old = os.path.getmtime(path) < midnight
            except OSError:
                continue
            if old:  # 오늘 바뀌지 않은 기록에는 오늘 응답이 없다. 열지 않고 0으로 센다
                readable = True
                continue
            if self._tokens(start)[0] is None:
                continue
            readable = True
            tr = self._transcripts[path]
            day.merge(tr)
            events += tr.events
        return (day.totals(midnight)[0] if readable else None), events, readable

    def _report_meta(self, pane: str, label: str, now: float, warnings: List[str],
                     step: Optional[str] = None, waiting: Optional[str] = None) -> None:
        """사이드바 칸 메타데이터: 보이는 이름(label), 트랙 칸이면 단계 · 기다림 토큰도.
        값이 같고 30초가 안 지났으면 다시 보고하지 않는다."""
        value = (label, step, waiting)
        last = self._meta.get(pane)
        if last is not None and last[0] == value and now - last[1] < META_REFRESH_S:
            return
        args = ["pane", "report-metadata", pane, "--source", "seat", "--display-agent", label]
        if step is not None:
            args += ["--token", f"step={step}", "--token", f"waiting={waiting or ''}"]
        else:  # herdr는 같은 source의 토큰을 합친다: 트랙에서 빠진 칸의 지난 단계가 남지 않게 지운다(실측)
            args += ["--clear-token", "step", "--clear-token", "waiting"]
        try:
            self.h(*args, "--ttl-ms", str(META_TTL_MS))
        except HerdrError:
            self._meta.pop(pane, None)
            if "사이드바 보고 실패" not in warnings:
                warnings.append("사이드바 보고 실패")
            return
        self._meta[pane] = (value, now)

    def _ws_labels(self) -> Dict[str, str]:
        """워크스페이스 id → label. 못 읽으면 빈 사전(사이드바 이름이 세션 이름만 된다)."""
        try:
            listed = self.h("workspace", "list")
        except HerdrError:
            return {}
        spaces = listed.get("workspaces") if isinstance(listed, dict) else None
        return {str(w.get("workspace_id")): str(w.get("label") or "")
                for w in spaces if isinstance(w, dict)} if isinstance(spaces, list) else {}

    def _not_ready(self, conductor_status: Optional[str], target: str) -> Optional[str]:
        """지휘 칸 target에 지금 글을 넣으면 안 되는 이유. 넣어도 되면 None."""
        if conductor_status is None:
            return "no conductor"
        if conductor_status not in READY_STATES:
            return f"conductor {conductor_status}"
        try:
            state = input_state(self.h.text("agent", "read", target, "--source", "visible", "--format", "ansi"))
        except HerdrError:
            state = "unknown"
        if state == "draft":
            return "conductor typing"
        return None if state == "empty" else "conductor input unknown"

    def _put(self, target: str, line: str, now: float,
             landed: Callable[[], List[dict]]) -> Tuple[List[dict], Optional[str]]:
        """지휘 칸에 글을 넣는 자리는 여기 하나다. (들어갔을 때 쓸 줄들, 오류 코드). 들어갔으면 코드가 None이다.
        herdr가 늦으면 들어갔는지 모른다. 지휘의 대화 기록을 알면 다음 바퀴에 거기서 확인한다(_settle)."""
        path = self._boss_log
        try:
            pos = os.path.getsize(path) if path else 0
        except OSError:
            pos = 0
        try:
            self.h("agent", "prompt", target, line)
        except HerdrError as e:
            if e.code == "timeout" and path:
                self._late = LatePrompt(line, now, path, pos, landed)
            return [], e.code
        return landed(), None

    def _settle(self, now: float) -> Tuple[List[dict], bool]:
        """늦은 답의 글이 들어갔는지 본다. (쓸 줄들, 아직 기다리나).
        대화 기록에 있으면 넣은 것으로 적는다. LATE_WAIT_S가 지나도 없거나 기록을 못 읽으면 잊는다: 그 뒤의 판정이 다시 넣는다."""
        late = self._late
        if late is None:
            return [], False
        seen = late.seen()
        if seen is False and 0 <= now - late.at < LATE_WAIT_S:
            return [], True
        self._late = None
        return (late.landed() if seen else []), False

    def _compact_mark(self, sid: str, count: int) -> None:
        self._compact_woken[sid] = max(self._compact_woken.get(sid, 0), count // COMPACT_WAKE_EVERY)

    def _track_compacts(self, opened: List[dict], agents: list) -> List[dict]:
        """떠 있는 트랙 세션마다 {"session_id", "repo", "track", "role", "count"}. 기록을 못 읽은 세션은 뺀다(모름).
        지휘의 칸은 open_tracks가 역할로 이미 뺐다.
        세션 번호는 herdr가 아는 지금 것을 먼저 쓴다: 칸 안에서 새 대화를 열면 시작 기록의 번호는 옛 것이다."""
        live = {ag.get("name"): ag.get("agent_session") for ag in agents}
        out, seen = [], {}
        for t in opened:
            name, cwd = t.get("name"), t.get("cwd")
            if name not in live or not isinstance(cwd, str):
                continue
            ref = live[name]
            sid = (ref.get("value") if isinstance(ref, dict) else None) or t.get("session_id")
            if not isinstance(sid, str):
                continue
            path = os.path.join(_projects_dir(), project_dir(cwd), f"{sid}.jsonl")
            reader = self._compacts.get(path) or _Compacts()
            try:
                count = reader.feed(path)
            except OSError:
                continue
            seen[path] = reader
            out.append({"session_id": sid, "repo": os.path.basename(self._repo(cwd) or cwd),
                        "track": str(t.get("track") or name), "role": t.get("role"), "count": count})
        self._compacts = seen
        return out

    def _wake_compact(self, sessions: List[dict], conductor_status: Optional[str], target: str, now: float) -> List[dict]:
        """압축이 새 단(10 · 20 · 30번 …)에 닿은 트랙 세션 하나로 지휘 칸 target을 깨운다. 돌려줌: wake.jsonl에 쓸 줄들."""
        new = next((x for x in sessions
                    if x["count"] // COMPACT_WAKE_EVERY > self._compact_woken.get(x["session_id"], 0)), None)
        if new is None:
            return []
        sid, count = new["session_id"], new["count"]
        base = dict(new, at=_iso(now), wake="compact")
        kind, reason = "deferred", self._not_ready(conductor_status, target)
        if reason is None:
            def landed() -> List[dict]:
                self._compact_mark(sid, count)
                self._compact_sig = None
                return [dict(base, kind="delivered", reason="")]

            # 끊으라는 말이 아니다: 지금이 끊기 좋은 자리인지는 상태판이 모른다
            line = f"[seat] compact {new['repo']}={new['track']}({new['role']}) {count}번 · 다음 끊을 자리를 정한다"
            recs, code = self._put(target, line, now, landed)
            if code is None:
                return recs
            kind, reason = "failed", f"prompt failed {code}"
        sig = (sid, count // COMPACT_WAKE_EVERY, kind, reason)
        if sig == self._compact_sig:
            return []
        self._compact_sig = sig
        return [dict(base, kind=kind, reason=reason)]

    def _wake_sync(self, dotfiles, conductor_status: Optional[str], target: str, now: float) -> List[dict]:
        """설정 자동 받기가 이어 멈춰 있으면 지휘 칸 target을 한 번 깨운다. 돌려줌: wake.jsonl에 쓸 줄들.
        같은 멈춤은 받는 폴더의 커밋으로 가른다: 커밋이 그대로면 못 받은 가장 오래된 커밋도 그대로다."""
        d = dotfiles if isinstance(dotfiles, dict) else {}
        head, read_at = d.get("head"), d.get("read_at")
        if not isinstance(head, str) or not head or not _num(read_at):
            return []
        line = sync_line(d, now)
        if read_at != self._sync_seen[0]:  # 조회가 실패하면 앞 값이 그대로 와서 세지 않는다
            if line is None or head != self._sync_seen[1]:
                self._sync_reads = 0
            self._sync_reads += line is not None
            self._sync_seen = (read_at, head)
        if line is None or self._sync_reads < SYNC_WAKE_READS or head in self._sync_woken:
            return []
        kind, reason = "deferred", self._not_ready(conductor_status, target)
        if reason is None:  # 넣기 직전 다시 본다: 조회 뒤에 받았을 수 있다
            fresh = _checkout_head(sync_checkout())
            if fresh is None:
                reason = "checkout unreadable"
            elif fresh != head:
                reason = "checkout changed"
                self._sync_reads = 0
        if reason is None:
            def landed() -> List[dict]:
                self._sync_woken.add(head)
                self._sync_sig = (head, "delivered", "")
                return [{"at": _iso(now), "wake": "sync", "head": head, "kind": "delivered", "reason": ""}]

            recs, code = self._put(target, f"[seat] sync {line}", now, landed)
            if code is None:
                return recs
            kind, reason = "failed", f"prompt failed {code}"
        sig = (head, kind, reason)
        if sig == self._sync_sig:
            return []
        self._sync_sig = sig
        return [{"at": _iso(now), "wake": "sync", "head": head, "kind": kind, "reason": reason}]

    def _wake_cleanup(self, candidates: list, conductor_status: Optional[str], target: str, now: float) -> List[dict]:
        """새 지울 후보 하나로 지휘 칸 target을 깨운다. 넣기 규칙은 timeout과 같다. 돌려줌: wake.jsonl에 쓸 줄들."""
        new = next((c for c in candidates if c.get("path") and c["path"] not in self._woken), None)
        if new is None:
            return []
        repo, path = new.get("repo"), new["path"]
        reason = self._not_ready(conductor_status, target)
        if reason is None:
            # 넣기 직전 다시 본다: 스캔 뒤(또는 gh 실패로 남은 지난 후보) worktree가 바뀌었으면 넣지 않는다.
            # git이 실패해도 넣지 않는다. 깨운 집합에 넣지 않아 다시 깨끗해지면 깨운다
            head = _run(["git", "--no-optional-locks", "-C", path, "rev-parse", "HEAD"])
            if not _worktree_clean(path) or head is None or head.strip() != new.get("head"):
                reason = "worktree changed"
        base = {"at": _iso(now), "wake": "cleanup", "repo": repo, "path": path}
        if reason is None:
            def landed() -> List[dict]:
                self._woken.add(path)
                self._cleanup_sig = None
                return [dict(base, kind="delivered", reason="")]

            recs, code = self._put(target, f"[seat] cleanup {repo}={_tilde(path)}", now, landed)
            if code is None:
                return recs
            kind, reason = "failed", f"prompt failed {code}"
        else:
            kind = "deferred"
        sig = (path, kind, reason)
        if sig == self._cleanup_sig:
            return []
        self._cleanup_sig = sig
        return [dict(base, kind=kind, reason=reason)]

    def _write_model(self, model: dict, warnings: List[str]) -> None:
        path = os.path.join(self.state, "board.json")
        try:
            os.makedirs(self.state, exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix=".board-", suffix=".json", dir=self.state)
            try:
                with os.fdopen(fd, "w", encoding="utf-8", errors=LONE_SURROGATE) as f:
                    json.dump(model, f, ensure_ascii=False)
                os.replace(tmp, path)
            except BaseException:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
                raise
        except OSError as e:
            warnings.append(f"board.json 쓰기 실패({e.__class__.__name__})")

    def _repo(self, cwd: str) -> Optional[str]:
        """worktree → 레포 실제 경로(git 공통 폴더의 부모). worktree로 캐시하고 실패면 None."""
        if cwd not in self._repo_of:
            out = _run(["git", "--no-optional-locks", "-C", cwd, "rev-parse", "--path-format=absolute",
                        "--git-common-dir"])
            common = out.strip() if out else ""
            self._repo_of[cwd] = os.path.realpath(os.path.dirname(common.rstrip("/"))) if common else None
        return self._repo_of[cwd]

    def _open_docs(self, conf: Optional[dict], now: float) -> Optional[List[dict]]:
        """열린 설계서들. DOCS_EVERY_S마다 읽고 사이의 바퀴는 앞 결과를 쓴다. 지휘 설정이 없거나 못 읽었으면 None."""
        if conf is None:
            return None
        if self._docs_at is None or not 0 <= now - self._docs_at < DOCS_EVERY_S:
            self._docs_at, self._docs = now, None
            try:
                self._docs = self._read_docs(conf)
            except (OSError, ValueError, TypeError, AttributeError, RecursionError):  # 명령이 없거나 출력 꼴이 다르다
                pass
        return self._docs

    def _read_docs(self, conf: dict) -> Optional[List[dict]]:
        """plannotator에 열린 화면 → 지휘 레포나 지휘 자리의 설계서들 {"path", "real", "project", "since"}. 경로는 모형에 싣지 않는다."""
        code, out, _ = _run_group(["plannotator", "sessions", "--json"], DOCS_TIMEOUT_S)
        screens = json.loads(out) if code == 0 else None
        if not isinstance(screens, list):
            return None
        docs: Dict[str, dict] = {}
        for x in screens:
            since = _epoch_of(str(x.get("startedAt")).replace("Z", "+00:00"))  # 파이썬 3.10까지는 Z를 못 읽는다
            for path in (x.get("target") or "").split(", "):
                if os.path.basename(path) != "DESIGN-DOC.md" or not os.path.isabs(path):
                    continue
                real = os.path.realpath(path)
                repo = self._repo(os.path.dirname(real))
                if repo in conf["repos"]:
                    project = os.path.basename(repo.rstrip("/"))
                elif conf.get("seat") and _within(real, conf["seat"]):
                    project = "지휘"
                else:
                    continue
                docs.setdefault(real, {"path": path, "real": real, "project": project, "since": since})
        return list(docs.values())

    def _tab_bar_width(self) -> Optional[int]:
        """이 칸이 있는 탭의 폭. 탭 줄 오른쪽 글(bar)이 들어갈지 셀 때 쓴다. 못 읽으면 None."""
        pane = os.environ.get("HERDR_PANE_ID")
        if not pane:
            return None
        try:
            width = self.h("pane", "layout", "--pane", pane)["layout"]["area"]["width"]
        except (HerdrError, KeyError, TypeError):
            return None
        return width if _num(width) else None

    @staticmethod
    def _branch(cwd: str) -> Optional[str]:
        out = _run(["git", "--no-optional-locks", "-C", cwd, "branch", "--show-current"])
        return out.strip() or None if out else None

    @staticmethod
    def _visible(inbox: dict, conf: Optional[dict]) -> List[Tuple[str, dict]]:
        """보이는 Inbox 프로젝트: root가 지휘 설정 레포나 지휘 자리인 것. (보일 이름, 프로젝트) 목록."""
        if conf is None:
            return []
        repos = list(conf.get("repos") or [])
        out = []
        for p in inbox.get("projects") or []:
            root = (p.get("project") or {}).get("root")
            if not isinstance(root, str) or not root:
                continue
            real = os.path.realpath(root)
            if real in repos:
                out.append((os.path.basename(real.rstrip("/")), p))
            elif conf.get("seat") and real == conf["seat"]:
                out.append(("지휘", p))
        return out

    def _once(self, now: float, width: int, rows: Optional[int]) -> List[Row]:
        warnings: List[str] = [STALE_MSG] if self.stale else []
        self._reap(warnings)
        # 장부를 agent list보다 먼저 읽는다: 그 사이 track이 쓴 시작 줄을 「닫힘」으로 잘못 보지 않게
        ledger = _read_lines(self.ledger_path)
        if not ledger and _unreadable(self.ledger_path):
            warnings.append("트랙 기록 못 읽음")
        try:
            listed = self.h("agent", "list")
            # 기본값 없이 읽는다: agents가 없으면 아래 꼴 검사에 걸려 그 바퀴는 판정 · 장부 닫기를 하지 않는다
            agents = listed.get("agents") if isinstance(listed, dict) else None
        except HerdrError:
            return render_board(self._bare_model(now, ["herdr 연결 안 됨"]), width, rows)

        if not isinstance(agents, list) or not all(isinstance(ag, dict) for ag in agents):
            # 꼴이 다른 바퀴는 판정하지 않는다: tick 중간 예외로 구간 표시만 찍히고 알림이 빠지는 일을 막는다
            raise ValueError("agent list 꼴이 다르다")
        opened = open_tracks(ledger)
        conf = conductor_conf()
        prefixes = [os.path.basename(r.rstrip("/")) for r in (conf or {}).get("repos") or []]

        # 트랙 정보: 칸 이름 → 단계, 트랙 → 레포 · 브랜치 · worktree(처음 본 칸의 것)
        phase_of: Dict[str, dict] = {}
        names_of: Dict[str, set] = {}
        info_of: Dict[str, dict] = {}
        for t in opened:
            name, cwd = t.get("name"), t.get("cwd")
            track = str(t.get("track") or name)
            phase_of[name] = track_phase(cwd)
            names_of.setdefault(track, set()).add(name)
            if track not in info_of and isinstance(cwd, str):
                info_of[track] = {"track": track, "short": _short_track(track, prefixes), "repo": self._repo(cwd),
                                  "worktree": os.path.realpath(cwd), "branch": self._branch(cwd)}

        # 장부 현황은 뒤의 스레드가 바꾸므로 한 바퀴에 한 번만 받아, 이름 잇기와 그리기가 같은 값을 본다
        ledger_now = self._ledger.model()
        book = ledger_now if conf is not None else None
        link_keys: Dict[str, Tuple[List[str], str, str]] = {}
        for track in names_of:
            info = info_of.get(track) or {}
            folder, repo = os.path.basename(info.get("worktree") or ""), os.path.basename(info.get("repo") or "")
            branch = info.get("branch") or ""
            link_keys[track] = ([track, _short_track(track, prefixes)], _short_track(folder, [repo] if repo else []),
                                branch[len("feature/"):] if branch.startswith("feature/") else branch)
        ledger_track = link_ledger(link_keys, running_names(book)[0])

        inbox = self._inbox.read(_inbox_dir())
        if not inbox["ok"]:
            warnings.append(f"Inbox 못 읽음({inbox['why']})" if inbox["why"] else "Inbox 없음")
        elif inbox["bad"]:
            warnings.append(f"Inbox {inbox['bad']}줄 못 읽음")
        visible = self._visible(inbox, conf)
        linkable = [p for _, p in visible], [i for i in info_of.values() if i["repo"]]
        links, by_folder = link_threads(*linkable), folder_threads(*linkable)
        # 트랙의 스레드: 이름이나 브랜치로 이어진 것만. 폴더로만 이어진 것은 같은 워크트리를 쓴 앞 작업의 것일 수 있다
        own = {th: track for th, track in links.items() if th not in by_folder}

        # 답 대기: 트랙의 스레드에 열린 질문이 있거나 blocked step이 있는 트랙. 다시 재기: 닫힌 시각 · 풀린 바퀴
        blocked_now = {track for track, names in names_of.items() if any(phase_of[n]["blocked"] for n in names)}
        for track in self._blocked_prev - blocked_now:
            self._unblocked_at[track] = now
        self._blocked_prev = blocked_now
        waiting_tracks = set(blocked_now)
        restart_of: Dict[str, float] = dict(self._unblocked_at)
        asked_tracks: set = set()  # 열린 질문이 있는 트랙. blocked step은 사용자를 기다린다는 근거가 아니라 넣지 않는다
        stopped_tracks: set = set()  # 그 가운데 답이 없으면 못 나가는 질문
        thread_title: Dict[str, Tuple[bool, str]] = {}  # 트랙 → (보관됐나, 스레드 이름). 보관 안 된 첫 스레드
        thread_of: Dict[str, Tuple[float, str]] = {}  # 트랙 → (last_at, 스레드 id) 가장 늦은 스레드
        for _, p in visible:
            for th in p.get("threads") or []:
                track = own.get(str(th.get("id")))
                if track is None:
                    continue
                if th.get("open"):
                    waiting_tracks.add(track)
                    asked_tracks.add(track)
                    if any(oq.get("stopped") for oq in th["open"]):
                        stopped_tracks.add(track)
                th_name = str(th.get("name") or "")
                head = f"{info_of[track]['short']} · "
                th_name = th_name[len(head):] if th_name.startswith(head) else th_name
                if th_name and (track not in thread_title or (thread_title[track][0] and not th.get("archived"))):
                    thread_title[track] = (bool(th.get("archived")), th_name)
                if th.get("closed_at") is not None:
                    restart_of[track] = max(restart_of.get(track, th["closed_at"]), th["closed_at"])
                last = th.get("last_at") or 0
                if track not in thread_of or last > thread_of[track][0]:
                    thread_of[track] = (last, str(th.get("id")))
        waiting = {n for track in waiting_tracks for n in names_of.get(track, set())}
        held, freed = held_tracks(ledger)
        for track, at in freed.items():
            restart_of[track] = max(restart_of.get(track, at), at)
        restarts = {n: at for track, at in restart_of.items() for n in names_of.get(track, set())}
        held_of = {n: held[track] for track in held for n in names_of.get(track, set())}  # 대기 트랙의 칸 → 대기로 적은 시각

        # 지휘 칸은 이 바퀴의 목록에서만 지휘 이름으로 다룬다(herdr 이름은 다시 붙이지 않는다). 부를 때는 칸 id로 부른다
        ws_labels = self._ws_labels()
        found, candidates = find_conductor(agents, self.conductor, {w for w, l in ws_labels.items() if l == SEAT_LABEL},
                                           (conf or {}).get("seat"), {t.get("name") for t in opened})
        target = self.conductor
        if found is not None:
            agents = [dict(ag, name=self.conductor) if ag is found else ag for ag in agents]
            target = found.get("pane_id") or self.conductor
        elif candidates > 1:
            warnings.append(f"지휘 후보 {candidates} · 이름 없음")
        # 후보가 둘 이상이라 못 고르거나 워크스페이스를 못 읽어 못 찾았으면 「없음」이 아니라 「모름」이다
        conductor_unknown = found is None and (candidates > 1 or not ws_labels)

        session = (found or {}).get("agent_session")
        sid = session.get("value") if isinstance(session, dict) else None
        boss_cwd = (found or {}).get("cwd")
        self._boss_log = (os.path.join(_projects_dir(), project_dir(boss_cwd), f"{sid}.jsonl")
                          if isinstance(sid, str) and sid and isinstance(boss_cwd, str) else None)
        # 판정보다 먼저 본다: 앞 바퀴의 글이 들어갔으면 이번 판정이 같은 글을 또 내지 않는다
        settled, unsure = self._settle(now)

        tick = self.board.tick(agents, now, tracks={t.get("name") for t in opened},
                               waiting=waiting | set(held_of), restarts=restarts,
                               track_of={t.get("name"): t.get("track") or t.get("name") for t in opened})
        for title, body in tick.notifications:
            self._notify(title, body, warnings)
        for track in self._worked_again(tick.rows, held_of, names_of):
            _append_jsonl(self.ledger_path, {"kind": "unhold", "track": track, "at": _iso(now), "by": "work"})
            del held[track]

        # 「결정 대기」: 보이는 프로젝트의 사람 몫 Stopped 질문 중 처음 본 것. 첫 바퀴는 울리지 않는다
        for pname, p in visible:
            for th in p.get("threads") or []:
                for oq in th.get("open") or []:
                    if not oq.get("stopped") or oq.get("id") in self._seen_q:
                        continue
                    self._seen_q.add(oq.get("id"))
                    if not self._first_q:
                        self._notify("결정 대기", f"{pname} {th.get('name')}: {oq.get('prompt')}", warnings)
        if inbox["ok"] and conf is not None:  # Inbox와 지휘 설정이 처음 보인 바퀴는 채우기만
            self._first_q = False

        records = settled + list(tick.records)
        if tick.prompt_line and unsure:
            records += self.board.prompt_deferred("prompt unconfirmed", now)
        elif tick.prompt_line:
            # 넣기 전에 지휘 입력 줄을 본다: 초안이 있으면 agent prompt가 초안 뒤에 붙여 Enter까지 보낸다
            try:
                state = input_state(self.h.text("agent", "read", target, "--source", "visible",
                                                "--format", "ansi"))
            except HerdrError:
                state = "unknown"
            if state == "draft":
                warnings.append("지휘 입력 중 · 깨우기 미룸")
                records += self.board.prompt_deferred("conductor typing", now)
            elif state != "empty":
                warnings.append("지휘 입력 줄을 못 읽음")
                records += self.board.prompt_deferred("conductor input unknown", now)
            else:
                entries = self.board.prompt_entries
                recs, code = self._put(target, tick.prompt_line, now,
                                       lambda: self.board.prompt_result(True, "", now, entries))
                records += recs if code is None else self.board.prompt_result(False, code, now)
        for rec in records:
            _append_jsonl(self.wake_path, rec)

        alive = {ag.get("name") for ag in agents}
        for start in opened:
            if start.get("name") not in alive:
                total, last_ts = self._tokens(start)
                try:
                    rec = close_record(start, total or 0, last_ts, now)
                except (KeyError, TypeError, ValueError):
                    warnings.append(f"장부 줄 꼴이 다름({start.get('name')})")
                    continue
                _append_jsonl(self.ledger_path, rec)

        self._gh_poll(conf, now)
        self._ledger.poll(conf, now)
        self._usage.poll(now)
        self._memory.poll(now)
        self._worktrees.poll(conf, now)
        gh = self._gh or {}
        if not tick.prompt_line and not unsure:  # 한 바퀴에 하나만 넣는다: timeout → compact → sync → cleanup. 밀린 것은 다음 바퀴에
            recs: List[dict] = []
            for wake, seen in ((self._wake_compact, self._track_compacts(opened, agents)),
                               (self._wake_sync, gh.get("dotfiles")),
                               (self._wake_cleanup, list(gh.get("candidates") or []))):
                recs += wake(seen, tick.conductor_status, target, now)
                if self._late is not None or any(rec["kind"] == "delivered" for rec in recs):
                    break
            for rec in recs:
                _append_jsonl(self.wake_path, rec)

        starts = [r for r in _json_lines(ledger) if r.get("kind") == "start"]
        latest = {}
        for r in starts:
            latest[r.get("name")] = r
        watched = {t.get("name") for t in opened}
        my_turn: List[dict] = []
        tracks: List[dict] = []

        def title_of(track: str) -> Optional[str]:
            """사람이 읽는 트랙 이름: 할 일 노트 제목 → Inbox 스레드 이름 → None(코드로 보인다)."""
            linked = ledger_track.get(track)
            return ((self._track_notes.title(conf, linked, linked, now) if linked else None)
                    or self._track_notes.title(conf, track, _short_track(track, prefixes), now)
                    or thread_title.get(track, (False, None))[1])

        def topic_of(track: str, at: float) -> Optional[str]:
            """「오늘 한 일」 줄에서 title_of로 못 찾은 트랙의 무슨 일: 장부에서 그 트랙을 연 줄의 글."""
            return ledger_topic(ledger_now, (ledger_track.get(track, track), track, _short_track(track, prefixes)), at)

        shown = [row for row in tick.rows if row["name"] in watched]
        sessions = claude_sessions()
        procs = read_procs()

        def use_of(agent: Optional[dict]) -> Optional[dict]:
            """칸의 Claude 세션이 자식까지 쓰는 CPU와 메모리. 세션이나 프로세스를 못 찾으면 None."""
            return tree_use(int((session_of(agent or {}, sessions) or {}).get("pid") or 0), procs, os.cpu_count())

        agent_of = {ag.get("name"): ag for ag in agents}
        panes = []
        for row in shown:
            start = latest.get(row["name"]) or {}
            track = str(start.get("track") or row["name"])
            if not phase_of.get(row["name"]):
                phase_of[row["name"]] = track_phase(start.get("cwd"))
            panes.append({"track": track, "role": start.get("role"), "state": row["status"],
                          "session": session_status(agent_of.get(row["name"]) or {}, sessions),
                          "asked": track in asked_tracks, "stopped": track in stopped_tracks,
                          "ended": phase_of[row["name"]]["text"] == PHASE_CLOSING
                          and track in ledger_track and track_merged(book, (ledger_track[track],))})
        word_of = {row["name"]: word for row, word in zip(shown, track_words(panes))}
        labels = {ag["pane_id"]: sidebar_label(ws_labels.get(str(ag.get("workspace_id"))),
                                               ag.get("terminal_title_stripped"), ag.get("name"))
                  for ag in agents if isinstance(ag.get("pane_id"), str)}
        # 트랙 줄은 장부에 열린 트랙만. 칸이 뜬 바퀴에 장부 줄이 아직 없으면 다음 바퀴에 보인다
        for row in shown:
            name = row["name"]
            start = latest.get(name) or {}
            cwd = start.get("cwd")
            track = str(start.get("track") or name)
            repo = (info_of.get(track) or {}).get("repo")
            project = os.path.basename(repo.rstrip("/")) if repo else None
            thread = thread_of[track][1] if track in thread_of else None
            if row["status"] == "blocked":
                my_turn.append({"kind": "blocked", "name": name, "minutes": row["minutes"], "project": project,
                             "thread": thread, "track": track})
            tp = phase_of[name]
            phase = tp["text"]
            word = word_of[name]
            side = "승인 창" if word == _BLOCKED_WORD else "" if word in (WORD_WORKING, WORD_IDLE, WORD_ENDED, "?") else screen_word(word)
            if row.get("pane_id"):
                self._report_meta(row["pane_id"], labels.pop(row["pane_id"], None) or sidebar_label(None, None, name),
                                  now, warnings, sidebar_step(phase, row["minutes"]), side)
            tracks.append({
                "name": name,
                "track": track,
                "ledger_track": ledger_track.get(track),
                "role": start.get("role"),
                "project": project,
                "thread": thread,
                "state": row["status"],
                "word": word,
                "title": title_of(track),
                "phase": phase,
                "step": tp["step"],
                "steps": tp["steps"],
                "blocked": tp["blocked"],
                "waiting": name in waiting,  # 답 대기만. 대기는 held에 싣는다
                "held": held.get(track),
                "timed_out": row["timed_out"],
                "asked": track in asked_tracks,
                "minutes": row["minutes"],
                "use": use_of(agent_of.get(name)),
                "worktree": _tilde(cwd) if isinstance(cwd, str) else None,
            })
        for pane, label in labels.items():  # 트랙이 아닌 칸(지휘 · 손으로 연 세션)은 이름만
            self._report_meta(pane, label, now, warnings)
        docs = self._open_docs(conf, now)
        doc_threads = set()
        for d in docs or []:
            # 그 파일이 붙은 스레드. 여럿이면 안 끝난 것, 설계서가 와 있는 것, 늦은 것이 먼저다
            has = [(not thread_done(p, th), bool(th.get("doc")), th.get("last_at") or 0, str(th.get("id")), pname)
                   for pname, p in visible for th in p.get("threads") or []
                   if not th.get("archived") and any(x in (d["path"], d["real"]) for x in th.get("paths") or [])]
            alive_thread, _, _, tid, project = max(has, default=(True, False, 0, None, d["project"]))
            if not alive_thread:  # 붙은 스레드가 모두 끝났다
                continue
            inside = [t for t, i in info_of.items() if _within(d["real"], i["worktree"])]
            track = links.get(tid) or max(inside, key=lambda t: len(info_of[t]["worktree"]), default=None)
            # 대신 붙인 스레드는 끝났어도 센다. 그 설계서의 스레드라는 근거가 없어, 빼면 새로 연 설계서가 사라진다
            tid = tid or thread_of.get(track, (0, None))[1]
            doc_threads.add(tid)
            my_turn.append({"kind": "doc", "since": d["since"], "project": project, "thread": tid, "track": track})
        # 스레드 · 사용자 차례: 보이는 프로젝트에서 트랙의 것이거나 사람 몫(열린 질문 · 설계서 · 머지할 PR)이 있는 스레드
        threads: List[dict] = []
        decisions = 0
        midnight = local_midnight(now)
        merged = [m for m in gh.get("merged") or [] if isinstance(m, dict)]
        merge_turns = list(gh.get("merge_turns") or [])  # 스레드에 붙은 것부터 덜어 낸다
        for pname, p in visible:
            for th in p.get("threads") or []:
                tid = str(th.get("id"))
                track = own.get(tid)
                decisions += sum(1 for at in th.get("picked") or [] if at >= midnight)
                refs = {str(pr.get("ref")).lower() for pr in th.get("pulls") or [] if not pr.get("archived")}
                own_turns = [pr for pr in merge_turns if pr["ref"] in refs]
                merge_turns = [pr for pr in merge_turns if pr["ref"] not in refs]
                if track is None and tid not in doc_threads and not (th.get("open") or th.get("doc") or own_turns):
                    continue
                threads.append({"id": tid, "project": pname, "name": th.get("name"), "track": track,
                                "last_at": th.get("last_at")})
                where = {"project": pname, "thread": tid, "track": track}
                for oq in th.get("open") or []:
                    my_turn.append(dict(where, kind="question", prompt=oq.get("prompt"), since=oq.get("since"),
                                     stopped=bool(oq.get("stopped"))))
                doc = th.get("doc")
                if doc and not thread_done(p, th):
                    my_turn.append(dict(where, kind="doc", name=doc.get("name"), open=doc.get("open", 0)))
                my_turn += [dict(where, kind="merge", ref=pr["ref"], title=pr["title"]) for pr in own_turns]
        my_turn += [{"kind": "merge", "project": pr["repo"], "thread": None, "track": None, "ref": pr["ref"], "title": pr["title"]}
                    for pr in merge_turns]

        conductor_starts = [r for r in starts if r.get("role") == "conductor" and r.get("name") == self.conductor]
        if (isinstance(sid, str) and sid and isinstance(boss_cwd, str)
                and sid not in {r.get("session_id") for r in conductor_starts}):
            # 손으로 다시 연 지휘 세션: up이 쓰는 줄과 같은 꼴로 한 번 적는다
            _ledger_start(self.conductor, None, "conductor", sid, boss_cwd, found.get("pane_id"))
            conductor_starts.append({"session_id": sid, "cwd": boss_cwd})
        today, events, readable = self._conductor_day(conductor_starts, midnight)
        wakes = wake_verdicts(self._wakes_today(now), events, readable)
        cleanup = None
        if conf is not None:
            count = verify_count(conf)
            cleanup = {"worktrees": list(gh.get("candidates") or []), "verify": list(count) if count else None}
        works = {t["track"]: (info_of[t["track"]]["worktree"], t["title"] or topic_of(t["track"], now))
                 for t in tracks if t["track"] in info_of}
        model = {
            "at": now,
            "conductor": ({"name": self.conductor, "state": tick.conductor_status, "use": use_of(found)}
                          if tick.conductor_status is not None else None),
            "conductor_unknown": conductor_unknown,
            "wakes": wakes,
            "output_today": today,
            "warnings": warnings,
            "repo_prefixes": prefixes,
            "projects": prefixes,
            "my_turn": my_turn,
            "tracks": tracks,
            "threads": threads,
            "done_today": {"decisions": decisions,
                           "merges": sum(1 for m in merged if m.get("merged_at", 0) >= midnight)},
            "recent": recent_lines(_json_lines(ledger), merged, prefixes, title_of=title_of, topic_of=topic_of),
            "vault": gh.get("vault") or {"ahead": None},
            "harness": {"unreleased": (gh.get("harness") or {}).get("unreleased"), "installed": harness_installed()},
            "dotfiles": gh.get("dotfiles") or dict(SYNC_UNKNOWN),
            "inbox": {"ok": inbox["ok"], "url": inbox["url"]},
            "docs_ok": docs is not None,
            "merges": {"ok": bool(gh.get("ok") and gh.get("last_ok") is not None and not gh.get("skipped")),
                       "unjudged": gh.get("unjudged") or 0},
            "checklists": pick_checklists(visible, links, by_folder, now) if conf is not None else None,
            "cleanup": cleanup,
            "machine": {"usage": read_usage(now), "cpu": self._cpu.read(), "memory": read_memory()},
            "tab_bar_width": self._tab_bar_width(),
            "gh": {"ok": gh.get("ok", True), "last_ok": gh.get("last_ok"), "skipped": gh.get("skipped") or []},
            "ledger": book,
            "usage": self._usage.model(),
            "memory": self._memory.model(),
            "worktrees": worktree_cell(self._worktrees.model(), conf, self._gh, works),
            "progress": conductor_progress(conf, lambda title: self._notes.mark(conf, title, now),
                                           lambda track: self._track_marks.mark(conf, track)),
        }
        self._write_model(model, warnings)
        return render_board(model, width, rows)


STALE_MSG = "새 코드 못 읽음 · 옛 코드로 도는 중"
_SELF = os.path.abspath(__file__)


def _file_sig(path: str) -> Optional[Tuple[int, int]]:
    try:
        st = os.stat(path)
    except OSError:
        return None
    return st.st_mtime_ns, st.st_size


_SELF_SIG = _file_sig(_SELF)  # 지금 도는 코드의 파일 표식


class SelfReload:
    """오래 켜 두는 프로세스가 자기 파일이 바뀐 것을 보고 새 코드로 다시 뜨게 한다."""

    def __init__(self):
        self._prev = _SELF_SIG  # 지난번에 본 표식
        self._tried: Optional[tuple] = None  # 마지막으로 시험한 표식
        self._state = "same"

    def check(self) -> str:
        """"same" · "reload"(새 코드가 돈다) · "broken"(새 코드가 안 돌거나 파일이 없다)."""
        sig = _file_sig(_SELF)
        settled = sig == self._prev  # 두 번 이어 같아야 쓰는 도중이 아니다
        self._prev = sig
        if sig == _SELF_SIG:
            self._tried, self._state = None, "same"
        elif settled and sig is None:
            self._state = "broken"
        elif settled and sig != self._tried:
            ok = self._trial()
            if _file_sig(_SELF) == sig:  # 시험하는 사이 또 바뀌었으면 다음에 다시 본다
                self._tried, self._state = sig, "reload" if ok else "broken"
        return self._state

    @staticmethod
    def _trial() -> bool:
        try:
            # 보는 칸은 raw 터미널이라 stdin을 물려주지 않는다
            cp = subprocess.run([sys.executable, _SELF, *sys.argv[1:], "--help"], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, errors="replace", timeout=10)
        except (subprocess.TimeoutExpired, OSError):
            return False
        return cp.returncode == 0 and "usage" in cp.stdout

    def restart(self) -> None:
        """새 코드로 바꿔 뜬다. 터미널을 되돌린 뒤에만 부른다. 실패하면 돌아오고 broken으로 남는다."""
        try:
            os.execv(sys.executable, [sys.executable, _SELF, *sys.argv[1:]])
        except OSError:
            self._state = "broken"


def cmd_board(h: Herdr, a) -> int:
    loop = BoardLoop(h, a.conductor, a.timeout_min, a.gh_interval)
    fresh = SelfReload()
    while True:
        rc = _board_run(loop, fresh, a)
        if rc is not None:
            return rc
        fresh.restart()


def _board_size() -> Tuple[int, int]:
    """상태판을 그릴 (폭, 높이). 마지막 칸에 닿으면 접히는 터미널이 있어 한 칸 남긴다."""
    size = shutil.get_terminal_size((81, 24))
    return max(20, size.columns - 1), max(3, size.lines)


def _board_turn(loop: BoardLoop, fresh: SelfReload) -> Optional[Tuple[List[Row], Tuple[int, int]]]:
    """한 바퀴 → (줄들, 그릴 크기). 새 코드로 다시 떠야 하면 None. 화면에는 쓰지 않는다."""
    state = fresh.check()
    if state == "reload":
        return None
    loop.stale = state == "broken"
    size = _board_size()
    return loop.once(time.time(), *size), size


class _BoardTerm:
    """상태판의 터미널 설정. 입력이 터미널일 때만 마우스와 포커스 신호를 받는다."""

    def __init__(self, fout: int):
        self.fout = fout
        self.fin: Optional[int] = None  # 읽을 입력. 터미널이 아니거나 닫혔으면 None
        self._old: Optional[list] = None  # 되돌릴 설정
        self._mouse = False
        try:
            fin = sys.stdin.fileno()
            self.fin = fin if os.isatty(fin) else None
        except (AttributeError, ValueError, OSError):  # 표준 입력 없이 떴다
            pass

    def enter(self) -> None:
        """대체 화면으로 바꾼다: 바퀴마다 그린 묶음이 지난 기록에 쌓이지 않게 한다. 마우스는 mouse()가 켠다."""
        import termios

        focus = b""
        if self.fin is not None:
            self._old = termios.tcgetattr(self.fin)
            mode = termios.tcgetattr(self.fin)
            mode[3] &= ~(termios.ICANON | termios.ECHO)  # ISIG는 남긴다. Ctrl-C와 Ctrl-Z가 신호로 온다
            mode[6][termios.VMIN], mode[6][termios.VTIME] = 1, 0
            termios.tcsetattr(self.fin, termios.TCSANOW, mode)
            focus = b"\x1b[?1004h"
        _write_all(self.fout, b"\x1b[?1049h\x1b[?25l" + focus)

    def mouse(self, on: bool) -> None:
        """마우스 받기를 켜고 끈다. 이미 그러면 쓰지 않는다."""
        if self.fin is not None and on != self._mouse:
            _write_all(self.fout, b"\x1b[?1003h\x1b[?1006h" if on else b"\x1b[?1003l\x1b[?1006l")
            self._mouse = on

    def read(self) -> bytes:
        """온 입력. 닫혔거나 못 읽으면 그 뒤로 입력을 보지 않는다."""
        try:
            data = os.read(self.fin, 4096)
        except OSError:
            data = b""
        if not data:
            self.mouse(False)
            self.fin = None
        return data

    def leave(self) -> None:
        """터미널을 되돌린다. 하나가 실패해도 나머지를 한다."""
        import termios

        off = b"\x1b[?1003l\x1b[?1006l\x1b[?1004l" if self._old is not None else b""
        self._mouse = False
        try:
            _write_all(self.fout, off + b"\x1b[0m\x1b[?25h\x1b[?1049l")
        except OSError:
            pass
        if self._old is None:
            return
        fin, old, self._old = sys.stdin.fileno(), self._old, None
        time.sleep(0.05)  # 끄기 전에 떠난 신호가 다 온 뒤에 버린다. 남으면 셸에 글자로 찍힌다
        for restore in (lambda: termios.tcflush(fin, termios.TCIFLUSH),
                        lambda: termios.tcsetattr(fin, termios.TCSANOW, old)):
            try:
                restore()
            except (termios.error, OSError):
                pass


class _BoardScreen:
    """화면에 그린 줄들과 이름을 보인 칸."""

    def __init__(self, fout: int):
        self.fout = fout
        self.rows: List[Row] = []
        self.size = (0, 0)  # 그린 (폭, 높이)
        self._at: Optional[Tuple[int, int]] = None  # 이름을 보인 (줄, 몇째 작업)

    def draw(self, rows: List[Row], size: Tuple[int, int], spot: Optional[Tuple[int, int]]) -> None:
        """화면을 다 그린다. spot은 마우스가 있는 (줄, 열)."""
        self.rows, self.size = rows, size
        self._at = self._aim(spot) if _board_size() == size else None
        lines = [self._text(i) for i in range(1, len(rows) + 1)]
        _write_all(self.fout, board_frame(lines, size[1]).encode("utf-8", "replace"))

    def point(self, spot: Optional[Tuple[int, int]]) -> None:
        """마우스 때문에 바뀐 줄만 다시 쓴다. 칸의 크기가 그린 때와 다르면 줄의 자리를 몰라 다음에 다 그릴 때까지 둔다."""
        at = self._aim(spot)
        if at == self._at or _board_size() != self.size:
            return
        touched = {x[0] for x in (self._at, at) if x}
        self._at = at
        _write_all(self.fout, "".join(_line_frame(i, self._text(i)) for i in sorted(touched)).encode("utf-8", "replace"))

    def _aim(self, spot: Optional[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
        if spot is None or not 1 <= spot[0] <= len(self.rows):
            return None
        on = _band_at(self.rows[spot[0] - 1].tasks, spot[1])
        return None if on is None else (spot[0], on)

    def _text(self, row: int) -> str:
        r = self.rows[row - 1]
        return _hover_line(r.tasks, self._at[1], self.size[0]) if self._at and self._at[0] == row else r.text


def _board_run(loop: BoardLoop, fresh: SelfReload, a) -> Optional[int]:
    """상태판을 돌린다. 돌려줌: 종료 코드, 새 코드로 다시 떠야 하면 None(터미널은 되돌린 뒤다).
    한 바퀴는 뒤 스레드가 돌고, 입력 읽기와 화면 쓰기는 여기서만 한다. 바퀴가 도는 동안에도 마우스에 답한다."""
    import select

    fout = sys.stdout.fileno()
    term, screen, hover = _BoardTerm(fout), _BoardScreen(fout), Hover()
    done: List[tuple] = []  # 뒤 스레드가 끝낸 바퀴: (_board_turn의 결과, 예외)
    turn: Optional[threading.Thread] = None
    # 신호 처리는 적기만 한다. 예외를 내면 켜는 도중이나 되돌리는 도중에 끊겨 마우스가 켜진 채 남을 수 있다
    caught: set = set()
    before: Dict[int, Any] = {}
    wake_r, wake_w = os.pipe()  # 바퀴가 끝났거나 신호가 왔다
    os.set_blocking(wake_r, False)
    os.set_blocking(wake_w, False)

    def run_turn() -> None:
        try:
            done.append((_board_turn(loop, fresh), None))
        except BaseException as e:  # noqa: BLE001 — 앞 스레드가 터미널을 되돌린 뒤 다시 낸다
            done.append((None, e))
        try:
            os.write(wake_w, b".")
        except BlockingIOError:  # 꽉 찼으면 앞 스레드는 이미 깬다
            pass

    def on_signal(signum, frame) -> None:
        caught.add(signum)

    rc: Optional[int] = None
    wakeup = signal.set_wakeup_fd(wake_w, warn_on_full_buffer=False)
    try:
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGQUIT, signal.SIGTSTP):
            if signal.getsignal(sig) not in (signal.SIG_IGN, None):
                before[sig] = signal.signal(sig, on_signal)
        term.enter()
        next_at = time.monotonic()
        while True:
            if caught - {signal.SIGTSTP}:
                rc = 0
                break
            if caught:
                caught.discard(signal.SIGTSTP)
                term.leave()
                signal.signal(signal.SIGTSTP, signal.SIG_DFL)
                signal.pthread_kill(threading.get_ident(), signal.SIGTSTP)  # 여기서 멈추고, 이어서 돌면 다음 줄로 간다
                signal.signal(signal.SIGTSTP, on_signal)
                term.enter()
                screen.draw(screen.rows, screen.size, None)
            if done:
                turn.join()
                turn = None
                result, error = done.pop()
                if error is not None:
                    raise error
                if result is None:
                    break
                screen.draw(*result, hover.spot(time.monotonic()))
                next_at = time.monotonic() + a.interval
            now = time.monotonic()
            if turn is None and now >= next_at:
                turn = threading.Thread(target=run_turn, daemon=True)  # 끝낼 때 도는 바퀴를 기다리지 않는다
                turn.start()
            screen.point(hover.spot(now))
            term.mouse(hover.listening(now))
            times = [t for t in (hover.wake_at(now), next_at if turn is None else None) if t is not None]
            ready, _, _ = select.select([wake_r] + ([term.fin] if term.fin is not None else []), [], [],
                                        max(0.0, min(times) - now) if times else None)
            if wake_r in ready:
                os.read(wake_r, 4096)
            if term.fin in ready:
                hover.feed(term.read(), time.monotonic())
    except KeyboardInterrupt:  # 신호 처리를 바꾸기 전에 온 Ctrl-C
        rc = 0
    finally:
        term.leave()
        for sig, handler in before.items():
            signal.signal(sig, handler)
        signal.set_wakeup_fd(wakeup)
        if turn is None:  # 도는 바퀴가 있으면 그 스레드가 아직 쓴다
            os.close(wake_r)
            os.close(wake_w)
    return 0 if caught - {signal.SIGTSTP} else rc  # 다시 뜨려고 되돌리는 사이에 온 신호도 끝낸다


# ---- 지휘 설정 · 머지된 worktree 찾기 · 검사 수 (셸, 아무것도 지우지 않는다) ----

SCAN_TIMEOUT_S = 10


def conductor_conf() -> Optional[dict]:
    """지휘 설정 → {"seat": 실제 경로, "repos": [실제 경로 …], "vault": 실제 경로 | None, "todos": 폴더 패턴 | None}.
    없거나 깨졌으면 None. todos는 vault 아래 할 일 노트 폴더(기본 `**` = 전체). 절대 경로나 `..`가 든 패턴은 안 쓴다(None)."""
    path = os.environ.get("SEAT_CONDUCTOR_CONF") or os.path.expanduser("~/.claude/conductor.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("repos"), list):
        return None

    def real(p) -> str:
        return os.path.realpath(os.path.expanduser(str(p)))

    seat_dir = data.get("seat")
    brain = data.get("secondBrain")
    vault = brain.get("path") if isinstance(brain, dict) else None
    todos = brain.get("todos") if isinstance(brain, dict) else None
    if not isinstance(todos, str) or not todos:
        todos = "**"
    elif os.path.isabs(todos) or ".." in todos.split("/"):
        todos = None
    return {"seat": real(seat_dir) if seat_dir else None,
            "repos": [real(r) for r in data["repos"] if isinstance(r, str) and r],
            "vault": real(vault) if isinstance(vault, str) and vault else None,
            "todos": todos}


NOTE_RETRY_S = 30  # 못 찾은 노트 제목은 이 간격으로만 다시 찾는다(바퀴마다 폴더 전체를 훑지 않게)


class TodoNotes:
    """할 일 노트 제목 → 표식. 찾은 경로를 기억하고 바퀴마다 파일 표식만 본다."""

    def __init__(self):
        self._where: Optional[tuple] = None  # (vault, todos). 설정이 바뀌면 기억을 버린다
        self._paths: Dict[str, str] = {}
        self._missed: Dict[str, float] = {}  # 못 찾은 제목 → 찾은 시각
        self._marks: Dict[str, Tuple[tuple, Optional[str]]] = {}  # 경로 → (파일 표식, 상태 표식)

    def mark(self, conf: Optional[dict], title: str, now: float) -> Optional[str]:
        """표식. 노트가 없음 · 같은 제목이 둘 이상 · 못 읽음 · 모르는 status면 None."""
        try:
            return self._mark((conf or {}).get("vault"), (conf or {}).get("todos"), title, now)
        except Exception:  # noqa: BLE001 — 노트 하나 때문에 진행 줄 전체가 사라지지 않게
            return None

    def _mark(self, vault, todos, title: str, now: float) -> Optional[str]:
        if not vault or not todos or not title:
            return None
        if self._where != (vault, todos):
            self.__init__()
            self._where = (vault, todos)
        path = self._paths.get(title)
        sig = _file_sig(path) if path else None
        if sig is None:  # 처음 보거나 사라졌다
            self._paths.pop(title, None)
            if title in self._missed and now - self._missed[title] < NOTE_RETRY_S:
                return None
            hits = {os.path.realpath(p) for p in glob.glob(
                os.path.join(glob.escape(vault), todos, glob.escape(title) + ".md"), recursive=True)}
            path = hits.pop() if len(hits) == 1 else None
            sig = _file_sig(path) if path else None
            if sig is None:
                self._missed[title] = now
                return None
            self._missed.pop(title, None)
            self._paths[title] = path
        known = self._marks.get(path)
        if known is None or known[0] != sig:
            with open(path, encoding="utf-8-sig", errors="replace") as f:
                known = self._marks[path] = (sig, note_mark(f.read()))
        return known[1]


class TrackMarks:
    """지휘 장부의 트랙 이름 → 표식. 바퀴마다 파일 표식만 보고, 바뀌었을 때만 다시 읽는다."""

    def __init__(self):
        self._known: Optional[tuple] = None  # (경로, 파일 표식, track_marks 결과)

    def _read(self, conf: Optional[dict]) -> Optional[tuple]:
        """track_marks 결과. 지휘 자리나 장부가 없음 · 못 읽음이면 None."""
        try:
            path = os.path.join(conf["seat"], "ledger.jsonl") if conf and conf.get("seat") else None
            sig = _file_sig(path) if path else None
            if sig is None:
                return None
            if self._known is None or self._known[:2] != (path, sig):
                with open(path, encoding="utf-8-sig", errors="replace") as f:
                    self._known = (path, sig, track_marks(f.read()))
            return self._known[2]
        except Exception:  # noqa: BLE001 — 장부 하나 때문에 진행 줄 전체가 사라지지 않게
            return None

    def mark(self, conf: Optional[dict], track: str) -> Optional[str]:
        """표식. 장부를 못 읽음 · 못 읽은 줄이 있는데 이름이 없음이면 None."""
        got = self._read(conf)
        return got[0].get(track, None if got[1] else "⬜") if got else None


_NOTE_TASK_RE = re.compile(r"^harness_task:[ \t]*[\"']?([^\s\"'#]+)[\"']?[ \t]*(?:#.*)?$", re.M)
_SF_DATALESS = 0x40000000  # macOS: 내용이 iCloud에만 있는 파일. 열면 내려받느라 바퀴가 멈춘다


def note_task(text: str) -> Optional[str]:
    """노트 머리(--- 사이)의 harness_task 값. 없거나 비었으면 None."""
    if not text.startswith("---"):
        return None
    m = _NOTE_TASK_RE.search(text.split("\n---", 1)[0])
    return m.group(1) if m else None


class TrackNotes:
    """할 일 노트 폴더 → 트랙 이름. harness_task가 그 트랙(짧은 이름이나 전체 이름)인 노트의 제목."""

    def __init__(self):
        self._at: Optional[float] = None
        self._where: Optional[tuple] = None
        self._seen: Dict[str, Tuple[Tuple[int, int], Optional[str]]] = {}  # 경로 → (파일 표식, harness_task)
        self._titles: Dict[str, Optional[str]] = {}  # harness_task → 제목(노트가 둘 이상이면 None)

    def title(self, conf: Optional[dict], track: str, short: str, now: float) -> Optional[str]:
        where = ((conf or {}).get("vault"), (conf or {}).get("todos"))
        if where != self._where or self._at is None or now - self._at >= NOTE_RETRY_S:
            self._where, self._at = where, now
            try:
                self._scan(*where)
            except Exception:  # noqa: BLE001 — 이름은 덤이다. 못 읽으면 다음 출처나 코드로 보인다
                self._titles = {}
        return self._titles.get(short) or self._titles.get(track)

    def _scan(self, vault, todos) -> None:
        seen: Dict[str, Tuple[Tuple[int, int], Optional[str]]] = {}
        titles: Dict[str, Optional[str]] = {}
        paths = glob.glob(os.path.join(glob.escape(vault), todos, "*.md"), recursive=True) if vault and todos else []
        for path in sorted({os.path.realpath(p) for p in paths}):
            try:
                st = os.stat(path)
                sig = (st.st_mtime_ns, st.st_size)
                known = self._seen.get(path)
                if known is None or known[0] != sig:
                    if getattr(st, "st_flags", 0) & _SF_DATALESS:
                        continue
                    with open(path, encoding="utf-8-sig", errors="replace") as f:
                        known = (sig, note_task(f.read(4096)))
            except OSError:
                continue
            seen[path] = known
            if known[1]:
                titles[known[1]] = None if known[1] in titles else os.path.basename(path)[:-3]
        self._seen, self._titles = seen, titles


def claude_sessions() -> List[dict]:
    """Claude가 세션마다 남기는 상태 파일(~/.claude/sessions/*.json) 가운데 살아 있는 것. 못 읽는 파일은 뺀다."""
    root = os.environ.get("SEAT_CLAUDE_SESSIONS") or os.path.expanduser("~/.claude/sessions")
    out = []
    for path in glob.glob(os.path.join(glob.escape(root), "*.json")):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            pid = int(data["pid"])
        except (OSError, ValueError, TypeError, KeyError):
            continue
        try:
            os.kill(pid, 0)  # 신호 0: 살아 있는지만 본다
        except PermissionError:
            pass  # 프로세스는 있다
        except (OSError, OverflowError):
            continue
        out.append(data)
    return out


def session_of(agent: dict, sessions: List[dict]) -> Optional[dict]:
    """herdr 칸 → 그 Claude 세션의 상태 파일 값. 세션 id로, 없으면 이름과 폴더가 같은 하나로. 못 찾으면 None."""
    ref = agent.get("agent_session")
    sid = ref.get("value") if isinstance(ref, dict) else None
    hits = [x for x in sessions if sid and x.get("sessionId") == sid]
    if not hits:
        title = agent.get("terminal_title_stripped")
        hits = [x for x in sessions if title and x.get("name") == title and x.get("cwd") == agent.get("cwd")]
    return hits[0] if len(hits) == 1 else None


def session_status(agent: dict, sessions: List[dict]) -> Optional[str]:
    """herdr 칸 → 그 Claude 세션 상태(busy · shell · idle …). 못 찾으면 None."""
    status = (session_of(agent, sessions) or {}).get("status")
    return status if isinstance(status, str) else None


def read_procs() -> Dict[int, Tuple[int, float, int]]:
    """도는 프로세스 전부: pid → (부모 pid, %cpu, 메모리 바이트). 못 읽으면 빈 사전."""
    out = {}
    for line in (_run(["/bin/ps", "-axo", "pid=,ppid=,%cpu=,rss="]) or "").splitlines():
        try:
            pid, ppid, cpu, rss = line.split()
            out[int(pid)] = (int(ppid), float(cpu.replace(",", ".")), int(rss) * 1024)
        except ValueError:
            continue
    return out


def tree_use(pid, procs: Dict[int, Tuple[int, float, int]], cores: Optional[int]) -> Optional[dict]:
    """pid와 그 아래 프로세스를 모두 더한 {cpu: 맥 전체에 견준 %, mem: 바이트}. 그 pid가 없으면 None."""
    if pid not in procs or not cores:
        return None
    kids: Dict[int, List[int]] = {}
    for p, (parent, _, _) in procs.items():
        kids.setdefault(parent, []).append(p)
    seen, todo = set(), [pid]
    while todo:
        p = todo.pop()
        if p not in seen:
            seen.add(p)
            todo += kids.get(p, [])
    return {"cpu": sum(procs[p][1] for p in seen) / cores, "mem": sum(procs[p][2] for p in seen)}


def read_usage(now: float) -> dict:
    """상태 줄 도구(ccstatusline)가 남긴 사용량 파일 → {week, five, week_end, at}. 초기화 시각이 지난 값은 None(모름).
    읽기만 하고 사용량을 새로 묻지 않는다. week_end는 주간 한도가 새로 시작하는 시각, at은 파일이 바뀐 시각."""
    path = os.environ.get("SEAT_USAGE_FILE") or os.path.expanduser("~/.cache/ccstatusline/usage.json")
    out: dict = {"week": None, "five": None, "week_end": None, "at": None}
    try:
        at = os.path.getmtime(path)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return out
    if not isinstance(data, dict):
        return out
    out["at"] = at
    for key, field_, reset in (("week", "weeklyUsage", "weeklyResetAt"), ("five", "sessionUsage", "sessionResetAt")):
        end = _utc_epoch(data.get(reset))
        if _num(data.get(field_)) and end is not None and now < end:
            out[key] = data[field_]
            if key == "week":
                out["week_end"] = end
    return out


_VM_PAGE_RE = re.compile(r"page size of (\d+) bytes")
_SWAP_USED_RE = re.compile(r"used = ([\d.]+)M")


def read_memory() -> dict:
    """맥 전체 메모리 {used, total}(바이트) · 스왑 쓴 양(MB) · 맥이 매긴 압박 단계(1 보통 · 2 경고 · 4 위험). 못 읽은 값은 None.
    used = 앱 메모리(익명 - 비울 수 있는 것) + 고정 + 압축. 파일 캐시는 넣지 않는다(넣으면 늘 꽉 찬 것으로 보인다)."""
    vm = _run(["/usr/bin/vm_stat"]) or ""
    page = _VM_PAGE_RE.search(vm)
    pages = [re.search(rf"^{name}:\s+(\d+)\.", vm, re.M) for name in
             ("Anonymous pages", "Pages wired down", "Pages occupied by compressor", "Pages purgeable")]
    used = None
    if page and all(pages):
        anon, wired, packed, purgeable = (int(m.group(1)) for m in pages)
        used = (anon - purgeable + wired + packed) * int(page.group(1))
    size, _, swap_line = (_run(["/usr/sbin/sysctl", "-n", "hw.memsize", "vm.swapusage"]) or "").partition("\n")
    swap = _SWAP_USED_RE.search(swap_line)
    level = (_run(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"]) or "").strip()
    return {"used": used, "total": int(size) if size.isdigit() else None,
            "swap_mb": float(swap.group(1)) if swap else None, "pressure": int(level) if level.isdigit() else None}


class CpuMeter:
    """맥 전체 CPU %. 커널의 누적 틱을 앞 바퀴와 뺀다. 첫 바퀴는 뺄 값이 없어 None."""

    def __init__(self):
        self._prev: Optional[List[int]] = None
        try:
            self._lib = ctypes.CDLL("/usr/lib/libSystem.dylib")
            self._lib.mach_host_self.restype = ctypes.c_uint32
            self._host = self._lib.mach_host_self()  # 부를 때마다 포트 참조가 늘어 한 번만 부른다
        except (OSError, AttributeError):
            self._lib = None

    def _ticks(self) -> Optional[List[int]]:
        """[사용자, 시스템, 쉼, nice] 누적 틱."""
        if self._lib is None:
            return None
        got, count = (ctypes.c_uint32 * 4)(), ctypes.c_uint32(4)
        rc = self._lib.host_statistics(ctypes.c_uint32(self._host), 3, got, ctypes.byref(count))  # 3 = HOST_CPU_LOAD_INFO
        return list(got) if rc == 0 else None

    def read(self) -> Optional[float]:
        prev, self._prev = self._prev, self._ticks()
        if prev is None or self._prev is None:
            return None
        user, system, idle, nice = ((b - a) % 2**32 for a, b in zip(prev, self._prev))  # 32비트에서 돌아 넘어간다
        total = user + system + idle + nice
        return 100 * (total - idle) / total if total else None


def conductor_progress(conf: Optional[dict], note_status, track_status=None) -> Optional[dict]:
    """지휘 자리 docs/order.md → parse_progress 결과. 파일이나 지휘 자리가 없으면 None, 못 읽으면 {"why": 이유}."""
    seat_dir = (conf or {}).get("seat")
    if not seat_dir:
        return None
    try:
        with open(os.path.join(seat_dir, "docs", "order.md"), encoding="utf-8", errors="replace") as f:
            return parse_progress(f.read(), note_status, track_status)
    except FileNotFoundError:
        return None
    except Exception:  # noqa: BLE001 — 순서 파일 하나 때문에 상태판 바퀴가 오류로 끝나지 않게
        return {"why": "못 읽음"}


def _run(args: List[str], cwd: Optional[str] = None) -> Optional[str]:
    """바깥 명령 출력. 실행 파일 없음 · 시간 초과 · 종료 0 아님이면 None."""
    try:
        # 못 읽는 바이트는 바꿈 글자로: ps 줄 하나 때문에 바퀴가 오류로 끝나지 않게
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=SCAN_TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


class _GhFailed(Exception):
    pass


def _gh_json(args: List[str], cwd: str) -> list:
    out = _run(["gh", *args], cwd)
    if out is None:
        raise _GhFailed(" ".join(args))
    try:
        data = json.loads(out)
    except ValueError:
        raise _GhFailed(" ".join(args))
    if not isinstance(data, list):
        raise _GhFailed(" ".join(args))
    return data


def _worktree_clean(path: str) -> bool:
    """바뀐 파일(추적 안 된 것 포함)이 없으면 참. --no-optional-locks: 트랙의 git commit과 index.lock을 다투지 않는다."""
    status = _run(["git", "--no-optional-locks", "-C", path, "status", "--porcelain"])
    return status is not None and not status.strip()


def branch_phase_names(path: str) -> Optional[set]:
    """origin 기본 브랜치에서 갈라진 뒤 이 브랜치가 바꾼 phases/*/index.json의 phase 이름(커밋 · 작업 중 · 추적 안 된 것).
    git이 하나라도 실패하면 None. --no-optional-locks: 트랙의 git commit과 index.lock을 다투지 않는다."""
    git = ["git", "--no-optional-locks", "-C", path]
    base = _run(git + ["merge-base", "HEAD", "origin/HEAD"])
    if base is None or not base.strip():
        return None
    # -z: core.quotePath면 비ASCII 경로가 따옴표 · 8진수로 나와 이름 비교가 빗나간다(안 끝난 phase를 빠뜨림)
    changed = _run(git + ["diff", "-z", "--name-only", base.strip(), "--", "phases"])
    untracked = _run(git + ["ls-files", "-z", "--others", "--exclude-standard", "--", "phases"])
    if changed is None or untracked is None:
        return None
    names = set()
    for line in (changed + untracked).split("\0"):
        parts = line.split("/")
        if len(parts) == 3 and parts[0] == "phases" and parts[2] == "index.json":
            names.add(parts[1])
    return names


def phase_index_paths(path: str) -> List[str]:
    """정리 판정이 볼 phases/*/index.json. 이 브랜치가 바꾼 phase만 본다(사용자 결정 2026-12-05).
    바뀐 phase가 없거나 · git이 실패하거나 · 걸러서 남는 파일이 없으면 전부(옛 phase까지 보아 「안 끝남」 쪽으로)."""
    paths = glob.glob(os.path.join(glob.escape(path), "phases", "*", "index.json"))
    names = branch_phase_names(path)
    mine = [p for p in paths if os.path.basename(os.path.dirname(p)) in names] if names else []
    return mine or paths


def _phases_done(path: str) -> bool:
    """이 브랜치의 phase(phase_index_paths)가 다 끝났으면 참. 없으면 참, 못 읽으면 거짓."""
    for p in phase_index_paths(path):
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                ph = parse_phase(f.read())
        except OSError:
            return False
        if ph is None or not ph["complete"]:
            return False
    return True


def _phases_removed(path: str) -> bool:
    """이 브랜치의 커밋에서 생긴 phases/*/index.json이 지금 HEAD에 없으면 참(마무리 때 지운 묶음, ADR-074).
    기준 브랜치에 있던 묶음을 지우기만 했으면 거짓. git이 실패하면 거짓."""
    git = ["git", "--no-optional-locks", "-C", path]
    base = _run(git + ["merge-base", "HEAD", "origin/HEAD"])
    if base is None or not base.strip():
        return False
    added = _run(git + ["log", "-z", "--format=", "--name-only", "--no-renames", "--diff-filter=A",
                        f"{base.strip()}..HEAD", "--", "phases"])
    now = _run(git + ["ls-tree", "-r", "-z", "--name-only", "--full-tree", "HEAD", "--", "phases"])
    if added is None or now is None:
        return False
    gone = set(added.split("\0")) - set(now.split("\0"))
    return any(re.fullmatch(r"phases/[^/]+/index\.json", p) for p in gone)


def track_phase(cwd) -> dict:
    """트랙 줄 단계: 그 브랜치가 바꾼 phase만 본다(다른 phase를 보이지 않는다).
    바뀐 phase가 없으면 「설계 중」, git이 실패하거나 하나도 못 읽으면 「단계 ?」.
    볼 파일이 없고 이 브랜치가 만든 묶음을 지운 뒤면 「마무리」."""
    out = {"text": "-", "step": "", "steps": [], "blocked": []}
    if not isinstance(cwd, str):
        return out
    names = branch_phase_names(cwd)
    if names is None:
        return dict(out, text="단계 ?")
    if not any(os.path.lexists(os.path.join(cwd, "phases", n, "index.json")) for n in names) and _phases_removed(cwd):
        return dict(out, text=PHASE_CLOSING)
    if not names:
        return dict(out, text="설계 중")
    entries = []
    blocked: List[str] = []
    for name in sorted(names):
        path = os.path.join(cwd, "phases", name, "index.json")
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            entries.append((os.path.getmtime(path), text))
        except OSError:
            continue
        blocked += phase_blocked(text)
    if not entries:
        return dict(out, text="단계 ?")
    p = pick_phase(entries)
    return {"text": phase_text(entries), "step": p["current"] if p else "", "steps": p["steps"] if p else [],
            "blocked": blocked}


# PR 본문의 판정 줄. 글자의 정본은 plugins/claude-harness/skills/pr-write/references/body-template.md의 「Risk Score」 절이다.
# 틀의 글자가 바뀌면 여기도 고친다. 안 고치면 열린 PR이 모두 「판정이 없는 PR」이 된다
_VERDICT_RE = re.compile(r"^\*\*리뷰 심각도\*\*:[ \t]*(.*?)[ \t]*·[ \t]*\*\*자동 머지 조건\*\*:[ \t]*(미충족|충족)", re.M)


def merge_turn(pr: dict) -> Optional[bool]:
    """열린 PR(gh pr list의 한 줄) → 사용자가 머지를 정할 차례인가. 본문에 판정 줄이 없어 모르면 None.
    본문의 판정으로 어림한다: 자동 머지 조건이 「미충족」이고 새 세션 리뷰가 끝났다. 봇과 초안은 아니다.
    본문은 「충족」인데 머지 가드가 막는 PR은 세지 않는다."""
    if pr.get("isDraft") or (pr.get("author") or {}).get("is_bot"):
        return False
    m = _VERDICT_RE.search(str(pr.get("body") or ""))
    return None if m is None else m.group(2) == "미충족" and not m.group(1).startswith("미실행")


def gh_scan(conf: dict, prev: Optional[dict], now: float) -> dict:
    """지울 worktree 후보 · 머지 목록 · 사용자가 머지를 정할 PR · 하네스 릴리스 · 설정 자동 받기 · 볼트.
    gh가 하나라도 실패하면 이전 값을 그대로 두고 ok=False. 하네스 커밋 조회만 실패하면 그 칸만 None,
    받는 폴더의 커밋 조회만 실패하면 그 칸만 이전 값이다. skipped는 git이 실패해 못 본 레포 이름."""
    candidates: List[dict] = []
    skipped: List[str] = []
    merged_all: List[dict] = []
    merged_heads: List[str] = []
    turns: Dict[str, dict] = {}  # PR 이름(소문자) → 사용자가 머지를 정할 PR. 한 레포의 폴더가 둘이어도 한 번만 센다
    unjudged = set()  # 본문에 판정 줄이 없는 열린 PR
    harness: Dict[str, Optional[int]] = {"unreleased": None}
    try:
        for repo in conf.get("repos") or []:
            porcelain = _run(["git", "-C", repo, "worktree", "list", "--porcelain"])
            name = os.path.basename(repo.rstrip("/"))
            if porcelain is None:
                skipped.append(name)  # git이 실패한 레포만 건너뛴다
                continue
            for pr in _gh_json(["pr", "list", "--state", "merged", "--limit", "10", "--json", "number,title,mergedAt"],
                               repo):
                at = _utc_epoch(pr.get("mergedAt")) if isinstance(pr, dict) else None
                if at is not None:
                    merged_all.append({"repo": name, "number": pr.get("number"), "title": pr.get("title"),
                                       "merged_at": at})
            for pr in _gh_json(["pr", "list", "--state", "open", "--limit", "100", "--json",
                                "url,title,isDraft,author,body"], repo):
                ref = str(pr.get("url")).split("://")[-1].replace("/pull/", "#").lower()  # Inbox가 적는 꼴
                turn = merge_turn(pr)
                if turn:
                    turns[ref] = {"repo": name, "ref": ref, "title": pr.get("title")}
                elif turn is None:
                    unjudged.add(ref)
            if name == "claude-harness":
                release = _commit_shas(["api", "repos/{owner}/{repo}/commits?path=plugins/claude-harness/"
                                               ".claude-plugin/plugin.json&per_page=1"], repo)
                # 플러그인을 바꾼 커밋만 센다. dotfiles/ · kits/만 바꾼 것은 릴리스를 기다리지 않는다
                commits = _commit_shas(["api", "repos/{owner}/{repo}/commits?path=plugins&per_page=100"], repo)
                if release and commits and release[0] in commits:
                    harness = {"unreleased": commits.index(release[0])}
            worktrees = parse_worktrees(porcelain)
            for w in worktrees:
                w["path"] = os.path.realpath(w["path"])
            upstream: Dict[str, str] = {}
            refs = _run(["git", "-C", repo, "for-each-ref", "--format=%(refname:lstrip=2)%09%(upstream)", "refs/heads"])
            for line in (refs or "").splitlines():
                local, _, up = line.partition("\t")
                upstream[local] = up
            main_branch = next((w["branch"] for w in worktrees if w["main"]), None)
            merged: Dict[str, str] = {}
            dirty = set()
            unfinished = set()
            for w in worktrees:
                if w["main"] or not w["branch"]:
                    continue
                head = head_branch(w["branch"], upstream.get(w["branch"]))
                if head == main_branch:  # branch.autoSetupMerge면 origin/main에서 딴 브랜치의 upstream이 main이다
                    head = w["branch"]
                got = _gh_json(["pr", "list", "--head", head, "--state", "merged",
                                "--json", "number,headRefOid,mergedAt", "--limit", "1"], repo)
                if got and isinstance(got[0], dict) and got[0].get("headRefOid"):
                    merged[w["branch"]] = got[0]["headRefOid"]
                    merged_heads.append(got[0]["headRefOid"])
                if not _worktree_clean(w["path"]):
                    dirty.add(w["path"])  # 상태를 못 읽으면 바뀐 파일이 있다고 본다
                if not _phases_done(w["path"]):
                    unfinished.add(w["path"])
            for w in cleanup_candidates(worktrees, merged, dirty, conf.get("seat") or "", frozenset(unfinished)):
                candidates.append({"repo": name, "path": w["path"], "head": w.get("head")})
    except _GhFailed:
        return _gh_failed(prev)
    dotfiles = sync_scan(prev, now)
    ahead = None
    if conf.get("vault"):
        out = _run(["git", "--no-optional-locks", "-C", conf["vault"], "rev-list", "--count", "@{u}..HEAD"])
        ahead = int(out.strip()) if out and out.strip().isdigit() else None
    merged_all.sort(key=lambda m: m["merged_at"], reverse=True)
    return {"ok": True, "last_ok": now, "candidates": candidates, "merged": merged_all, "merged_heads": merged_heads,
            "merge_turns": list(turns.values()), "unjudged": len(unjudged), "harness": harness,
            "dotfiles": dotfiles, "vault": {"ahead": ahead}, "skipped": skipped}


SYNC_UNKNOWN = {"behind": None, "since": None, "lost": False}


def _checkout_head(checkout: Optional[str]) -> Optional[str]:
    """받는 폴더의 HEAD. 폴더가 정해지지 않았거나 못 읽으면 None."""
    out = _run(["git", "--no-optional-locks", "-C", checkout, "rev-parse", "HEAD"]) if checkout else None
    return (out or "").strip() or None


def sync_scan(prev: Optional[dict], now: float) -> dict:
    """받는 폴더(이 맥 machine.json의 syncCheckout)가 원격 main보다 얼마나 뒤인지. 폴더가 정해지지 않았거나 못 읽으면 빈 값.
    로컬 origin/main은 받기가 멈추면 같이 낡을 수 있어 gh로 읽는다.
    head는 받는 폴더의 커밋, read_at은 조회가 된 시각이다. 커밋 조회가 실패하면 앞 값이 그대로 가서 read_at이 안 바뀐다."""
    checkout = sync_checkout()
    head = _checkout_head(checkout)
    if head is None:
        return dict(SYNC_UNKNOWN)
    commits = _commit_rows(["api", "repos/{owner}/{repo}/commits?per_page=100"], checkout)
    if commits is None:
        return (prev or {}).get("dotfiles") or dict(SYNC_UNKNOWN)
    return dict(sync_gap(commits, head), head=head, read_at=now)


def _gh_failed(prev: Optional[dict]) -> dict:
    """gh 실패 바퀴의 결과: 지난 값을 그대로, 없으면 빈 값."""
    prev = prev or {}
    return {"ok": False, "last_ok": prev.get("last_ok"), "candidates": prev.get("candidates") or [],
            "merged": prev.get("merged") or [], "merged_heads": prev.get("merged_heads") or [],
            "merge_turns": prev.get("merge_turns") or [], "unjudged": prev.get("unjudged") or 0,
            "harness": prev.get("harness") or {"unreleased": None},
            "dotfiles": prev.get("dotfiles") or dict(SYNC_UNKNOWN), "vault": prev.get("vault") or {"ahead": None},
            "skipped": prev.get("skipped") or []}


def _commit_rows(args: List[str], cwd: str) -> Optional[list]:
    """gh api 커밋 목록 원래 꼴(최신부터). 실패면 None."""
    try:
        return _gh_json(args, cwd)
    except _GhFailed:
        return None


def _commit_shas(args: List[str], cwd: str) -> Optional[List[str]]:
    """gh api 커밋 목록 → sha 목록(최신부터). 실패면 None."""
    rows = _commit_rows(args, cwd)
    if rows is None:
        return None
    return [str(r.get("sha")) for r in rows if isinstance(r, dict) and r.get("sha")]


def harness_plugin() -> dict:
    """설치 목록에서 사용자 범위의 하네스 항목. 프로젝트 범위 항목이 섞여 있어 순서로 고르지 않는다. 없으면 빈 사전."""
    path = os.environ.get("SEAT_PLUGINS_JSON") or os.path.expanduser("~/.claude/plugins/installed_plugins.json")
    try:
        with open(path, encoding="utf-8") as f:
            entries = json.load(f)["plugins"]["claude-harness@jtwjs-plugins"]
        return next((e for e in entries if isinstance(e, dict) and e.get("scope") == "user"), {})
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def harness_installed() -> Optional[str]:
    """설치된 하네스 플러그인 버전. 못 읽으면 None."""
    version = harness_plugin().get("version")
    return version if isinstance(version, str) else None


def conductor_script(name: str) -> Optional[str]:
    """설치된 하네스의 conductor 스크립트 경로. 부를 때마다 설치 목록을 읽어, 새 버전을 깔면 그것을 쓴다. 플러그인이 없으면 None."""
    root = harness_plugin().get("installPath")
    return os.path.join(root, "skills", "conductor", "scripts", name) if isinstance(root, str) and root else None


def sync_checkout() -> Optional[str]:
    """설정을 받는 폴더. 설치된 하네스의 경로 계약(paths.py)이 준다. 플러그인이 없거나 값이 비면 None."""
    root = harness_plugin().get("installPath")
    if not isinstance(root, str) or not root:
        return None
    out = _run([sys.executable or "python3", os.path.join(root, "hooks", "lib", "paths.py"), "machine", "syncCheckout"])
    return (out or "").strip() or None


def _ps_rows() -> Optional[List[Tuple[int, int, str]]]:
    """하네스 verify_busy.py와 같은 꼴. CLAUDE_VERIFY_PS 파일이 있으면 그 줄들. 못 읽으면 None."""
    fake = os.environ.get("CLAUDE_VERIFY_PS")
    if fake:
        try:
            with open(fake, encoding="utf-8") as f:
                lines = f.read().splitlines()
        except OSError:
            return None
    else:
        out = _run(["ps", "-Ao", "pid=,ppid=,command="])
        if out is None:
            return None
        lines = out.splitlines()
    rows = []
    for i, line in enumerate(lines):
        parts = line.split(None, 2)
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            rows.append((int(parts[0]), int(parts[1]), parts[2]))
        elif line.strip():
            rows.append((-1 - i, 0, line))
    return rows


def verify_count(conf: dict) -> Optional[Tuple[int, int]]:
    """(도는 검사 수, 상한). 명령은 레포마다 harness.json verify를 합친다. 프로세스 목록을 못 읽으면 None."""
    rows = _ps_rows()
    if rows is None:
        return None
    cmds: List[str] = []
    for repo in conf.get("repos") or []:
        try:
            with open(os.path.join(repo, ".claude", "harness.json"), encoding="utf-8") as f:
                text: Optional[str] = f.read()
        except OSError:
            text = None
        for c in verify_cmds_of(text):
            if c not in cmds:
                cmds.append(c)
    if not cmds:
        cmds = verify_cmds_of(None)
    try:
        limit = int(os.environ.get("CLAUDE_VERIFY_MAX", 2))
    except ValueError:
        limit = 2
    if limit < 1:
        limit = 2
    return verify_running(rows, cmds), limit


def _tilde(path: str) -> str:
    home = os.path.expanduser("~").rstrip("/")
    if home and (path == home or path.startswith(home + "/")):
        return "~" + path[len(home):]
    return path


BAR_STALE_S = 10
BAR_SLACK = 18  # 탭 줄이 글보다 이만큼 넓지 않으면 herdr가 오른쪽 글을 통째로 숨긴다(herdr 0.9.5 실측)


MEM_SHORT_LEVEL = 4  # macOS가 매긴 메모리 압박 단계(1 보통 · 2 경고 · 4 위험)가 이 값 이상이면 「메모리 모자람」. 경고는 띄우지 않는다


def _bar_machine(model: dict) -> List[str]:
    """맥 전체 값 조각들: (메모리 모자람) · CPU · 메모리. 못 읽은 값은 「모름」."""
    m = model.get("machine") if isinstance(model.get("machine"), dict) else {}
    memory = m.get("memory") if isinstance(m.get("memory"), dict) else {}
    cpu, used, total, level = m.get("cpu"), memory.get("used"), memory.get("total"), memory.get("pressure")
    short = (["메모리 모자란지 모름"] if not _num(level)
             else ["메모리 모자람"] if level >= MEM_SHORT_LEVEL else [])
    return short + [f"CPU {cpu:.0f}%" if _num(cpu) else "CPU 모름",
                    f"메모리 {used / 2**30:.1f}/{total / 2**30:.0f}G" if _num(used) and _num(total) else "메모리 모름"]


def bar_text(model, now: float) -> str:
    """board.json 모형 → 탭 줄 한 줄. 좁으면 맥 값을 메모리 · CPU · 메모리 모자람 순서로 뺀다. 꼴이 다르면 「seat -」."""
    if not isinstance(model, dict):
        return "seat -"
    at = model.get("at")
    if isinstance(at, bool) or not isinstance(at, (int, float)) or not isinstance(model.get("my_turn"), list):
        return "seat -"
    try:
        text = f"내 차례 {_turn_count(model)} · {datetime.fromtimestamp(at).strftime('%H:%M')}"
    except (OverflowError, OSError, ValueError):
        return "seat -"
    if now - at > BAR_STALE_S:
        return text + f" · {_stale_text(now - at)}"  # 낡은 맥 값은 보이지 않는다
    width = model.get("tab_bar_width")
    parts = _bar_machine(model) if _num(width) else []
    while parts and display_width(" · ".join(parts + [text])) + BAR_SLACK > width:
        parts.pop()
    return " · ".join(parts + [text])


def cmd_bar(a) -> int:
    try:
        with open(os.path.join(_state_dir(), "board.json"), encoding="utf-8") as f:
            model = json.load(f)
    except (OSError, ValueError):
        model = None
    print(bar_text(model, time.time()))
    return 0


# ---- Inbox 자료 읽기 (셸, 읽기만 한다) ----

def _inbox_dir() -> str:
    return os.environ.get("SEAT_INBOX_DIR") or os.path.expanduser("~/.plannotator/inbox")


class InboxReader:
    """플러그인의 inbox_read.py로 Inbox를 읽는다. 질문이 누구 몫인지 가르는 규칙은 그 파일에만 있다."""

    def __init__(self):
        self._sig: Optional[tuple] = None  # 불러온 (경로, 파일 표식)
        self._load = None  # 그 파일의 inbox_load
        self._why: Optional[str] = None
        self._cache: dict = {}  # inbox_load가 쓰는 폴더 → 지난 결과

    def read(self, root: str) -> dict:
        """inbox_load의 결과에 why를 더한 것. 못 불러오면 ok가 False이고 why가 이유다."""
        self._refresh()
        why = self._why
        if self._load is not None:
            try:
                return dict(self._load(root, self._cache), why=None)
            except Exception as e:  # noqa: BLE001 — 플러그인 코드가 틀려도 상태판은 돈다
                self._cache = {}
                why = f"inbox_read.py 오류 {e.__class__.__name__}"
        return {"ok": False, "url": None, "projects": [], "bad": 0, "why": why}

    def _refresh(self) -> None:
        path = conductor_script("inbox_read.py")
        sig = (path, _file_sig(path) if path else None)
        if sig == self._sig:
            return
        self._sig, self._load, self._why, self._cache = sig, None, None, {}
        if path is None:
            self._why = "하네스 플러그인 없음"
            return
        if sig[1] is None:
            self._why = "플러그인에 inbox_read.py 없음"
            return
        try:
            # import 대신 글을 바로 실행한다: 설치 폴더에 __pycache__를 쓰지 않고, 남은 옛 바이트코드도 쓰지 않는다
            with open(path, "rb") as f:
                code = compile(f.read(), path, "exec", dont_inherit=True)
            names: dict = {"__name__": "inbox_read", "__file__": path}
            exec(code, names)
            self._load = names["inbox_load"]
        except (Exception, SystemExit) as e:  # noqa: BLE001
            self._why = f"inbox_read.py 오류 {e.__class__.__name__}"


# ---- 지휘 장부 현황 읽기 (셸). 플러그인의 track_ledger.py state --json을 뒤에서 부른다 ----

LEDGER_EVERY_S = 300  # 바뀐 것이 없어도 이 간격으로 다시 부른다(GitHub 쪽이 바뀐 것은 파일로 안 보인다)
LEDGER_GAP_S = 10  # 파일이 이어 바뀌어도 앞의 것을 시작한 때부터 이만큼은 띄운다
LEDGER_RETRY_S = 30  # 실패한 뒤
LEDGER_TIMEOUT_S = 15


class LedgerState:
    """장부 현황의 마지막 결과. 화면은 이것만 그리고, 부르는 일은 뒤의 스레드가 한다."""

    def __init__(self):
        self._got: Optional[dict] = None  # 마지막으로 읽은 state
        self._at: Optional[float] = None  # 그것을 부르기 시작한 시각
        self._why: Optional[str] = None  # 마지막 부르기가 실패한 이유
        self._started: Optional[float] = None
        self._seen: dict = {}  # 마지막 부르기 때의 표식. 값이 다르거나 없는 이름이 생기면 다시 부른다
        self._notes: Dict[str, str] = {}  # 도는 트랙 → 할 일 노트 경로
        self._thread: Optional[threading.Thread] = None

    def model(self) -> dict:
        """화면에 넘길 값. ok는 아직 한 번도 안 끝났으면 None."""
        ok = self._why is None if self._got is not None or self._why is not None else None
        return {"ok": ok, "why": self._why, "at": self._at, "state": self._got}

    def poll(self, conf: Optional[dict], now: float) -> None:
        if conf is None or (self._thread is not None and self._thread.is_alive()):
            return
        script = conductor_script("track_ledger.py")
        if self._started is not None:
            gone = now - self._started
            if 0 <= gone < LEDGER_GAP_S:
                return
            changed = any(k not in self._seen or self._seen[k] != v for k, v in self._marks(conf, script).items())
            wait = LEDGER_RETRY_S if self._why is not None else LEDGER_EVERY_S
            if not changed and 0 <= gone < wait:
                return
        # 부르기 전에 표식을 남긴다: 도는 사이 바뀐 파일은 다음에 다시 본다
        self._started, self._seen = now, self._marks(conf, script)
        self._thread = threading.Thread(target=self._run, args=(conf, script, now), daemon=True)
        self._thread.start()

    def _learn(self, got: dict, conf: dict) -> None:
        """도는 트랙의 할 일 노트 경로를 기억한다. 내용은 읽지 않는다. 노트를 못 읽은 트랙은 전에 알던 경로를 남겨, 고치면 바로 보이게 한다."""
        notes: Dict[str, str] = {}
        for t in (got.get("도는 트랙") or {}).get("items") or []:
            rels = [n["노트"] for n in t["할 일"]["items"]]
            if rels and conf.get("vault"):
                notes[t["트랙"]] = os.path.join(conf["vault"], f"{rels[0]}.md")
            elif not t["할 일"]["ok"] and t["트랙"] in self._notes:
                notes[t["트랙"]] = self._notes[t["트랙"]]
        self._notes = notes

    def _marks(self, conf: dict, script: Optional[str]) -> dict:
        seat = conf.get("seat") or ""
        paths = [os.path.join(seat, "ledger.jsonl"), os.path.join(seat, "misses.md")] + list(self._notes.values())
        return dict({p: _file_sig(p) for p in paths}, plugin=script)

    def _run(self, conf: dict, script: Optional[str], started: float) -> None:
        try:
            got, why = self._call(script)
        except Exception as e:  # noqa: BLE001 — 뒤 조회가 죽어도 상태판은 돈다. 실패로 보인다
            got, why = None, e.__class__.__name__
        if got is not None:
            self._learn(got, conf)
            self._got, self._at = got, started
            for path in self._notes.values():  # 새로 알게 된 노트. 부르는 사이 바뀌었으면 남기지 않아 다시 부르게 한다
                sig = _file_sig(path)
                if path not in self._seen and sig is not None and sig[0] < started * 1e9:
                    self._seen[path] = sig
        self._why = why

    @staticmethod
    def _call(script: Optional[str]) -> Tuple[Optional[dict], Optional[str]]:
        """(결과, None) 또는 (None, 실패한 이유)."""
        if script is None:
            return None, "하네스 플러그인 없음"
        if not os.path.isfile(script):
            return None, "플러그인에 track_ledger.py 없음"
        env = dict(os.environ)
        for ours, theirs in (("SEAT_CONDUCTOR_CONF", "CLAUDE_CONDUCTOR_CONFIG"), ("SEAT_INBOX_DIR", "CLAUDE_CONDUCTOR_INBOX")):
            if env.get(ours):
                env[theirs] = env[ours]
        code, out, err = run_plugin_script([script, "state", "--json"], LEDGER_TIMEOUT_S, env)
        if code is None:
            return None, err
        try:
            state = json.loads(out)
            head = state["장부"]
            if not head["ok"]:
                return None, str(head["why"])
            return state, None
        except (ValueError, KeyError, TypeError):
            return None, _exit_why(code, err)


def run_plugin_script(args: List[str], timeout_s: float, env: Optional[dict] = None) -> Tuple[Optional[int], str, str]:
    """플러그인 스크립트를 부른다. 돌려주는 것은 _run_group과 같다."""
    return _run_group([sys.executable] + args, timeout_s, env)


def _run_group(args: List[str], timeout_s: float, env: Optional[dict] = None) -> Tuple[Optional[int], str, str]:
    """명령을 부른다 → (종료 코드, 표준 출력, 표준 오류). 시간을 넘기면 자식까지 끊고 (None, "", 이유)."""
    p = subprocess.Popen(args, env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                         errors="replace", start_new_session=True)
    try:
        out, err = p.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)  # 파이프를 잡은 자식까지 끝낸다
        except OSError:
            pass
        p.wait()  # 남은 출력을 기다리지 않는다: 무리를 벗어난 자식이 파이프를 잡고 있으면 끝나지 않는다
        return None, "", f"{timeout_s}초 안에 안 끝남"
    return p.returncode, out, err


def _exit_why(code: int, err: str) -> str:
    last = (err.strip().splitlines() or [""])[-1]
    return f"종료 {code}" + (f" {last}" if last else "")


# ---- 사용량 세기 (셸). 플러그인의 usage_tally.py를 뒤에서 부른다. 세는 법과 결과의 꼴은 그 파일 머리 주석에 있다 ----

USAGE_EVERY_S = 300
USAGE_AGAIN_S = 5  # 「세는 중」으로 끝나면 이어서 센다. 이미 도는 것이 있을 때도 이만큼 뒤에 다시 본다
USAGE_TIMEOUT_S = 60  # 스크립트는 이보다 먼저 스스로 멈춘다(--limit 기본값)
_USAGE_MORE, _USAGE_BUSY = 3, 4  # usage_tally.py의 종료 코드: 세는 중 · 이미 도는 중


class UsageState:
    """사용량의 마지막 결과. 화면은 이것만 그리고, 부르는 일은 뒤의 스레드가 한다."""

    def __init__(self):
        self._got: Optional[dict] = None  # 마지막으로 다 센 결과
        self._why: Optional[str] = None  # 마지막 부르기가 실패한 이유
        self._progress: Optional[dict] = None  # 덜 셌으면 읽은 파일 수와 전체
        self._wait = 0.0  # 마지막 부르기를 시작한 때부터 다음까지
        self._started: Optional[float] = None
        self._sig: Optional[tuple] = None  # 마지막에 부른 (스크립트 경로, 파일 표식)
        self._thread: Optional[threading.Thread] = None
        try:  # 상태판을 다시 켜도 앞 결과부터 보인다
            with open(os.path.join(_state_dir(), "usage-tally.json"), encoding="utf-8") as f:
                got = json.load(f)
            self._got = got if isinstance(got, dict) else None
        except (OSError, ValueError):
            pass

    def model(self) -> dict:
        """화면에 넘길 값. result는 usage_tally.py의 결과 그대로이고 at은 그것을 센 시각이다."""
        return {"result": self._got, "at": _utc_epoch((self._got or {}).get("센 시각")), "why": self._why,
                "progress": self._progress}

    def poll(self, now: float) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        script = conductor_script("usage_tally.py")
        sig = (script, _file_sig(script) if script else None)
        # 플러그인을 새로 깔았으면 기다리지 않는다
        if self._started is not None and sig == self._sig and 0 <= now - self._started < self._wait:
            return
        self._started, self._sig = now, sig
        self._thread = threading.Thread(target=self._run, args=(script,), daemon=True)
        self._thread.start()

    def _run(self, script: Optional[str]) -> None:
        self._wait = USAGE_EVERY_S
        try:
            self._call(script)
        except Exception as e:  # noqa: BLE001 — 뒤 조회가 죽어도 상태판은 돈다. 실패로 보인다
            self._why, self._progress = e.__class__.__name__, None

    def _call(self, script: Optional[str]) -> None:
        if script is None or not os.path.isfile(script):
            self._why, self._progress = "플러그인에 usage_tally.py 없음", None
            return
        code, out, err = run_plugin_script([script, "--records", _projects_dir(), "--state", _state_dir()], USAGE_TIMEOUT_S)
        if code == _USAGE_BUSY:  # 앞 상태판이 부른 것이 아직 돈다. 실패가 아니다
            self._wait = USAGE_AGAIN_S
            return
        got = None
        if code in (0, _USAGE_MORE):
            try:
                got = json.loads(out)
            except ValueError:
                pass
        if not isinstance(got, dict):
            self._why, self._progress = err if code is None else _exit_why(code, err), None
        elif code == _USAGE_MORE:
            self._wait = USAGE_AGAIN_S
            self._why, self._progress = None, {"read": got.get("읽은 파일"), "total": got.get("전체")}
        else:
            self._got, self._why, self._progress = got, None, None


# ---- 메모리 노트 목록 (셸). Claude 프로젝트 폴더마다 있는 memory/ 를 뒤에서 훑는다. 본문은 싣지 않는다 ----

MEMORY_EVERY_S = 30
MEMORY_INDEX = "MEMORY.md"  # 노트마다 한 줄씩 링크를 적은 목록 파일. 노트로 세지 않는다
NOTE_HEAD_BYTES = 4096
NOTE_ABOUT_MAX = 200  # board.json에 싣는 한 줄 설명의 글자 수
NOTE_TYPES = ("user", "feedback", "project", "reference")
_INDEX_ITEM_RE = re.compile(r"\s*[-*+]\s+")
_INDEX_TARGET_RE = re.compile(r"\]\(\s*<?([^)>]*?)>?\s*\)")
_INDEX_TITLE_RE = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(")  # 제목 안의 [ ]는 한 겹까지


def note_head(text: str) -> dict:
    """노트 글 → {"name", "type", "description"}. 머리가 없거나 안 닫혔으면 모두 None. 모르는 종류와 여러 줄 꼴(> · |)의 설명도 None."""
    out: Dict[str, Optional[str]] = {"name": None, "type": None, "description": None}
    lines = [x.rstrip() for x in text.split("\n")]
    if lines[0] != "---" or "---" not in lines[1:]:
        return out
    parent = ""
    for x in lines[1:lines.index("---", 1)]:
        m = re.match(r"([ \t]*)([A-Za-z_]+):[ \t]*(.*)", x)
        if not m:
            continue
        nested, key, value = bool(m.group(1)), m.group(2), m.group(3).strip("\"'")
        if not nested:
            parent = key
        if key == "name" and not nested:
            out["name"] = value or None
        elif key == "type" and (not nested or parent == "metadata"):
            out["type"] = value if value in NOTE_TYPES else None
        elif key == "description" and not nested:
            out["description"] = _about(m.group(3))
    return out


def _about(value: str) -> Optional[str]:
    """머리의 설명 값 → 한 줄 글. 감싼 따옴표를 벗기고 제어 글자를 지우고 길이를 자른다. 비었거나 여러 줄 꼴이면 None."""
    if re.fullmatch(r"[>|][+-]?\d?[+-]?", value):
        return None
    quoted = re.fullmatch(r"([\"'])(.*)\1", value)
    if quoted:
        value = quoted.group(2).replace(*(('\\"', '"') if quoted.group(1) == '"' else ("''", "'")))
    return _plain(value).strip()[:NOTE_ABOUT_MAX] or None


def _nfc(name: str) -> str:
    """맥의 파일 이름은 한글 자모가 풀려 있을 수 있어, 글에 적힌 이름과 견줄 때 한 꼴로 맞춘다."""
    return unicodedata.normalize("NFC", name)


def _target_file(target: str) -> str:
    """링크 → 견줄 파일 이름. 문서 안의 자리(`#` 뒤)는 뗀다."""
    return _nfc(urllib.parse.unquote(target.split("#")[0]).removeprefix("./"))


def _line_files(line: str) -> set:
    """한 줄의 링크들이 가리키는 파일. `[[이름]]` 꼴은 세지 않는다."""
    return {_target_file(x) for x in _INDEX_TARGET_RE.findall(line)}


def _index_file(line: str) -> Optional[str]:
    """목록 파일의 한 줄이 노트 하나만의 줄이면 그 파일 이름. 링크가 없거나 여러 파일을 가리키면 None."""
    files = _line_files(line) if _INDEX_ITEM_RE.match(line) else set()
    return files.pop() if len(files) == 1 else None


def index_without(text: str, name: str) -> Tuple[str, int, int]:
    """목록 파일 글에서 그 노트만의 줄을 뺀다 → (새 글, 뺀 줄 수, 다른 링크와 같이 있어 남긴 줄 수). 다른 줄은 줄 끝까지 그대로다."""
    name, keep, kept = _nfc(name), [], 0
    lines = re.split(r"(?<=\n)", text)
    for line in lines:
        if _index_file(line) == name:
            continue
        files = _line_files(line)
        kept += name in files and len(files) > 1
        keep.append(line)
    return "".join(keep), len(lines) - len(keep), kept


def index_titles(text: str) -> Dict[str, str]:
    """목록 파일 글 → {파일 이름: 링크 글}. 같은 파일의 줄이 둘이면 앞의 것."""
    out: Dict[str, str] = {}
    for line in text.split("\n"):
        name, title = _index_file(line), _INDEX_TITLE_RE.search(line)
        if name and title and title.group(1).strip():
            out.setdefault(name, title.group(1).strip())
    return out


def _read_plain(path: str, limit: int = -1) -> str:
    """링크를 따라가지 않고 앞 limit 바이트를 읽는다. 링크면 OSError."""
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        return f.read(limit).decode("utf-8", errors="replace")


def _memory_note(folder: str, name: str, titles: Optional[Dict[str, str]]) -> Optional[dict]:
    """노트 하나의 목록 줄. 노트가 아니면(폴더 · 사라짐) None. titles가 None이면 목록 파일을 못 읽은 것이다.
    about은 화면에 보일 이름(머리의 설명, 없으면 목록 파일의 제목)이고 title은 그것이 없을 때의 이름이다."""
    path = os.path.join(folder, name)
    note = {"file": name, "title": name, "about": None, "type": None, "mtime": None}
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return None
    except OSError:
        return note
    note["mtime"] = st.st_mtime
    if stat.S_ISLNK(st.st_mode):
        return dict(note, type="link")
    if not stat.S_ISREG(st.st_mode):
        return None
    try:
        head = note_head(_read_plain(path, NOTE_HEAD_BYTES))
    except OSError:
        return note
    listed = (titles or {}).get(_nfc(name))
    note["about"] = head["description"] or listed
    if titles is None or not (head["name"] or head["type"]):
        return note
    return dict(note, title=listed or head["name"] or name, type=head["type"])


def _memory_notes(folder: str) -> List[dict]:
    """메모리 폴더 하나의 노트들, 새로 고친 것부터. 폴더가 없으면 빈 목록, 못 읽으면 OSError."""
    try:
        names = os.listdir(folder)
    except (FileNotFoundError, NotADirectoryError):
        return []
    try:
        titles: Optional[Dict[str, str]] = index_titles(_read_plain(os.path.join(folder, MEMORY_INDEX)))
    except FileNotFoundError:
        titles = {}
    except OSError:
        titles = None
    notes = [_memory_note(folder, x, titles) for x in names
             if x.endswith(".md") and not x.startswith(".") and x.lower() != MEMORY_INDEX.lower()]
    return sorted((x for x in notes if x), key=lambda x: (-(x["mtime"] or 0), x["file"]))


def _project_labels(dirs: List[str], paths: List[str]) -> Dict[str, str]:
    """폴더 이름 → 보일 이름. 경로를 하나로 못 되찾으면 폴더 이름에서 홈 부분만 뗀다."""
    found: Dict[str, set] = {}
    for p in paths:
        found.setdefault(project_dir(p), set()).add(p.rstrip("/"))
    known = {d: next(iter(found[d])) for d in dirs if len(found.get(d, ())) == 1}
    names = {d: os.path.basename(p) for d, p in known.items()}
    home = project_dir(os.path.expanduser("~")) + "-"
    out = {}
    for d in dirs:
        label = names.get(d)
        if label and list(names.values()).count(label) > 1:
            label = f"{os.path.basename(os.path.dirname(known[d]))}/{label}"
        out[d] = label or d.removeprefix(home) or d
    return out


def scan_memory(root: str, paths: List[str]) -> dict:
    """프로젝트 폴더 → memory 칸(at은 부르는 쪽이 넣는다). 링크인 폴더는 안을 훑지 않는다. 노트가 많은 프로젝트부터."""
    try:
        dirs = [x for x in os.listdir(root) if os.path.isdir(os.path.join(root, x))]
    except OSError:
        return {"ok": False, "why": "프로젝트 폴더 못 읽음", "projects": []}
    projects = []
    for d in dirs:
        base = os.path.join(root, d)
        folder = os.path.join(base, "memory")
        if os.path.islink(base) or os.path.islink(folder):
            projects.append({"dir": d, "link": True, "notes": []})
            continue
        try:
            notes = _memory_notes(folder)
        except OSError as e:
            projects.append({"dir": d, "link": False, "notes": None,
                             "why": "권한 없음" if isinstance(e, PermissionError) else "메모리 폴더 못 읽음"})
            continue
        if notes:
            projects.append({"dir": d, "link": False, "notes": notes})
    labels = _project_labels([p["dir"] for p in projects], paths)
    for p in projects:
        p["label"] = labels[p["dir"]]
    return {"ok": True, "why": None, "projects": sorted(projects, key=lambda p: (-len(p["notes"] or []), p["label"]))}


NOTE_BODY_BYTES = 64 * 1024


def _note_paths(project: str, name: str) -> Tuple[str, str, str]:
    """(프로젝트 폴더, 메모리 폴더, 노트). 이름에 경로가 섞였으면 OSError: 메모리 폴더 밖을 가리키지 못하게."""
    if any(x in ("", ".", "..") or "/" in x or "\0" in x for x in (project, name)):
        raise OSError("이름이 아님")
    base = os.path.join(_projects_dir(), project)
    folder = os.path.join(base, "memory")
    return base, folder, os.path.join(folder, name)


def note_marks(project: str, name: str) -> Tuple[Optional[Tuple[int, int]], ...]:
    """노트와 목록 파일의 표식(고친 시각 ns, 크기). 없거나 못 읽으면 그 자리가 None. 링크는 따라가지 않는다."""
    out = []
    try:
        _, folder, path = _note_paths(project, name)
    except OSError:
        return None, None
    for x in (path, os.path.join(folder, MEMORY_INDEX)):
        try:
            st = os.lstat(x)
            out.append((st.st_mtime_ns, st.st_size))
        except OSError:
            out.append(None)
    return tuple(out)


def read_note(project: str, name: str) -> dict:
    """보는 칸이 고른 노트의 내용 → {"text", "cut", "why", "mark", "listed"}. 못 읽었으면 why에 까닭이 있다.
    text는 머리를 뗀 본문이다(본문이 비었으면 글 전체). mark는 읽은 파일의 (고친 시각 ns, 크기)다. listed는 목록 파일에 이 노트의
    링크가 있나이고 목록 파일을 못 읽었으면 None이다."""
    out: dict = {"text": "", "cut": False, "why": None, "mark": None, "listed": None}
    try:
        paths = _note_paths(project, name)
        if any(os.path.islink(x) for x in paths):
            return dict(out, why=_LINK_TEXT)
        with os.fdopen(os.open(paths[2], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode):
                return dict(out, why="못 읽음 (보통 파일이 아님)")
            data = f.read(NOTE_BODY_BYTES + 1)
    except OSError as e:
        why = {FileNotFoundError: "파일이 없음", PermissionError: "권한 없음"}.get(type(e), "파일 오류")
        return dict(out, why=f"못 읽음 ({why})")
    text = data[:NOTE_BODY_BYTES].decode("utf-8", errors="replace")
    head = re.match(r"---[ \t]*\r?\n(?:.*\n)*?---[ \t]*(?:\r?\n|$)", text)
    body = text[head.end():] if head else text
    try:
        index = _read_plain(os.path.join(paths[1], MEMORY_INDEX))
        listed = any(_target_file(x) == _nfc(name) for x in _INDEX_TARGET_RE.findall(index))
    except FileNotFoundError:
        listed = False
    except OSError:
        listed = None
    return dict(out, text=body if body.strip() else text, cut=len(data) > NOTE_BODY_BYTES,
                mark=(st.st_mtime_ns, st.st_size), listed=listed)


TRASH_TIMEOUT_S = 5
TRASHED = "휴지통으로 보냄"


def _trash_target(project: str, name: str, mark: Tuple[int, int]) -> Tuple[Optional[str], str]:
    """지워도 되는 노트인지 디스크에서 다시 본다 → (노트 경로, "") 또는 (None, 까닭)."""
    try:
        paths = _note_paths(project, name)
        if any(os.path.islink(x) for x in paths):
            return None, "링크라 지우지 않음"
        _, folder, path = paths
        st = os.lstat(path)
    except FileNotFoundError:
        return None, "못 지움 (파일이 없음)"
    except OSError:
        return None, "못 지움 (노트를 못 읽음)"
    if not stat.S_ISREG(st.st_mode) or name.lower() == MEMORY_INDEX.lower():
        return None, "못 지움 (노트가 아님)"
    home = os.path.join(os.path.realpath(_projects_dir()), project, "memory")
    if os.path.realpath(folder) != home or os.path.dirname(os.path.realpath(path)) != home:
        return None, "못 지움 (메모리 폴더 밖임)"
    if (st.st_mtime_ns, st.st_size) != mark:
        return None, "바뀌어서 지우지 않음"
    return os.path.abspath(path), ""


def _drop_index_line(folder: str, name: str) -> Tuple[int, int]:
    """목록 파일에서 그 노트의 줄을 뺀다 → (뺀 줄 수, 남긴 줄 수). 못 뺐으면 OSError.
    읽고 쓰는 사이 다른 세션이 고쳤으면 다시 읽는다. 두 번 다시 읽어도 바뀌면 그만둔다."""
    path = os.path.join(folder, MEMORY_INDEX)

    def mark(st) -> tuple:
        return st.st_ino, st.st_mtime_ns, st.st_size

    for _ in range(3):
        if os.path.islink(folder) or os.path.islink(os.path.dirname(folder)):
            break
        try:
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
                st = os.fstat(f.fileno())
                text = f.read().decode("utf-8", errors="surrogateescape")  # 못 읽는 바이트도 그대로 되쓴다
        except FileNotFoundError:
            return 0, 0
        new, dropped, kept = index_without(text, name)
        if not dropped:
            return 0, kept
        fd, tmp = tempfile.mkstemp(prefix=".memory-index-", suffix=".tmp", dir=folder)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(new.encode("utf-8", errors="surrogateescape"))
                os.fchmod(f.fileno(), stat.S_IMODE(st.st_mode))
            if mark(os.lstat(path)) == mark(st):
                os.replace(tmp, path)
                return dropped, kept
        finally:
            if os.path.lexists(tmp):
                os.unlink(tmp)  # 쓰다 만 임시 파일. 노트가 아니다
    raise OSError("그 사이 바뀜")


def trash_note(project: str, name: str, mark: Tuple[int, int]) -> Tuple[bool, str]:
    """메모리 노트 하나를 휴지통으로 보내고, 됐으면 같은 폴더 목록 파일에서 그 노트의 줄을 뺀다 → (휴지통에 갔나, 문구).
    보는 칸이 파일을 바꾸는 유일한 자리다. 노트를 직접 지우는 호출은 쓰지 않는다. mark는 화면에 내용을 읽은 때의 표식이다."""
    path, why = _trash_target(project, name, mark)
    if path is None:
        return False, why
    # SEAT_TRASH_CMD는 시험에서만 쓴다: 실제 휴지통 대신 지어낸 자리로 옮기는 명령을 끼운다
    exe = os.environ.get("SEAT_TRASH_CMD") or "/usr/bin/trash"
    unsure = False, "휴지통에 갔는지 모름 · 목록 줄은 안 건드림"
    try:
        code = subprocess.run([exe, path], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=TRASH_TIMEOUT_S).returncode
    except subprocess.TimeoutExpired:
        return unsure
    except OSError:
        return False, "못 지움 (휴지통 명령을 못 부름)"
    left = os.path.lexists(path)
    if code != 0:
        return (False, f"못 지움 (휴지통 명령이 종료 {code})") if left else unsure
    if left:
        return False, "못 지움 (휴지통 명령이 옮기지 않음)"
    try:
        dropped, kept = _drop_index_line(os.path.dirname(path), name)
    except OSError:
        return True, "노트는 휴지통에 있음 · 목록 줄은 남음"
    notes = ["다른 링크와 같이 있는 줄은 남김"] if kept else [] if dropped else ["목록에 줄이 없었음"]
    return True, " · ".join([TRASHED] + notes)


def _claude_project_paths() -> List[str]:
    """Claude 설정 파일이 아는 프로젝트 경로들. 못 읽으면 빈 목록이고, 이름은 폴더 이름으로 보인다."""
    try:
        with open(_claude_json_path(), encoding="utf-8") as f:
            return list(json.load(f)["projects"])
    except (OSError, ValueError, KeyError, TypeError):
        return []


class MemoryState:
    """메모리 노트 목록의 마지막 결과. 화면은 이것만 그리고, 훑는 일은 뒤의 스레드가 한다."""

    def __init__(self):
        self._got: dict = {"ok": None, "why": None, "at": None, "projects": []}
        self._started: Optional[float] = None
        self._thread: Optional[threading.Thread] = None

    def model(self) -> dict:
        """화면에 넘길 값. ok는 아직 한 번도 안 끝났으면 None. at은 훑기 시작한 시각이다."""
        return self._got

    def poll(self, now: float) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        if self._started is not None and 0 <= now - self._started < MEMORY_EVERY_S:
            return
        self._started = now
        self._thread = threading.Thread(target=self._run, args=(now,), daemon=True)
        self._thread.start()

    def _run(self, started: float) -> None:
        try:
            got = scan_memory(_projects_dir(), _claude_project_paths())
        except Exception as e:  # noqa: BLE001 — 뒤 훑기가 죽어도 상태판은 돈다. 실패로 보인다
            got = {"ok": False, "why": e.__class__.__name__, "projects": []}
        self._got = dict(got, at=started)


# ---- 워크트리 값 (셸). git · lsof · 플러그인의 worktree_files.py check를 뒤에서 부른다. 원격에서 새로 받지 않는다 ----

WORKTREES_EVERY_S = 60
_ENV_KINDS = {"영역 워크트리": "role", "역할 워크트리": "role", "임시 워크트리": "temp", "phase 워크트리": "phase"}  # 역할은 옛 플러그인이 내는 말이다
_ENV_WORDS = {"같음": "same", "다름": "diff", "없음": "missing"}
# check가 내는 글자 그대로다(플러그인 scripts/worktree_files.py). 바뀌면 틀린 값 대신 「모름」이 된다
_ENV_NOTHING = ("본 클론에 .worktreeinclude 이 없다. 견주거나 복사할 것이 없다", "원본에 견줄 환경 파일이 없다")
_ENV_HINTS = ("빠진 파일은 copy 로 채운다", "다른 파일은 덮어쓰지 않는다")


def parse_env_check(text: str) -> dict:
    """check 출력 → {"kind": role · temp · phase · None, "env": 개수와 파일 이름 · "-"(견줄 것 없음) · None(모름)}.
    files는 다른 파일이 앞, 없는 파일이 뒤다."""
    lines = [x for x in text.split("\n") if x]
    if not lines or not lines[0].startswith("종류: "):
        return {"kind": None, "env": None}
    kind = _ENV_KINDS.get(lines[0][len("종류: "):].split(" · ")[0])
    if len(lines) == 2 and lines[1] in _ENV_NOTHING:
        return {"kind": kind, "env": "-"}
    names: Dict[str, List[str]] = {"same": [], "diff": [], "missing": []}
    for x in lines[1:]:
        word, sep, name = x.partition("  ")
        if sep and name and word in _ENV_WORDS:
            names[_ENV_WORDS[word]].append(name)
        elif not x.startswith(_ENV_HINTS):
            return {"kind": kind, "env": None}
    if not any(names.values()):
        return {"kind": kind, "env": None}
    return {"kind": kind, "env": dict({k: len(v) for k, v in names.items()}, files=names["diff"] + names["missing"])}


# 에이전트 세션은 스스로도 포트를 듣는다. 세션이 띄운 개발 서버는 세션의 자식이라, 부모를 따라가지 않고 듣는 프로세스의 이름만 본다
_AGENT_COMMANDS = ("claude",)


def _lsof_names(text: str) -> List[Tuple[int, str]]:
    """`lsof -Fpn` 글 → [(pid, n 칸)]. 이름(c 칸)도 있는 `-Fpcn` 글이면 에이전트 세션의 것은 뺀다."""
    out: List[Tuple[int, str]] = []
    pid = None
    for x in text.split("\n"):
        if x[:1] == "p":
            pid = int(x[1:]) if x[1:].isdigit() else None
        elif x[:1] == "c" and x[1:] in _AGENT_COMMANDS:
            pid = None
        elif x[:1] == "n" and pid is not None:
            out.append((pid, x[1:]))
    return out


def parse_listeners(text: str) -> List[Tuple[int, int]]:
    """듣는 소켓의 `lsof -Fpcn` 글 → [(pid, 포트)]. 에이전트 세션이 듣는 것은 뺀다. IPv4와 IPv6로 두 번 나온 것은 하나로 센다."""
    found = {(pid, name.rpartition(":")[2]) for pid, name in _lsof_names(text)}
    return sorted((pid, int(port)) for pid, port in found if port.isdigit())


def _probe(args: List[str], **env: str) -> Tuple[Optional[int], str, str]:
    """바깥 명령 → (종료 코드, 출력, 오류 글). 못 부르거나 시간을 넘기면 코드가 None."""
    try:
        r = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=SCAN_TIMEOUT_S, env=dict(os.environ, **env))
    except (OSError, subprocess.TimeoutExpired):
        return None, "", ""
    return r.returncode, r.stdout, r.stderr


def _git(path: str, *args: str) -> Tuple[Optional[int], str]:
    """색인 잠금을 잡지 않는 git → (종료 코드, 끝 줄바꿈을 뗀 출력). 일하는 세션의 git과 다투지 않는다."""
    code, out, _ = _probe(["git", "--no-optional-locks", "-C", path, *args], GIT_OPTIONAL_LOCKS="0")
    return code, out.rstrip("\n")


def _git_count(path: str, *args: str) -> Optional[int]:
    code, out = _git(path, "rev-list", "--count", *args)
    return int(out) if code == 0 and out.isdigit() else None


def _listening() -> Optional[List[Tuple[str, int]]]:
    """[(듣는 프로세스의 작업 폴더, 포트)]. 조회가 실패하면 None."""
    utf8 = {"LC_ALL": "en_US.UTF-8"}  # 없으면 lsof가 한글 폴더 이름을 \x..로 바꿔 낸다
    code, out, err = _probe(["lsof", "-nP", "-iTCP", "-sTCP:LISTEN", "-Fpcn"], **utf8)
    if code == 1 and not out and not err:  # 듣는 것이 없을 때도 1이다
        return []
    if code != 0 and not (code == 1 and out):
        return None
    ports = parse_listeners(out)
    if not ports:
        return []
    pids = ",".join(str(x) for x in sorted({pid for pid, _ in ports}))
    _, out, _ = _probe(["lsof", "-a", "-d", "cwd", "-Fpn", "-p", pids], **utf8)  # 그 사이 끝난 pid가 있으면 1이다
    folders = dict(_lsof_names(out))
    return [(os.path.realpath(folders[pid]), port) for pid, port in ports if pid in folders] if folders else None


def _within(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder.rstrip("/") + "/")


def _fetched_at(paths: List[str], base: Optional[str]) -> Optional[float]:
    """원격 기준 브랜치를 마지막으로 받은 때. 두 곳에서 얻은 시각 가운데 늦은 것이다.
    FETCH_HEAD는 워크트리마다 따로 있고 새 커밋 없이 받아도 새로 쓰이지만, 다른 ref만 받으면 기준 브랜치 줄이 사라진다.
    reflog는 그때도 남지만 새 커밋을 받았을 때만 줄이 생긴다."""
    if base is None:
        return None
    _, last = _git(paths[0], "log", "-g", "-1", "--format=%gd", "--date=unix", f"refs/remotes/origin/{base}")
    times = [float(x) for x in re.findall(r"@\{(\d+)\}$", last)]
    for path in paths:
        code, out = _git(path, "rev-parse", "--git-path", "FETCH_HEAD")
        if code != 0 or not out:
            continue
        name = os.path.join(path, out)
        try:
            with open(name, encoding="utf-8", errors="replace") as f:
                if any(f"\tbranch '{base}' of " in line for line in f):
                    times.append(os.stat(name).st_mtime)
        except OSError:
            continue
    return max(times) if times else None


def _worktree_work(path: str, branch: Optional[str], base: Optional[str]) -> Optional[str]:
    """떠 있는 트랙이 없을 때의 「하는 일」. 브랜치 이름은 풀어 읽지 않는다."""
    if branch:
        return WORK_EMPTY if branch == base else branch
    code, _ = _git(path, "merge-base", "--is-ancestor", "HEAD", "origin/HEAD")
    return {0: WORK_EMPTY, 1: WORK_NO_BRANCH}.get(code)


def _env_check(path: str, script: Optional[str]) -> dict:
    if script is None or not os.path.isfile(script):
        return parse_env_check("")
    return parse_env_check(run_plugin_script([script, "check", path], SCAN_TIMEOUT_S,
                                             dict(os.environ, GIT_OPTIONAL_LOCKS="0"))[1])


def _set_roles(rows: List[dict]) -> None:
    """레포 하나의 줄들에 영역을 적는다. 폴더 이름이 정해진 꼴이 아니거나 종류나 영역을 못 찾으면 None."""
    named = [r for r in rows if os.path.basename(r["path"]) != r["name"]]  # 앞머리를 뗀 줄만 꼴이 맞다
    roles = {r["name"] for r in named if r["kind"] == "role"}
    for r in rows:
        r["role"] = None
    for r in named:
        if r["kind"] == "role":
            r["role"] = r["name"]
        elif r["kind"] == "temp":
            head, sep, _ = r["name"].partition("-tmp-")
            r["role"] = head if sep and head else None
        elif r["kind"] == "phase":
            r["role"] = max((x for x in roles if r["name"].startswith(x + "-")), key=len, default=None)


def _scan_repo(repo: str, script: Optional[str], listening: Optional[List[Tuple[str, int]]]) -> dict:
    """레포 하나의 워크트리들. 본 클론은 줄로 싣지 않는다. path와 head는 worktree_cell이 쓰고 뺀다."""
    name = os.path.basename(repo.rstrip("/"))
    code, out = _git(repo, "worktree", "list", "--porcelain")
    trees = parse_worktrees(out) if code == 0 else []
    if not trees:
        return {"name": name, "ok": False, "why": "git 실패", "fetched_at": None, "rows": []}
    for w in trees:
        w["path"] = os.path.realpath(w["path"])
    paths = [w["path"] for w in trees]
    code, ref = _git(repo, "symbolic-ref", "refs/remotes/origin/HEAD")
    base = ref[len("refs/remotes/origin/"):] if code == 0 and ref.startswith("refs/remotes/origin/") else None
    ports: Dict[str, set] = {}
    for folder, port in listening or []:
        inside = [p for p in paths if _within(folder, p)]
        if inside:  # 워크트리 안에 워크트리가 있으면 안쪽 것이다
            ports.setdefault(max(inside, key=len), set()).add(port)
    prefix = os.path.basename(paths[0]) + "-"
    rows = []
    for w in trees[1:]:
        path = w["path"]
        code, status = _git(path, "status", "--porcelain")
        folder = os.path.basename(path)
        rows.append(dict(_env_check(path, script), path=path, head=w["head"], branch=w["branch"], base=base,
                         name=folder[len(prefix):] if folder.startswith(prefix) and folder != prefix else folder,
                         work=_worktree_work(path, w["branch"], base),
                         behind=_git_count(path, "HEAD..origin/HEAD"),
                         # 따라가는 브랜치는 보지 않는다. 그것이 기준 브랜치면 이미 올린 커밋도 세진다
                         ahead=_git_count(path, "HEAD", "--not", "--remotes"),
                         dirty=len(status.splitlines()) if code == 0 else None,
                         ports=None if listening is None else sorted(ports.get(path, ()))))
    _set_roles(rows)
    return {"name": name, "ok": True, "why": None, "fetched_at": _fetched_at(paths, base), "rows": rows}


def scan_worktrees(repos: List[str]) -> List[dict]:
    root = harness_plugin().get("installPath")
    script = os.path.join(root, "scripts", "worktree_files.py") if isinstance(root, str) and root else None
    listening = _listening()
    out = []
    for repo in repos:
        try:
            out.append(_scan_repo(repo, script, listening))
        except Exception as e:  # noqa: BLE001 — 레포 하나가 실패해도 다른 레포는 싣는다
            out.append({"name": os.path.basename(repo.rstrip("/")), "ok": False, "why": e.__class__.__name__,
                        "fetched_at": None, "rows": []})
    return out


def _worktree_row(row: dict, titles: Dict[str, str], gh: dict, gh_ok: bool) -> dict:
    """모은 줄에 떠 있는 트랙의 제목과 GitHub 조회 결과를 얹는다."""
    out = {k: v for k, v in row.items() if k not in ("path", "head", "branch", "base")}
    out["work"] = titles.get(row["path"]) or row["work"]
    landed = row["head"] in (gh.get("merged_heads") or [])  # 스쿼시로 머지되고 원격 브랜치가 지워져도 push한 커밋이다
    if landed:
        out["ahead"] = 0
    on_branch = bool(row["branch"]) and row["branch"] != row["base"]
    out["merged"] = on_branch and landed if landed or gh_ok or not on_branch else None
    if row["kind"] not in ("temp", "phase"):
        out["removable"] = False  # 영역 워크트리는 머지돼도 남긴다. 종류를 모르면 지워도 된다고 하지 않는다
    elif not gh_ok:
        out["removable"] = None
    else:
        out["removable"] = (out["ahead"] == 0 and out["dirty"] == 0 and any(
            c["path"] == row["path"] and c["head"] == row["head"] for c in gh["candidates"]))
    return out


def worktree_cell(got: dict, conf: Optional[dict], gh: Optional[dict], works: Dict[str, Tuple[str, Optional[str]]]) -> dict:
    """WorktreeState의 결과 → board.json의 worktrees 칸. works는 떠 있는 트랙의 이름 → (폴더, 제목).
    줄마다 그 폴더에서 도는 트랙들의 이름을 tracks에 싣는다.
    merged · removable의 None은 GitHub 조회가 실패했거나 아직 안 끝나 모르는 것이다."""
    if not (conf or {}).get("repos"):
        return {"ok": False, "why": "지휘 설정 못 읽음", "at": None, "repos": []}
    gh = gh or {}
    repos = []
    for r in got["repos"]:
        paths = [x["path"] for x in r["rows"]]
        titles: Dict[str, str] = {}
        tracks: Dict[str, List[str]] = {}
        for track, (folder, title) in works.items():
            inside = [p for p in paths if _within(folder, p)]
            if not inside:
                continue
            path = max(inside, key=len)
            tracks.setdefault(path, []).append(track)
            if title:
                titles.setdefault(path, title)
        gh_ok = bool(gh.get("ok")) and r["name"] not in (gh.get("skipped") or [])
        repos.append(dict(r, rows=[dict(_worktree_row(x, titles, gh, gh_ok), tracks=tracks.get(x["path"], [])) for x in r["rows"]]))
    return dict(got, repos=repos)


class WorktreeState:
    """워크트리 값의 마지막 결과. 화면은 이것만 그리고, 모으는 일은 뒤의 스레드가 한다."""

    def __init__(self):
        self._got: dict = {"ok": None, "why": None, "at": None, "repos": []}
        self._started: Optional[float] = None
        self._asked: Optional[List[str]] = None  # 마지막에 모은 레포들. 설정이 바뀌면 기다리지 않는다
        self._thread: Optional[threading.Thread] = None

    def model(self) -> dict:
        """worktree_cell에 넘길 값. ok는 아직 한 번도 안 끝났으면 None."""
        return self._got

    def poll(self, conf: Optional[dict], now: float) -> None:
        repos = (conf or {}).get("repos")
        if not repos or (self._thread is not None and self._thread.is_alive()):
            return
        if self._started is not None and repos == self._asked and 0 <= now - self._started < WORKTREES_EVERY_S:
            return
        self._started, self._asked = now, repos
        self._thread = threading.Thread(target=self._run, args=(repos, now), daemon=True)
        self._thread.start()

    def _run(self, repos: List[str], started: float) -> None:
        try:
            self._got = {"ok": True, "why": None, "at": started, "repos": scan_worktrees(repos)}
        except Exception as e:  # noqa: BLE001 — 뒤 모으기가 죽어도 상태판은 돈다. 실패로 보인다
            self._got = {"ok": False, "why": e.__class__.__name__, "at": started, "repos": []}


# ---- 보는 칸 (seat.py view): 터미널 앱. 메모리 지우기(trash_note) 하나만 빼고 파일을 읽기만 한다. curses 없이 직접 그린다 ----

_ANSI_TOKEN_RE = re.compile(r"\x1b\[[0-9;:?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-Z\\-_]")


def clip_ansi(line: str, width: int) -> str:
    """보이는 글자(ANSI 0칸 · 한글 2칸)가 width를 넘으면 신호는 지키며 잘라 …를 붙인다. 끝은 늘 ESC[0m."""
    parts: List[Tuple[bool, str]] = []  # (신호인가, 조각)
    pos = 0
    for m in _ANSI_TOKEN_RE.finditer(line):
        if m.start() > pos:
            parts.append((False, line[pos:m.start()]))
        parts.append((True, m.group(0)))
        pos = m.end()
    if pos < len(line):
        parts.append((False, line[pos:]))
    if sum(display_width(t) for sig, t in parts if not sig) <= width:
        return line + "\x1b[0m"
    out, used = "", 0
    for sig, t in parts:
        if sig:
            out += t
            continue
        for c in t:
            cw = display_width(c)
            if used + cw > width - 1:
                return out + "…\x1b[0m"
            out += c
            used += cw
    return out + "…\x1b[0m"


# OSC 8 링크는 칸마다 보이는 ASCII만 받는다(매개변수 칸엔 ; 없음 — 끝맺음 없는 ; 덩어리에서 시간이 제곱으로 늘지 않게)
_SAFE_KEEP_RE = re.compile(r"\x1b\[[0-9;]*m|\x1b\]8;[\x20-\x3a\x3c-\x7e]*;[\x20-\x7e]*(?:\x07|\x1b\\)")
_SAFE_DROP_RE = re.compile(
    r"\x1b\[[0-?]*[ -/]*[@-~]?"  # CSI(커서 · 화면 지우기 · 보고 요청 등)
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)?"  # OSC(클립보드 52 · 창 제목 등)
    r"|\x1b[P_^X][\s\S]*?(?:\x1b\\|$)"  # DCS · APC(그림) · PM · SOS
    r"|\x1b[\s\S]?"  # 두 글자 ESC · 홀로 남은 ESC
)
_CTRL_RE = re.compile(r"[\x00-\x1f\x7f\x80-\x9f]")  # C0 · DEL · C1(8비트 CSI · OSC · ST 등)


def safe_term(s: str) -> str:
    """바깥 글을 화면에 내기 전에 거른다: 색(SGR)과 링크(OSC 8)만 남기고 다른 신호 · 제어 글자는 지운다."""
    s = s.expandtabs(4)
    out: List[str] = []
    pos = 0
    while pos < len(s):
        i = s.find("\x1b", pos)
        if i < 0:
            out.append(_CTRL_RE.sub("", s[pos:]))
            break
        out.append(_CTRL_RE.sub("", s[pos:i]))
        keep = _SAFE_KEEP_RE.match(s, i)
        if keep:
            out.append(keep.group(0))
            pos = keep.end()
            continue
        drop = _SAFE_DROP_RE.match(s, i)
        pos = drop.end() if drop and drop.end() > i else i + 1
    return "".join(out)


_TAB_GAP_ROWS = 12  # 칸이 이보다 낮으면 탭 줄 아래 빈 줄을 두지 않는다
VIEW_POLL_S = 0.5  # 키가 없어도 이 간격으로 파일 수정 시각을 본다
VIEW_ESC_WAIT_S = 0.05  # Esc 뒤 이만큼 글자가 없으면 Esc 하나(화살표 신호와 가른다)
_VIEW_KEYS = {b"\x1b[A": "up", b"\x1b[B": "down", b"\x1b[C": "right", b"\x1b[D": "left",
              b"\x1bOA": "up", b"\x1bOB": "down", b"\x1bOC": "right", b"\x1bOD": "left",
              b"\x1b[Z": "backtab", b"\x1b[5~": "pgup", b"\x1b[6~": "pgdn", b"\t": "tab", b"\r": "enter", b"\n": "enter",
              b" ": "space", b"j": "down", b"k": "up", b"d": "d", b"x": "x", b"y": "y", b"q": "quit", b"\x03": "quit",
              **{str(d).encode(): str(d) for d in range(1, 10)}}
_VIEW_KEYS.update({han.encode(): _VIEW_KEYS[key] for han, key in  # 한글 입력 상태의 같은 글쇠(두벌식)
                   zip("ㅓㅏㅇㅌㅛㅂ", (b"j", b"k", b"d", b"x", b"y", b"q"))})
_VIEW_SEQ_RE = re.compile(rb"\x1b(?:\[[0-9;?]*[@-~]|O[@-~])")


def _char_end(buf: bytes, i: int) -> Tuple[int, bool]:
    """buf[i]에서 시작하는 UTF-8 글자 → (끝 자리, 뒤가 더 와야 하나). 깨진 바이트는 이어지는 데까지가 한 글자다."""
    size = next((n for low, high, n in ((0xC2, 0xDF, 2), (0xE0, 0xEF, 3), (0xF0, 0xF4, 4)) if low <= buf[i] <= high), 1)
    end = i + 1
    while end < min(i + size, len(buf)) and 0x80 <= buf[end] <= 0xBF:
        end += 1
    return end, end == len(buf) and end < i + size


def parse_keys(buf: bytes) -> Tuple[List[str], bytes]:
    """받은 바이트 → (키 이름들, 남은 바이트). 끝이 Esc 하나뿐이거나 글자가 덜 왔으면 남겨 둔다(뒤가 올 수 있다).
    여러 바이트 글자는 하나가 키 하나다. 「툐」처럼 합쳐진 글자는 풀지 않는다. 물음을 보기 전에 친 y로 지우지 않게 한다."""
    keys: List[str] = []
    i = 0
    while i < len(buf):
        if buf[i:i + 1] == b"\x1b":
            m = _VIEW_SEQ_RE.match(buf, i)
            if m:
                keys.append(_VIEW_KEYS.get(m.group(0), "other"))
                i = m.end()
                continue
            if i + 1 == len(buf) or (buf[i + 1:i + 2] in (b"[", b"O")
                                     and re.fullmatch(rb"[0-9;?]*", buf[i + 2:])):
                return keys, buf[i:]  # 덜 온 신호일 수 있다
            keys.append("esc")
            i += 1
            continue
        end, short = _char_end(buf, i)
        if short:
            return keys, buf[i:]
        keys.append(_VIEW_KEYS.get(buf[i:end], "other"))
        i = end
    return keys, b""


_THREAD_ID_RE = re.compile(r"msg_[0-9A-Za-z]{6,64}")
_INBOX_URL_RE = re.compile(r"http://(?:localhost|127\.0\.0\.1):[0-9]{1,5}/?")  # 이 맥의 Inbox 주소만 브라우저로 넘긴다
VIEW_MSG_S = 3.0  # 연 뒤 이만큼 지나면 「스레드 엶」을 지운다(실패 문구는 남긴다)
VIEW_OPEN_TIMEOUT_S = 5.0  # 주소 받기 · 브라우저 띄우기 각각 이보다 오래 걸리면 못 엶


class Viewer:
    """오른쪽 아래 칸(탭) 상태와 그리기. 고른 탭 · 고른 줄 · 넘겨 본 자리는 여기에만 둔다. board.json과 메모리 탭에서 고른 노트를 읽는다.
    파일을 바꾸는 예외는 하나다: 메모리 노트 하나를 휴지통에 보내고 같은 폴더 목록 파일에서 그 줄을 뺀다(trash_note)."""

    def __init__(self):
        self.state = _state_dir()
        self.board_path = os.path.join(self.state, "board.json")
        self.board: Optional[dict] = None
        self._mtime_seen: Optional[float] = -1.0
        self.row_threads: List[Optional[str]] = []  # 지난 frame의 번호 [n]마다 스레드 id
        self.tab = 0  # 고른 탭(TABS의 자리)
        self.views = [t.view() for t in TABS]  # 탭마다 고른 줄과 넘겨 본 자리
        self.message = ""
        self.stale = False  # 새 코드를 못 읽어 옛 코드로 도는 중
        self.message_until: Optional[float] = None  # 이 시각이 지나면 문구를 지운다(None이면 남긴다)

    # ── 읽기 ──
    def reload(self) -> bool:
        """board.json 수정 시각이 바뀌었으면 다시 읽는다. 돌려줌: 바뀌었나."""
        try:
            m: Optional[float] = os.path.getmtime(self.board_path)
        except OSError:
            m = None
        if m == self._mtime_seen:
            return False
        self._mtime_seen = m
        try:
            with open(self.board_path, encoding="utf-8") as f:
                data = json.load(f)
            self.board = data if isinstance(data, dict) else None
        except (OSError, ValueError):
            self.board = None
        return True

    # ── 키 ──
    def key(self, k: str) -> bool:
        """키 하나를 처리한다. 돌려줌: 끝내나. 숫자 키는 지금 탭이 번호를 보였을 때만 그 줄 스레드를 plannotator로 연다."""
        if k == "quit":
            return True
        turn = {"tab": 1, "backtab": -1}.get(k)
        view = self.views[self.tab]
        if isinstance(view, _MemoryView):
            if turn or self.board is None:
                view.leave()
            else:
                view.moves.append(k)
            if not turn:
                return False
        if turn:
            self.tab = (self.tab + turn) % len(TABS)
            self.message, self.message_until = "", None  # 앞 탭의 문구가 이 탭의 맨 아래 줄을 가리지 않게
            self.row_threads = []  # 앞 탭의 번호로 열리지 않게
        # 첫 탭은 넘기지도 고르지도 않는다. 기록이 없을 때 누른 키는 쌓지 않는다
        if self.tab and self.board is not None and not turn and k in view.keys:
            view.moves.append(k)
        if self.row_threads and k in tuple("123456789"):
            self.message, ok = self._open(int(k))
            self.message_until = time.time() + VIEW_MSG_S if ok else None
        return False

    def _open(self, n: int) -> Tuple[str, bool]:
        """그 줄 스레드를 브라우저 앞으로 띄운다. 돌려줌: (문구, 열었나).

        `plannotator inbox --open <스레드>`는 이미 열린 Inbox 창의 스레드만 바꾸고 브라우저를 앞으로 가져오지 않는다
        (2026-12-06 실측). 그래서 탭을 열지 않는 --background로 주소만 받아 macOS open으로 띄운다.
        """
        tid = self.row_threads[n - 1] if n <= len(self.row_threads) else None
        if not isinstance(tid, str) or not _THREAD_ID_RE.fullmatch(tid):
            return "열 스레드 없음", False
        for exe in ("plannotator", "open"):
            if shutil.which(exe) is None:
                return f"못 엶 · {exe} 없음", False
        try:
            cp = subprocess.run(["plannotator", "inbox", "--background"], stdin=subprocess.DEVNULL,
                                capture_output=True, text=True, timeout=VIEW_OPEN_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            return "못 엶 · Inbox 응답 없음", False
        except OSError:
            return "못 엶 · plannotator 실행 실패", False
        first = (cp.stdout or "").strip().splitlines()[:1]
        if cp.returncode != 0 or not first or not _INBOX_URL_RE.fullmatch(first[0]):
            return "못 엶 · Inbox 주소 없음", False
        url = first[0].rstrip("/") + "/#thread=" + tid
        try:
            cp = subprocess.run(["open", url], stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=VIEW_OPEN_TIMEOUT_S)
        except (subprocess.TimeoutExpired, OSError):
            return "못 엶 · 브라우저 실행 실패", False
        if cp.returncode != 0:
            return "못 엶 · 브라우저 실행 실패", False
        return "스레드 엶", True

    def flush(self) -> bool:
        """방금 그리며 지우기 물음을 띄웠거나 메모리 노트를 지웠나(실패한 것 포함). 한 번 물으면 지워진다."""
        views = [v for v in self.views if isinstance(v, _MemoryView)]
        done = any(v.flush for v in views)
        for v in views:
            v.flush = False
        return done

    # ── 그리기 ──
    def frame(self, width: int, rows: int, now: float) -> List[str]:
        model = self.board or {}
        clock = TABS[self.tab].clock(model, now)
        line, shown = tab_line(model, self.tab, width, clock)
        urgent = urgent_line(model, width, now)
        lines = [line] + ([urgent] if urgent else [])
        if rows >= _TAB_GAP_ROWS:
            lines.append("")
        if self.board is None:
            body, self.row_threads = ["상태판 기록 없음"], []
        else:
            body, self.row_threads = TABS[self.tab].draw(
                model, width, max(0, rows - len(lines)), now, self.views[self.tab], "" if shown else clock)
        lines += body
        if self.message_until is not None and now >= self.message_until:
            self.message, self.message_until = "", None
        bottom = self.message or (STALE_MSG if self.stale else "")
        if self.board is not None:
            bottom = self.message or getattr(self.views[self.tab], "notice", "") or bottom  # 물음은 다른 글에 가리지 않는다
        if bottom:
            lines = lines[:rows - 1] + [""] * (rows - 1 - len(lines)) + [bottom]
        # 화면 줄이 모두 지나는 한 곳: 바깥 글의 신호를 거른 뒤 신호는 0칸으로 세어 자른다
        lines = [clip_ansi(safe_term(l), width) for l in lines[:rows]]
        return lines + [""] * (rows - len(lines))


def _write_all(fd: int, data: bytes) -> None:
    """남은 바이트가 없을 때까지 쓴다. 신호(SIGWINCH)로 일부만 쓰이거나 끊겨도 나머지를 다시 쓴다."""
    view = memoryview(data)
    while view:
        try:
            n = os.write(fd, view)
        except InterruptedError:
            continue
        view = view[n:]


def _view_draw(fd: int, lines: List[str]) -> None:
    out = "".join(f"\x1b[{i + 1};1H\x1b[2K{line}\x1b[0m" for i, line in enumerate(lines))
    _write_all(fd, out.encode("utf-8", "replace"))


def cmd_view(a) -> int:
    fresh = SelfReload()
    while True:
        rc = _view_run(fresh)
        if rc is not None:
            return rc
        fresh.restart()


def _view_run(fresh: SelfReload) -> Optional[int]:
    """보는 칸을 돌린다. 돌려줌: 종료 코드, 새 코드로 다시 떠야 하면 None(터미널은 되돌린 뒤다)."""
    import select
    import termios
    import tty

    fin, fout = sys.stdin.fileno(), sys.stdout.fileno()
    is_tty = os.isatty(fin)
    old = termios.tcgetattr(fin) if is_tty else None
    resized = [True]

    def on_term(signum, frame):
        raise SystemExit(0)

    def on_winch(signum, frame):
        resized[0] = True

    prev_term = signal.signal(signal.SIGTERM, on_term)
    prev_winch = signal.signal(signal.SIGWINCH, on_winch)
    viewer = Viewer()
    try:
        if is_tty:
            tty.setraw(fin)
        _write_all(fout, b"\x1b[?1049h\x1b[?25l\x1b[2J")
        last: Optional[List[str]] = None
        buf = b""
        while True:
            state = fresh.check()
            if state == "reload":
                return None
            viewer.stale = state == "broken"
            changed = viewer.reload()
            size = shutil.get_terminal_size((80, 24))
            width, rows = max(10, size.columns), max(3, size.lines)
            if resized[0]:
                resized[0] = False
                last = None
                _write_all(fout, b"\x1b[2J")
            frame = viewer.frame(width, rows, time.time())
            if changed or frame != last:
                _view_draw(fout, frame)
                last = frame
            if viewer.flush() and is_tty:
                termios.tcflush(fin, termios.TCIFLUSH)  # 물음을 보기 전이나 지우는 동안 쌓인 키가 노트를 지우지 않게
                buf = b""
            try:
                ready, _, _ = select.select([fin], [], [], VIEW_POLL_S)
            except InterruptedError:
                continue
            if not ready:
                continue
            else:
                chunk = os.read(fin, 1024)
                if not chunk:
                    return 0
                buf += chunk
                keys, buf = parse_keys(buf)
            for k in keys:
                if viewer.key(k):
                    return 0
            if buf:
                more, _, _ = select.select([fin], [], [], VIEW_ESC_WAIT_S)
                if not more:  # 뒤에 글자가 없으면 Esc 하나(돌아가기). 끊긴 글자는 모르는 키다
                    k, buf = "esc" if buf[:1] == b"\x1b" else "other", b""
                    if viewer.key(k):
                        return 0
    except KeyboardInterrupt:
        return 0
    finally:
        # q · 예외 · Ctrl-C · SIGTERM 모두 터미널을 되돌린다
        try:
            _write_all(fout, b"\x1b[0m\x1b[?25h\x1b[?1049l")
        except OSError:
            pass
        if old is not None:
            termios.tcsetattr(fin, termios.TCSANOW, old)  # 출력이 막혀도 기다리지 않는다
        signal.signal(signal.SIGTERM, prev_term)
        signal.signal(signal.SIGWINCH, prev_winch)


LOCAL_CMDS = {"bar": cmd_bar, "view": cmd_view, "hold": cmd_hold}


HOLD_HELP = f"""떠 있는 트랙을 대기로 적는다. 대기 트랙은 오래 쉬어도 시간 초과로 알리거나 지휘를 깨우지 않는다.
승인 창 알림은 그대로 난다.

  seat.py hold <트랙>        대기로 적는다
  seat.py hold <트랙> --off  대기를 푼다

저절로 풀리는 때
  - 그 트랙의 새 세션을 띄웠을 때
  - 대기로 적은 뒤 한 번 쉰 칸이 다시 {HOLD_WORK_MIN}분 넘게 이어서 일할 때
    (적을 때 하고 있던 일은 세지 않는다. 상태판을 다시 켜면 쉰 것을 다시 한 번 봐야 한다)
풀리면 그때부터 시간 초과를 다시 잰다.

종료 코드: 적었거나 이미 그 상태면 0, 트랙을 못 찾거나 둘 이상이면 2(아무것도 적지 않는다)"""


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="seat.py", description="herdr 지휘 자리")
    sub = p.add_subparsers(dest="cmd", required=True)
    up = sub.add_parser("up", help="seat 워크스페이스와 지휘 · 상태판 칸을 만든다")
    tr = sub.add_parser("track", help="트랙 칸을 띄운다")
    bd = sub.add_parser("board", help="상태판")
    sub.add_parser("bar", help="탭 줄 오른쪽 한 줄(board.json만 읽는다)")
    sub.add_parser("view", help="오른쪽 칸: 탭 여섯(읽기만 한다. 메모리 탭의 노트 지우기만 예외)")
    hd = sub.add_parser("hold", help="일부러 멈춘 트랙을 대기로 적는다. 시간 초과로 지휘를 깨우지 않는다",
                        formatter_class=argparse.RawDescriptionHelpFormatter, description=HOLD_HELP)
    hd.add_argument("track", help="떠 있는 트랙의 이름(레포 이름을 뗀 짧은 이름도 된다)이나 장부 이름")
    hd.add_argument("--off", action="store_true", help="대기를 푼다")
    for sp in (up, tr, bd):
        sp.add_argument("--session")
    for sp in (up, tr):
        sp.add_argument("--cwd", default=os.getcwd())
    for sp in (up, bd):
        sp.add_argument("--conductor", default=CONDUCTOR)
        sp.add_argument("--timeout-min", type=float, default=15)
        sp.add_argument("--interval", type=float, default=2)
        sp.add_argument("--gh-interval", type=float, default=300)
    tr.add_argument("track")
    tr.add_argument("--role", required=True)
    tr.add_argument("--prompt")
    return p


def main(argv) -> int:
    argv = list(argv)
    claude_args: List[str] = []
    if "--" in argv:
        i = argv.index("--")
        argv, claude_args = argv[:i], argv[i + 1:]
    a = _parser().parse_args(argv)
    a.claude_args = claude_args
    if a.cmd in LOCAL_CMDS:  # herdr를 부르지 않아 칸 밖에서도 돈다
        return LOCAL_CMDS[a.cmd](a)
    if a.cmd == "up" and any(x in ("-n", "--name") or x.startswith("--name=") for x in claude_args):
        _warn("claude 세션 이름은 herdr 이름과 같게 seat가 준다. -n 대신 --conductor로 정한다")
        return 2
    if a.cmd == "track":
        if a.role not in ROLES:
            _warn(f"--role은 {' · '.join(ROLES)} 중 하나다: {a.role!r}")
            return 2
        full = a.track + _track_tail(a.track, a.role, a.claude_args)
        if not LONG_NAME_RE.fullmatch(full):  # 줄이면서 잘려 나갈 뒷부분의 틀린 글자도 거절한다
            _warn(f"이름 {full}이 {LONG_NAME_RE.pattern}에 맞지 않는다")
            return 2
        name = _track_name(a.track, a.role, a.claude_args)
        if not NAME_RE.fullmatch(name):
            _warn(f"이름 {name}이 {NAME_RE.pattern}에 맞지 않는다")
            return 2
    if os.environ.get("HERDR_ENV") != "1" and not a.session:
        _warn("herdr 칸 밖이다. 기본 세션을 건드리지 않으려고 --session 없이는 herdr를 부르지 않는다")
        return 2
    h = Herdr(a.session)
    try:
        return {"up": cmd_up, "track": cmd_track, "board": cmd_board}[a.cmd](h, a)
    except HerdrError as e:
        _warn(f"herdr 오류: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
