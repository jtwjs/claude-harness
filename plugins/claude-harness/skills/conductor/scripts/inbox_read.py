#!/usr/bin/env python3
"""plannotator Inbox 파일 읽기. 읽기만 한다 (하네스 레포 ADR-080).

파일은 줄마다 {"v", "seq", "at", "kind", "id", "record"}다. 같은 record.id면 seq가 가장 큰 줄이 지금 값이다.
자리: CLAUDE_CONDUCTOR_INBOX(시험용) 또는 ~/.plannotator/inbox
상태판(하네스 레포 dotfiles/herdr/seat/seat.py)의 읽기를 이름과 반환 꼴 그대로 옮겼다. 더한 것은 inbox_load의 `bad` · `failed`와 스레드의 `approved_doc`이다.

설계서: 스레드마다 에이전트가 마크다운을 붙여 보낸 글 가운데 가장 늦은 글 하나만 본다(보관 줄보다 먼저 온 글은 뺀다).
  approved_doc  승인한 설계서. 그 글 뒤에 사람 글이 있거나, 그 글의 질문이 하나 이상이고 모두 닫혔다
  doc           「내 차례」 설계서. 그 밖의 경우(질문 없음 · 열린 질문 있음 · 미뤄 둔 질문 있음)
둘이 같이 있는 스레드는 없다. 미뤄 둔 질문은 상태가 closed여도 닫힌 것으로 세지 않는다.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple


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


def _file_sig(path: str) -> Optional[Tuple[int, int]]:
    try:
        st = os.stat(path)
    except OSError:
        return None
    return st.st_mtime_ns, st.st_size


def _read_lines(path: str) -> List[str]:
    try:
        # 못 읽는 바이트는 대체 글자로: 그 줄만 JSON이 아니게 되어 건너뛰고 다른 줄은 그대로 쓴다
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def inbox_question_state(record: dict, archived: bool) -> str:
    """질문 상태(plannotator 규칙 순서 그대로). 사람 몫은 open · picked."""
    def sent() -> bool:
        rev = record.get("revision") or 0
        return isinstance(rev, int) and rev > 0 and record.get("sent_revision") == rev

    if record.get("superseded_by"):
        return "superseded"
    if record.get("answered_in_reply"):
        return "answered_in_reply"
    result = record.get("action_result")
    is_action = record.get("kind") == "action"
    if is_action and isinstance(result, dict) and result.get("by") == "agent":
        return "closed"
    if archived or record.get("set_aside"):
        return "closed"
    if is_action:
        if not result:
            return "open"
        return "sent" if sent() else "picked"
    if record.get("answer") is None:
        return "open"
    return "sent" if sent() else "picked"


_INBOX_MINE = ("open", "picked")


def _question_settled(record: dict, state: str) -> bool:
    """설계서 승인으로 셀 닫힌 질문인가. 미뤄 둔 질문도 상태는 closed라 기록에서 가른다."""
    if state in _INBOX_MINE:
        return False
    by_agent = record.get("kind") == "action" and (record.get("action_result") or {}).get("by") == "agent"
    return state != "closed" or by_agent or not record.get("set_aside")


def _inbox_rows(lines) -> Tuple[Dict[str, List[dict]], int]:
    """줄들 → (record.id → seq 순 줄 목록, 깨진 줄 수). 깨진 줄: JSON 아님 · dict 아님 · record · record.id 없음."""
    rows: Dict[str, List[dict]] = {}
    bad = 0
    for line in lines:
        if not str(line).strip():
            continue
        try:
            obj = json.loads(line)
        except (ValueError, TypeError):
            bad += 1
            continue
        rec = obj.get("record") if isinstance(obj, dict) else None
        if not isinstance(rec, dict) or not rec.get("id"):
            bad += 1
            continue
        seq = obj.get("seq")
        obj["seq"] = seq if isinstance(seq, int) and not isinstance(seq, bool) else 0
        rows.setdefault(str(rec["id"]), []).append(obj)
    for v in rows.values():
        v.sort(key=lambda o: o["seq"])
    return rows, bad


def inbox_steps(lines) -> Tuple[Dict[str, dict], int]:
    """steps.jsonl 줄들 → (스레드 id → {steps, updated_at}, 못 읽은 줄 수). 스레드에 여럿이면 늦게 바뀐 것."""
    rows, bad = _inbox_rows(lines)
    out: Dict[str, dict] = {}
    for objs in rows.values():
        good = []
        for o in objs:
            steps = o["record"].get("steps")
            if (isinstance(steps, list) and o["record"].get("thread_id")
                    and all(isinstance(x, dict) and isinstance(x.get("step"), str) for x in steps)):
                good.append(o["record"])
            else:
                bad += 1
        if not good or not good[-1]["steps"]:
            continue
        rec = good[-1]
        got = {"updated_at": _utc_epoch(rec.get("updated_at")),
               "steps": [{"step": x["step"], "status": x.get("status"), "note": x.get("note"),
                          "at": _utc_epoch(x.get("at"))} for x in rec["steps"]]}
        th = str(rec["thread_id"])
        if th not in out or (got["updated_at"] or 0) >= (out[th]["updated_at"] or 0):
            out[th] = got
    return out, bad


def inbox_project(project_text, message_lines, question_lines, pull_lines) -> Tuple[Optional[dict], List[dict], int]:
    """Inbox 프로젝트 폴더 하나의 글 → (프로젝트 {name, root} 또는 None, 스레드 목록, 깨진 줄 수)."""
    proj_rows, _ = _inbox_rows(str(project_text or "").splitlines())
    project = None
    if proj_rows:
        rec = max((v[-1] for v in proj_rows.values()), key=lambda o: o["seq"])["record"]
        project = {"name": rec.get("name"), "root": rec.get("root")}
    msgs, bad_m = _inbox_rows(message_lines)
    qs, bad_q = _inbox_rows(question_lines)
    pulls, bad_p = _inbox_rows(pull_lines)

    by_thread: Dict[str, List[str]] = {}
    for mid, rows in msgs.items():
        by_thread.setdefault(str(rows[-1]["record"].get("thread_id") or mid), []).append(mid)

    archive: Dict[str, Tuple[int, Optional[float]]] = {}  # 스레드 → (보관 줄 seq, 보관 줄 시각)
    for th in by_thread:
        cur = None
        prev = None
        for o in msgs.get(th, []):
            r = o["record"].get("resolved_at")
            if prev is None and r is not None:
                cur = (o["seq"], _utc_epoch(o.get("at")))
            prev = r
        if cur is not None and prev is not None:
            archive[th] = cur

    q_of: Dict[str, List[Tuple[str, str]]] = {}  # 메시지 → [(질문 id, 상태)]
    q_info: Dict[str, dict] = {}
    for qid, rows in qs.items():
        rec = rows[-1]["record"]
        mid = str(rec.get("message_id") or "")
        if mid not in msgs:
            continue
        th = str(msgs[mid][-1]["record"].get("thread_id") or mid)
        arch = archive.get(th)
        archived = arch is not None and msgs[mid][0]["seq"] < arch[0]
        state = inbox_question_state(rec, archived)
        closed_at = None
        if state not in _INBOX_MINE:
            by_agent = rec.get("kind") == "action" and (rec.get("action_result") or {}).get("by") == "agent"
            by_archive = archived and state == "closed" and not by_agent  # 보관으로 닫힘: 보관 줄 시각
            closed_at = arch[1] if by_archive else _utc_epoch(rows[-1].get("at"))
        q_info[qid] = {"thread": th, "rec": rec, "state": state, "since": _utc_epoch(rows[0].get("at")),
                       "closed_at": closed_at}
        q_of.setdefault(mid, []).append((qid, state))

    threads: List[dict] = []
    for th, mids in by_thread.items():
        recs = [msgs[m][-1]["record"] for m in mids]
        root = msgs[th][-1]["record"] if th in msgs else {}
        mine = [(qid, i) for qid, i in q_info.items() if i["thread"] == th and i["state"] in _INBOX_MINE]
        done = [i for i in q_info.values() if i["thread"] == th and i["state"] not in _INBOX_MINE]
        opened = sorted(({"id": qid, "prompt": i["rec"].get("prompt"), "since": i["since"],
                          "stopped": bool(i["rec"].get("stopped"))} for qid, i in mine),
                        key=lambda o: (o["since"] is None, o["since"] or 0))
        closed = [i["closed_at"] for i in done if i["closed_at"] is not None]
        picked = [e for e in (_utc_epoch(i["rec"].get("picked_at")) for i in done) if e is not None]
        created = {r.get("id"): _utc_epoch(r.get("created_at")) for r in recs}
        people = [created[r.get("id")] for r in recs
                  if (r.get("author") or {}).get("kind") == "person" and created[r.get("id")] is not None]
        arch = archive.get(th)  # 보관 줄보다 먼저 온 글 · PR은 닫힌 것이다(질문과 같은 잣대). 보관 뒤에 온 것은 다시 센다
        best = None  # 가장 늦은 설계서 글 (시각, 메시지 id, 첨부 이름)
        for r in recs:
            at = created[r.get("id")]
            md = [a for a in r.get("attachments") or [] if isinstance(a, dict) and a.get("kind") == "markdown"]
            if (r.get("author") or {}).get("kind") != "agent" or not md or at is None:
                continue
            if arch is not None and msgs[str(r.get("id"))][0]["seq"] < arch[0]:
                continue
            if best is None or at > best[0]:
                best = (at, r.get("id"), md[0].get("name"))
        doc = approved = None
        if best is not None:
            at, mid, name = best
            asked = q_of.get(mid, [])
            if any(p > at for p in people) or (asked and all(_question_settled(q_info[q]["rec"], st) for q, st in asked)):
                approved = {"name": name}
            else:
                doc = {"name": name, "open": sum(1 for _, st in asked if st in _INBOX_MINE)}
        paths: List[str] = []
        for r in recs:
            for a in r.get("attachments") or []:
                p = a.get("path") if isinstance(a, dict) else None
                if isinstance(p, str) and p not in paths:
                    paths.append(p)
        prs = [dict(rows[-1]["record"], archived=arch is not None and rows[0]["seq"] < arch[0])
               for rows in sorted(pulls.values(), key=lambda v: v[0]["seq"])
               if rows[-1]["record"].get("thread_id") == th and not rows[-1]["record"].get("removed_at")]  # 스레드에서 뺀 PR도 줄은 남는다
        lasts = [e for e in created.values() if e is not None]
        threads.append({
            "id": th,
            "name": str(root.get("thread_name") or root.get("subject") or ""),
            "last_at": max(lasts) if lasts else None,
            "archived": th in archive,
            "open": opened,
            "closed_at": max(closed) if closed else None,
            "picked": picked,
            "doc": doc,
            "approved_doc": approved,
            "pulls": [{"ref": p.get("pull"), "title": p.get("title"), "state": p.get("state"), "head": p.get("head"),
                       "archived": p["archived"]}
                      for p in prs],
            "paths": paths,
        })
    return project, threads, bad_m + bad_q + bad_p


_INBOX_FILES = ("project.json", "messages.jsonl", "questions.jsonl", "pulls.jsonl")
_INBOX_STEPS = "steps.jsonl"  # 체크리스트. 없는 것과 못 읽은 것을 갈라야 해서 따로 읽는다


def _load_steps(path: str) -> Tuple[Dict[str, dict], int, bool]:
    """steps.jsonl → (스레드마다 체크리스트, 못 읽은 줄 수, 파일을 못 읽었나). 파일이 없으면 빈 값."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return (*inbox_steps(f.read().split("\n")), False)
    except FileNotFoundError:
        return {}, 0, False
    except OSError:
        return {}, 0, True


