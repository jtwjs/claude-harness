#!/usr/bin/env python3
"""사용량 세기 — 대화 기록에서 최근 7일과 그 전 7일의 토큰 · 압축 · 캐시를 센다. 돈은 세지 않는다.

Usage:
    usage_tally.py --records <대화 기록 폴더> --state <상태 폴더> [--limit <초>] [--now <ISO 시각>]
    --limit은 스스로 멈추는 시간이다(기본 45). --now는 「지금」을 바꿔 끼운다(확인용. 파일의 고친 시각은 그대로 본다)

종료 코드 (0과 3만 표준 출력에 JSON 하나를 낸다. 나머지는 stderr 한 줄)
    0 다 셈 · 1 못 셈 · 2 잘못 부름 · 3 세는 중(시간이 다 됨. 다시 부르면 이어 읽는다) · 4 이미 도는 중(아무것도 안 함)

결과
    다 셈      상태 "다 셈" · 센 시각 · 읽은 바이트(이번에 읽은 양) · 못 읽은 파일 · 못 읽은 줄 · 가장 이른 답 · 최근 7일 · 그 전 · 견준 것 · 살펴볼 것
    세는 중    상태 "세는 중" · 센 시각 · 읽은 바이트 · 읽은 파일 · 전체. 덜 센 숫자는 내지 않는다
    최근 7일 · 그 전   {"부터", "까지", "토큰", "모델별": {모델: 토큰}, "압축", "처음부터 다시 읽음", "다시 쓴 비율", "서브에이전트 몫"}. 비율은 %, 나눌 것이 없으면 null
                       기록이 그 전 기간의 처음까지 닿지 않거나 그 전 기간에 답이 없으면 「그 전」은 null(모름)이다
    견준 것    [{"종류", "단위": "번" | "%", "최근 7일", "그 전", "살펴볼 것": true | false | null, "많은 세션": [{"이름", "횟수"}]}]. 「많은 세션」은 단위가 번인 둘에만 있다
    살펴볼 것  견준 것 가운데 살펴볼 것의 종류 이름들. 「그 전」이 모름이면 null
    시각은 ISO 8601이고 시간대가 있다.

상태 폴더의 파일
    usage-tally.json         마지막으로 다 센 결과. 세는 중인 결과로 덮지 않는다
    usage-tally-seen.jsonl   읽은 자리. 파일 하나를 다 읽을 때마다 한 줄을 덧붙이고, 끝날 때 새로 써서 바꾼다. 깨졌으면 버리고 처음부터 읽는다
    usage-tally.lock         잠금
    앞의 두 이름 뒤에 여덟 글자가 붙은 파일은 쓰다가 강제로 끝나 남은 것이다. 다음 실행이 지운다

읽는 꼴 (대화 기록의 키 이름은 2026-12-22에 세션 기록에서 확인함)
    세션 기록          <폴더>/<프로젝트>/<세션 id>.jsonl
    서브에이전트 기록  <폴더>/<프로젝트>/<부른 세션 id>/subagents/ 아래 *.jsonl
    답 줄    type "assistant" · timestamp · message.id · message.model · message.usage의
             input_tokens · output_tokens · cache_read_input_tokens · cache_creation_input_tokens
    압축 줄  type "system" · subtype "compact_boundary" · uuid · timestamp
    이름 줄  type "custom-title" · customTitle
    여기 적은 값만 꺼낸다. 대화 글은 결과에도 읽은 자리에도 쓰지 않는다.

세는 법
    못 읽은 줄은 최근 7일과 그 전 7일의 것만 센다. 줄의 시각을 못 읽으면 바로 앞 줄의 시각으로 보고, 그것도 없으면 센다.
    같은 답 id는 어느 파일에 있든 한 번이다. 토큰은 칸마다 큰 값, 시각은 이른 값을 쓰고, 세션 기록에 있으면 서브에이전트 기록보다 그쪽 것으로 본다.
    압축 줄도 uuid로 한 번만 센다(이어 간 세션의 기록에는 앞 기록이 베껴진다).
"""
import argparse
import fcntl
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HOUR = 3600
PERIOD = 168 * HOUR
REREAD_MIN = 20_000  # 캐시 쓰기가 이만큼이고 캐시 읽기가 0이면 처음부터 다시 읽은 것이다. 실측 한 번으로 고른 값(추정)
FLOOR = {"번": 5, "%": 5}  # 그 전 값이 이보다 작으면 이 값과 견준다. 작은 수의 2배는 우연이다(실측 없이 고른 값, 추정)
TOP = 3
FORMAT = 2  # 읽은 자리의 꼴. 바꾸면 올린다
LEFTOVER = re.compile(r"usage-tally(-seen\.jsonl|\.json)\.[a-z0-9_]{8}")  # put_file의 임시 파일 이름
TOKENS = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
IN, OUT, READ, WRITE = range(4)


class Stop(Exception):
    """이유 한 줄과 종료 코드."""

    def __init__(self, why, code=1):
        super().__init__(why)
        self.code = code


# ---- 기록 한 파일

def epoch(text) -> float:
    """ISO 시각 → epoch 초. 못 읽으면 ValueError."""
    if not isinstance(text, str):
        raise ValueError("시각이 글자가 아님")
    return datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith("Z") else text).timestamp()


def count_of(usage: dict, key: str) -> int:
    n = usage.get(key)
    if n is None:
        return 0
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError(key)
    return n


def new_entry() -> dict:
    """기록 파일 하나에서 꺼낸 값. 답은 [id, 모델, 시각, 첫 답인가, 토큰 넷], 압축은 [uuid, 시각].
    못 읽은 줄은 줄마다의 시각이다(None이면 모름). 앞 시각은 마지막으로 읽은 줄의 시각이다."""
    return {"자리": 0, "못 읽은 줄": [], "앞 시각": None, "이름": None, "이른 답": None, "답": [], "압축": []}


class Reader:
    """기록 파일 하나를 이어 읽는다."""

    def __init__(self, entry: dict):
        self.entry = entry
        self.by_id = {a[0]: a for a in entry["답"] if a[0] is not None}

    def line(self, raw: bytes) -> None:
        if not raw.strip():
            return
        try:
            x = json.loads(raw)
            self._mark(x)
            kind = x.get("type")
            if kind == "assistant":
                self._answer(x)
            elif kind == "system" and x.get("subtype") == "compact_boundary":
                key = x.get("uuid")
                self.entry["압축"].append([key if isinstance(key, str) else None, epoch(x.get("timestamp"))])
            elif kind == "custom-title" and isinstance(x.get("customTitle"), str) and x["customTitle"].strip():
                self.entry["이름"] = x["customTitle"].strip()
        except (ValueError, AttributeError, TypeError, RecursionError):  # JSON이 아니거나 답 · 압축 줄의 꼴이 다르다
            self.entry["못 읽은 줄"].append(self.entry["앞 시각"])

    def _mark(self, x: dict) -> None:
        """줄의 시각을 적어 둔다. 시각이 없거나 못 읽으면 앞 줄의 것을 그대로 쓴다."""
        try:
            self.entry["앞 시각"] = epoch(x.get("timestamp"))
        except (ValueError, OverflowError):
            pass

    def _answer(self, x: dict) -> None:
        msg = x.get("message")
        if not isinstance(msg, dict) or not isinstance(msg.get("usage"), dict):
            return
        model, key = msg.get("model"), msg.get("id")
        tokens = [count_of(msg["usage"], k) for k in TOKENS]
        if not any(tokens) or not isinstance(model, str) or not model or model.startswith("<"):  # <synthetic>: CLI가 만든 줄
            return
        at = epoch(x.get("timestamp"))
        seen = self.by_id.get(key) if isinstance(key, str) else None
        if seen:
            merge(seen, at, tokens)
        else:
            seen = [key if isinstance(key, str) else None, model, at, self.entry["이른 답"] is None, tokens]
            self.entry["답"].append(seen)
            if seen[0] is not None:
                self.by_id[key] = seen
        self.entry["이른 답"] = min(at, self.entry["이른 답"] or at)


def merge(answer: list, at: float, tokens: list) -> None:
    answer[2] = min(answer[2], at)
    answer[4] = [max(a, b) for a, b in zip(answer[4], tokens)]


def read_on(path: Path, entry: dict, deadline: float) -> tuple:
    """entry의 자리부터 이어 읽는다 → (entry, 읽은 바이트, 끝까지 읽었나). 파일이 줄었거나 바뀌었으면 처음부터. 못 열면 OSError.
    덜 쓰인 마지막 줄은 읽지 않은 것으로 두어 다음에 다시 읽는다. 시간이 다 돼도 한 줄은 읽는다."""
    with open(path, "rb") as f:
        at = entry["자리"]
        if at:
            f.seek(at - 1)
            if os.fstat(f.fileno()).st_size < at or f.read(1) not in (b"\n", b"}"):
                entry, at = new_entry(), 0
                f.seek(0)
        start, reader = at, Reader(entry)
        for raw in f:
            if not raw.endswith(b"\n"):
                try:
                    json.loads(raw)
                except (ValueError, RecursionError):
                    break
            reader.line(raw)
            at += len(raw)
            entry["자리"] = at
            if time.monotonic() >= deadline and at < os.fstat(f.fileno()).st_size:
                return entry, at - start, False
    return entry, at - start, True