def _inbox_dir() -> str:
    return os.environ.get("CLAUDE_CONDUCTOR_INBOX") or os.path.expanduser("~/.plannotator/inbox")


def _unreadable(path: str) -> bool:
    """있는데 못 여는 파일. _read_lines는 이것을 빈 파일처럼 다룬다."""
    try:
        with open(path, "rb"):
            return False
    except FileNotFoundError:
        return False
    except OSError:
        return True


def inbox_load(root: str, cache: dict) -> dict:
    """Inbox 폴더 → {ok, url, projects: [{dir, project, threads, bad, steps, steps_bad, steps_failed}], bad, failed}. 파일이 그대로인 폴더는 cache의 지난 결과를 쓴다.
    프로젝트의 bad는 그 폴더의 못 읽은 줄 수다. failed는 통째로 못 읽은 폴더(꼴이 틀림 · 파일을 못 엶 · 어느 레포 것인지 모름) 이름이다.
    inbox.json은 url만 꺼낸다(토큰 등 다른 칸은 돌려주지 않는다). 아무 파일도 쓰지 않는다."""
    base = os.path.join(root, "projects")
    try:
        names = sorted(n for n in os.listdir(base) if os.path.isdir(os.path.join(base, n)))
    except OSError:
        return {"ok": False, "url": None, "projects": [], "bad": 0, "failed": []}
    url = None
    try:
        with open(os.path.join(root, "inbox.json"), encoding="utf-8") as f:
            info = json.load(f)
        if isinstance(info, dict) and isinstance(info.get("url"), str):
            url = info["url"]
    except (OSError, ValueError):
        pass
    projects: List[dict] = []
    bad = 0
    failed: List[str] = []
    for name in names:
        d = os.path.join(base, name)
        sig = tuple(_file_sig(os.path.join(d, f)) for f in _INBOX_FILES + (_INBOX_STEPS,))
        hit = cache.get(name)
        if hit is None or hit[0] != sig:
            try:
                with open(os.path.join(d, "project.json"), encoding="utf-8", errors="replace") as f:
                    ptext = f.read()
            except OSError:
                ptext = ""
            try:
                got: Optional[tuple] = inbox_project(ptext, *(_read_lines(os.path.join(d, f))
                                                              for f in _INBOX_FILES[1:]))
            except Exception:  # noqa: BLE001 — 꼴이 틀린 레코드: 그 폴더만 건너뛴다(파일이 바뀌면 다시 읽는다)
                got = None
            steps = _load_steps(os.path.join(d, _INBOX_STEPS))
            hit = cache[name] = (sig, got, steps)
        if hit[1] is None:
            bad += 1
            failed.append(name)
            continue
        project, threads, n = hit[1]
        if not (project or {}).get("root") or any(_unreadable(os.path.join(d, f)) for f in _INBOX_FILES):
            failed.append(name)
        projects.append({"dir": name, "project": project, "threads": threads, "bad": n,
                         "steps": hit[2][0], "steps_bad": hit[2][1], "steps_failed": hit[2][2]})
        bad += n
    for gone in [k for k in cache if k not in names]:
        del cache[gone]
    return {"ok": True, "url": url, "projects": projects, "bad": bad, "failed": failed}