# ---- 읽은 자리

class Seen:
    """읽은 자리 파일. 첫 줄은 머리, 그다음은 [기록의 상대 경로, entry]이고 같은 경로는 뒤의 것이 맞다."""

    def __init__(self, path: Path, root: str, since: float):
        self.path = path
        self.head = {"꼴": FORMAT, "폴더": root, "부터": since}  # 부터: 이보다 앞선 값은 덜어 냈다
        self.entries = {}
        try:
            self._load(root, since)
        except FileNotFoundError:
            pass
        except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError):
            self.entries = {}
        self.write()

    def _load(self, root: str, since: float) -> None:
        lines = self.path.read_bytes().split(b"\n")
        lines.pop()  # 다 쓴 줄은 줄바꿈으로 끝난다. 남은 것은 쓰다 끊긴 줄이다
        head = json.loads(lines[0])
        if head["꼴"] != FORMAT or head["폴더"] != root or head["부터"] > since:  # 이미 덜어 낸 값이 있어야 하면 처음부터
            return
        got = {}
        for raw in lines[1:]:
            name, entry = json.loads(raw)
            check_entry(entry)
            got[name] = entry
        self.entries = got

    def add(self, name: str, entry: dict) -> None:
        self.entries[name] = entry
        with open(self.path, "ab") as f:
            f.write(self._row(name, entry))

    @staticmethod
    def _row(name: str, entry: dict) -> bytes:
        return (json.dumps([name, entry], separators=(",", ":")) + "\n").encode()

    def write(self) -> None:
        put_file(self.path, json.dumps(self.head).encode() + b"\n" + b"".join(self._row(k, v) for k, v in self.entries.items()))


def check_entry(e: dict) -> None:
    """꼴이 다르면 ValueError 등을 낸다. 틀린 값이 합계에 섞이지 않게 한다."""
    ok = (set(e) == set(new_entry()) and type(e["자리"]) is int and e["자리"] >= 0
          and all(isinstance(t, (int, float, type(None))) for t in [e["앞 시각"], *e["못 읽은 줄"]])
          and isinstance(e["이름"], (str, type(None))) and isinstance(e["이른 답"], (int, float, type(None)))
          and all(isinstance(k, (str, type(None))) and isinstance(m, str) and isinstance(t, (int, float)) and isinstance(first, bool)
                  and len(tokens) == 4 and all(type(n) is int for n in tokens) for k, m, t, first, tokens in e["답"])
          and all(isinstance(k, (str, type(None))) and isinstance(t, (int, float)) for k, t in e["압축"]))
    if not ok:
        raise ValueError("읽은 자리의 꼴이 다름")


def put_file(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def drop_leftovers(folder: Path) -> None:
    """put_file이 쓰다가 강제로 끝나 남긴 임시 파일을 지운다. 잠금을 쥔 뒤에만 부른다. 못 지우면 둔다."""
    for path in folder.iterdir():
        if LEFTOVER.fullmatch(path.name):
            try:
                path.unlink()
            except OSError:
                pass


# ---- 세기

def find_records(root: Path) -> tuple:
    """(기록의 상대 경로 → (크기, 고친 시각), 못 연 폴더 수)."""
    found, closed = {}, []
    for folder, _, names in os.walk(root, onerror=closed.append):
        parts = Path(folder).relative_to(root).parts
        if len(parts) != 1 and "subagents" not in parts[2:3]:
            continue
        for name in names:
            if name.endswith(".jsonl"):
                try:
                    st = os.stat(os.path.join(folder, name))
                except OSError:  # 보는 사이 지워졌다
                    continue
                found["/".join(parts + (name,))] = (st.st_size, st.st_mtime)
    if any(Path(e.filename or "") == root for e in closed):
        raise Stop("대화 기록 폴더를 못 읽음")
    return found, len(closed)


def session_of(name: str) -> tuple:
    """기록의 상대 경로 → (세션, 서브에이전트 기록인가)."""
    parts = name.split("/")
    return f"{parts[0]}/{parts[1][:-6] if len(parts) == 2 else parts[1]}", len(parts) > 2


def folder_tail(project: str) -> str:
    """프로젝트 폴더 이름의 끝부분. 폴더 이름은 경로의 글자를 -로 바꾼 것이다. 홈 폴더 부분은 뺀다."""
    home = re.sub(r"[^A-Za-z0-9]", "-", str(Path.home()))
    if project == home or project.startswith(home + "-"):
        project = project[len(home):]
    return "-".join([w for w in project.split("-") if w][-3:]) or "이름 없음"


def gather(entries: dict) -> tuple:
    """기록마다의 값 → ([답 + 세션 · 서브에이전트인가], [(시각, 세션)] 압축). 같은 답과 같은 압축은 하나로 모은다."""
    answers, by_id, compacts, marks = [], {}, [], set()
    # 세션 기록을 먼저 본다: 서브에이전트 기록에 부른 세션의 답이 베껴져 있어도 세션의 것으로 남는다
    for name in sorted(entries, key=lambda n: (session_of(n)[1], n)):
        session, sub = session_of(name)
        for key, model, at, first, tokens in entries[name]["답"]:
            if key is not None and key in by_id:
                merge(by_id[key], at, tokens)
                continue
            row = [key, model, at, first, tokens, session, sub]
            answers.append(row)
            if key is not None:
                by_id[key] = row
        for key, at in entries[name]["압축"]:
            if key is None or key not in marks:
                marks.add(key)
                compacts.append((at, session))
    return answers, compacts


def percent(part: int, whole: int):
    return 100 * part / whole if whole else None


def stamp(t) -> str:
    return datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")


def tally(answers, compacts, start: float, end: float) -> dict:
    """[start, end)의 값. 이름에 _가 붙은 것은 결과에 싣지 않는다."""
    mine = [a for a in answers if start <= a[2] < end]
    total = [sum(a[4][i] for a in mine) for i in range(4)]
    models, compact_by, reread_by = {}, {}, {}
    for _, model, _, first, tokens, session, _ in mine:
        models[model] = models.get(model, 0) + sum(tokens)
        if not first and tokens[READ] == 0 and tokens[WRITE] >= REREAD_MIN:
            reread_by[session] = reread_by.get(session, 0) + 1
    for at, session in compacts:
        if start <= at < end:
            compact_by[session] = compact_by.get(session, 0) + 1
    asked = total[IN] + total[READ] + total[WRITE]
    return {"부터": stamp(start), "까지": stamp(end), "토큰": sum(total),
            "모델별": dict(sorted(models.items(), key=lambda m: (-m[1], m[0]))),
            "압축": sum(compact_by.values()), "처음부터 다시 읽음": sum(reread_by.values()),
            "다시 쓴 비율": percent(total[READ], asked),
            "서브에이전트 몫": percent(sum(sum(a[4]) for a in mine if a[6]), sum(total)),
            "_답": len(mine), "_다시 못 쓴 비율": percent(total[IN] + total[WRITE], asked),
            "_압축": compact_by, "_처음부터 다시 읽음": reread_by}


def compare(recent: dict, before, name_of) -> list:
    """살펴볼 것을 가르는 규칙은 여기에만 둔다: 최근 값이 「그 전 값과 바닥값 가운데 큰 것」의 2배를 넘는다."""
    out = []
    for kind, unit, key in (("압축", "번", "압축"), ("처음부터 다시 읽음", "번", "처음부터 다시 읽음"),
                            ("다시 못 쓴 비율", "%", "_다시 못 쓴 비율"), ("서브에이전트 몫", "%", "서브에이전트 몫")):
        new, old = recent[key], before[key] if before else None
        x = {"종류": kind, "단위": unit, "최근 7일": new, "그 전": old,
             "살펴볼 것": (new or 0) > 2 * max(old or 0, FLOOR[unit]) if before else None}
        if unit == "번":
            many = sorted(recent["_" + key].items(), key=lambda s: (-s[1], s[0]))[:TOP]
            x["많은 세션"] = [{"이름": name_of(s), "횟수": n} for s, n in many]
        out.append(x)
    return out


def count(root: Path, folder: Path, now: float, deadline: float) -> dict:
    cut = now // HOUR * HOUR - PERIOD  # 두 기간이 갈리는 시각
    since = cut - PERIOD
    found, closed = find_records(root)
    todo = {k: v for k, v in found.items() if v[1] >= since}  # 두 기간보다 앞서 고친 파일은 읽지 않는다
    seen = Seen(folder / "usage-tally-seen.jsonl", str(root), since)
    seen.entries = {k: v for k, v in seen.entries.items() if k in todo}
    took = done = 0
    unread = closed
    for name in sorted(todo):
        entry = seen.entries.get(name) or new_entry()
        if entry["자리"] != todo[name][0] or name not in seen.entries:
            if took and time.monotonic() >= deadline:
                continue
            try:
                entry, n, whole = read_on(root / name, entry, deadline)
            except FileNotFoundError:
                seen.entries.pop(name, None)
                done += 1
                continue
            except OSError:
                seen.entries.pop(name, None)
                unread += 1
                done += 1
                continue
            took += n
            trim(entry, since)
            if n or name not in seen.entries:
                seen.add(name, entry)
            if not whole:
                continue
        done += 1
    for entry in seen.entries.values():
        trim(entry, since)
    seen.write()
    if done < len(todo):
        return {"상태": "세는 중", "센 시각": stamp(now), "읽은 바이트": took, "읽은 파일": done, "전체": len(todo)}

    entries = seen.entries
    answers, compacts = gather(entries)
    recent = dict(tally(answers, compacts, cut, now + 1), 까지=stamp(now))
    before = tally(answers, compacts, since, cut)
    first = min((e["이른 답"] for e in entries.values() if e["이른 답"] is not None), default=None)
    # 읽지 않은 옛 파일이 있으면 기록은 그 전 기간보다 앞에서 시작했다
    reaches = len(todo) < len(found) or (first is not None and first <= since)
    if not reaches or not before["_답"]:
        before = None

    def name_of(session: str) -> str:
        own = entries.get(session + ".jsonl")
        return (own and own["이름"]) or folder_tail(session.split("/")[0])

    pairs = compare(recent, before, name_of)

    def shown(p):
        return p and {k: v for k, v in p.items() if not k.startswith("_")}

    return {"상태": "다 셈", "센 시각": stamp(now), "읽은 바이트": took, "못 읽은 파일": unread,
            "못 읽은 줄": sum(len(e["못 읽은 줄"]) for e in entries.values()), "가장 이른 답": first and stamp(first),
            "최근 7일": shown(recent), "그 전": shown(before), "견준 것": pairs,
            "살펴볼 것": [x["종류"] for x in pairs if x["살펴볼 것"]] if before else None}


def trim(entry: dict, since: float) -> None:
    """두 기간보다 앞선 값을 덜어 낸다. 시각을 모르는 못 읽은 줄은 남긴다."""
    entry["못 읽은 줄"] = [t for t in entry["못 읽은 줄"] if t is None or t >= since]
    entry["답"] = [a for a in entry["답"] if a[2] >= since]
    entry["압축"] = [c for c in entry["압축"] if c[1] >= since]


# ---- 명령

class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop(message, 2)


def main(argv) -> int:
    began = time.monotonic()
    p = _Parser(prog="usage_tally.py", allow_abbrev=False, description="사용량 세기. 결과와 종료 코드는 파일 머리 주석")
    p.add_argument("--records", required=True, metavar="폴더", help="대화 기록 폴더")
    p.add_argument("--state", required=True, metavar="폴더", help="결과와 읽은 자리를 적을 폴더")
    p.add_argument("--limit", type=float, default=45, metavar="초", help="이 시간이 지나면 읽은 데까지 적고 끝낸다")
    p.add_argument("--now", metavar="시각", help="「지금」. 시간대가 없으면 이 맥의 시간대")
    try:
        a = p.parse_args(argv)
        try:
            now = epoch(a.now) if a.now else time.time()
        except (ValueError, OverflowError):
            raise Stop(f"시각을 못 읽음: {a.now!r}", 2)
        folder = Path(a.state)
        folder.mkdir(parents=True, exist_ok=True)
        lock = os.open(str(folder / "usage-tally.lock"), os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Stop("이미 도는 중", 4)
        drop_leftovers(folder)
        got = count(Path(os.path.abspath(a.records)), folder, now, began + a.limit)
        out = json.dumps(got, ensure_ascii=False)
        if got["상태"] == "다 셈":
            put_file(folder / "usage-tally.json", out.encode("utf-8", "replace"))
        sys.stdout.buffer.write(out.encode("utf-8", "replace") + b"\n")
        return 0 if got["상태"] == "다 셈" else 3
    except Stop as e:
        print(f"usage_tally: {e}", file=sys.stderr)
        return e.code
    except OSError as e:  # 절대 경로가 든 예외 글은 쓰지 않는다
        print(f"usage_tally: 읽거나 쓰지 못함: {e.strerror or type(e).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
