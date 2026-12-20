#!/usr/bin/env python3
"""지휘 장부 — 지휘가 일이 생길 때 한 번만 적는 파일 (하네스 레포 ADR-080, 2026-12-20).

파일: <지휘 자리>/ledger.jsonl. 한 줄이 JSON 하나다. 덧붙이기만 하고, 있는 줄은 고치거나 지우지 않는다.
다른 곳에 주인이 있는 사실(할 일 상태 · PR 상태 · 열린 질문)은 적지 않는다.

칸 (빈 칸은 쓰지 않는다)
    번호        1부터. 「가장 큰 번호」와 「전체 줄 수」 중 큰 것 + 1 (깨진 줄이 쓰던 번호를 다시 쓰지 않는다)
    시각        ISO 8601, 초까지, 시간대 포함
    종류        부탁 · 트랙 · 막힘 · 판정 · 약속
    트랙        트랙 이름 [a-z0-9][a-z0-9-]*
    글          한 줄
    할 일 노트  세컨드브레인(conductor.json secondBrain.path) 기준 상대 경로, `.md` 없이
    링크        목록. 트랙 줄은 owner/repo
    날짜        YYYY-MM-DD
    닫는 줄     이 줄이 닫는 줄의 번호. 닫는 줄의 종류와 트랙은 닫히는 줄과 같다
    할 일 처리  트랙을 닫는 줄에만. dropped = 그만둠(장부만 닫음)

깨진 줄: JSON 객체가 아니거나, 번호 · 종류 · 시각을 못 읽거나, 다른 칸의 꼴이 위와 다르거나, 여는 줄에 글이 없는 줄.
    사람이 손으로 고치다 틀린 줄도 여기 든다. 그대로 두고 따로 센다.
잠금: 지휘 폴더에 flock을 건다. 장부 파일에 걸면 거부된 명령이 빈 장부를 만든다.

Usage:
    track_ledger.py add <부탁|트랙|막힘|판정|약속> "<글>" [--track T] [--todo <노트 경로>] [--link L …]
                                                  [--date YYYY-MM-DD] [--at <시각>]
    track_ledger.py close <번호> ["<글>"]           # 부탁 · 막힘 · 약속
    track_ledger.py close <번호> --dropped "<이유>"  # 그만둔 트랙
    track_ledger.py state [--json]                 # 지금 상태. 어디서 불러도 된다
    --at은 이미 있던 일을 옮겨 적을 때 쓴다. 시간대가 없으면 이 맥의 시간대로 읽는다

state가 읽는 주인: Inbox(inbox_read.py) · GitHub(gh, CLAUDE_CONDUCTOR_GH로 바꿔 끼움) · 세컨드브레인의 할 일 노트 · <지휘 자리>/misses.md.
    「막힌 것」 · 「내 차례」를 가르는 규칙은 build_state에만 둔다. 주인 하나를 못 읽으면 그 칸만 「모름」이다.
    --json은 {"장부": …, "<칸 이름>": {"ok", "why", "items"}, …}. 장부가 없거나 못 읽으면 "장부"만 있다.

쓰는 명령은 지휘 자리에서만 돈다.
종료 코드: 0 됨 · 1 남은 것이 있거나 못 씀 · 2 잘못 부름. 이유는 stderr 한 줄.
"""
import argparse
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import unicodedata
from datetime import date, datetime
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import conductor  # noqa: E402
import inbox_read  # noqa: E402

KINDS = ("부탁", "트랙", "막힘", "판정", "약속")
TRACK_RE = re.compile(r"[a-z0-9][a-z0-9-]*")
REPO_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+")


class Stop(Exception):
    """이유 한 줄과 종료 코드."""

    def __init__(self, why, code=2):
        super().__init__(why)
        self.code = code


# ---- 읽기

def parse_time(text) -> datetime:
    """ISO 시각 → 시간대 있는 datetime. 못 읽으면 ValueError."""
    if not isinstance(text, str):
        raise ValueError("시각이 글자가 아님")
    if text.endswith("Z"):  # python 3.9는 Z를 못 읽는다
        text = text[:-1] + "+00:00"
    t = datetime.fromisoformat(text)
    try:
        return t if t.tzinfo else t.astimezone()
    except OverflowError as e:
        raise ValueError(str(e))


def _is_number(n) -> bool:
    return isinstance(n, int) and not isinstance(n, bool) and n >= 1


def is_date(text) -> bool:
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text, re.ASCII):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


def _is_text(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


_CELLS = {"트랙": lambda v: isinstance(v, str) and bool(TRACK_RE.fullmatch(v)), "글": _is_text, "할 일 노트": _is_text,
          "링크": lambda v: isinstance(v, list) and all(_is_text(x) for x in v), "날짜": is_date, "닫는 줄": _is_number,
          "할 일 처리": _is_text, "옛 상태": _is_text}


def _parse_row(raw: bytes):
    """장부 한 줄 → dict. 깨진 줄이면 None."""
    try:
        row = json.loads(raw.decode("utf-8"))
        if not isinstance(row, dict) or not _is_number(row.get("번호")) or row.get("종류") not in KINDS:
            return None
        parse_time(row.get("시각"))
        json.dumps(row, ensure_ascii=False).encode("utf-8")  # 짝 없는 서로게이트는 나중에 출력에서 터진다
    except (ValueError, TypeError, RecursionError):
        return None
    if any(k in row and not ok(row[k]) for k, ok in _CELLS.items()):
        return None
    if "닫는 줄" not in row and ("글" not in row or (row["종류"] in ("트랙", "막힘") and "트랙" not in row)):
        return None
    return row


def _read_bytes(path) -> bytes:
    try:
        return Path(path).read_bytes()
    except FileNotFoundError:
        return b""


def _parse(data: bytes):
    lines = data.split(b"\n")
    if not lines[-1]:
        lines.pop()
    rows, bad = [], []
    for i, raw in enumerate(lines, 1):
        row = _parse_row(raw)
        if row is None:
            bad.append((i, raw.decode("utf-8", "replace")))
        else:
            rows.append(row)
    return rows, bad


def read_ledger(path):
    """(rows, bad). bad는 (행 번호, 원문) 목록. 파일이 없으면 둘 다 빈 목록이고, 있는데 못 읽으면 OSError."""
    return _parse(_read_bytes(path))


def _closed_numbers(rows) -> set:
    return {r["닫는 줄"] for r in rows if "닫는 줄" in r}


def open_rows(rows) -> list:
    """아직 안 닫은 줄. 닫는 줄 자신과 판정은 뺀다."""
    closed = _closed_numbers(rows)
    return [r for r in rows if "닫는 줄" not in r and r["종류"] != "판정" and r["번호"] not in closed]


# ---- 쓰기

class Ledger:
    """`with Ledger(path) as led:` 안에서 잠금을 쥔다. 확인과 쓰기를 같은 잠금 안에서 한다."""

    def __init__(self, path):
        self.path = Path(path)

    def __enter__(self):
        self._lock = os.open(str(self.path.parent), os.O_RDONLY)
        try:
            fcntl.flock(self._lock, fcntl.LOCK_EX)
            self.rows, self.bad = read_ledger(self.path)
        except BaseException:
            os.close(self._lock)
            raise
        return self

    def __exit__(self, *exc):
        os.close(self._lock)

    def append(self, row: dict) -> dict:
        """번호를 정해 한 번의 write로 덧붙인다. 적은 줄을 돌려준다. 못 쓰면 OSError."""
        data = _read_bytes(self.path)
        rows, bad = _parse(data)
        number = max([len(rows) + len(bad)] + [r["번호"] for r in rows]) + 1
        row = {"번호": number, **{k: v for k, v in row.items() if v not in (None, "", [])}}
        out = (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
        if data and not data.endswith(b"\n"):
            out = b"\n" + out
        fd = os.open(str(self.path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            if os.write(fd, out) != len(out):
                raise OSError("한 줄을 다 쓰지 못함")
        finally:
            os.close(fd)
        self.rows, self.bad = rows + [row], bad
        return row


# ---- 인자 확인

def ledger_path() -> Path:
    """쓰는 명령의 장부 자리. 지휘 자리가 아니면 멈춘다."""
    if not conductor.is_seat(os.getcwd()):
        raise Stop("지휘 자리가 아니라 장부에 쓰지 않음")
    return conductor.seat() / "ledger.jsonl"


def now() -> datetime:
    return datetime.now().astimezone()


def stamp(t: datetime) -> str:
    return t.isoformat(timespec="seconds")


def one_line(text: str, what: str) -> str:
    text = text.strip(" \t")
    if not text.strip():
        raise Stop(f"{what}이 비었음")
    if text.splitlines() != [text]:
        raise Stop(f"{what}에 줄바꿈이 있음")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise Stop(f"{what}에 읽을 수 없는 글자가 있음")
    return text


def vault():
    """세컨드브레인 폴더의 실제 경로. 설정에 없으면 None."""
    brain = (conductor.load() or {}).get("secondBrain")
    p = brain.get("path") if isinstance(brain, dict) else None
    return Path(os.path.expanduser(p)).resolve() if isinstance(p, str) and p.strip() else None


def note_file(rel) -> Path:
    """장부의 할 일 노트 칸 → 실제 파일. 세컨드브레인 밖이거나 없으면 멈춘다."""
    root = vault()
    if root is None:
        raise Stop("지휘 설정에 secondBrain.path가 없어 할 일 노트를 확인할 수 없음")
    rel = PurePosixPath(rel)
    if rel.is_absolute() or ".." in rel.parts or not rel.name:
        raise Stop("할 일 노트는 세컨드브레인 기준 상대 경로여야 함")
    real = Path(f"{root / rel}.md").resolve()
    if root not in real.parents:
        raise Stop("할 일 노트가 세컨드브레인 밖을 가리킴")
    if not real.is_file():
        raise Stop(f"할 일 노트가 없음: {rel}.md")
    return real


def todo_path(text: str) -> str:
    """--todo 값 → 장부에 적을 상대 경로(`.md` 없이)."""
    text = one_line(text, "할 일 노트 경로")
    rel = PurePosixPath(text[:-3] if text.endswith(".md") else text)
    note_file(rel)
    return str(rel)


def at_time(text) -> datetime:
    if text is None:
        return now()
    try:
        t = parse_time(text)
    except ValueError:
        raise Stop(f"시각을 읽을 수 없음: {text!r}")
    if t > now():
        raise Stop(f"시각이 미래임: {text}")
    return t


def due_date(text):
    if text is None:
        return None
    if not is_date(text):
        raise Stop(f"날짜는 YYYY-MM-DD여야 함: {text!r}")
    return text


# ---- 주인에게서 읽기

GH_TIMEOUT_S = 5
OWNERS_TIMEOUT_S = 8  # 시작 훅이 10초를 준다
PR_LIMIT = 100
STATUSES = ("🧊 cold", "🔥 fire", "💤 pause", "✅ done")


def gather(jobs: dict) -> dict:
    """{이름: 함수} → {이름: (값, None) 또는 (None, 못 읽은 이유)}. 모두 동시에 돌고, 늦은 것은 기다리지 않고 못 읽음으로 둔다."""
    done = {}

    def work(key, fn):
        try:
            done[key] = (fn(), None)
        except (Stop, OSError) as e:
            done[key] = (None, str(e))
        except Exception as e:  # noqa: BLE001 — 주인 하나의 실패가 다른 칸을 막지 않게
            done[key] = (None, f"{type(e).__name__}: {e}")

    threads = [threading.Thread(target=work, args=j, daemon=True) for j in jobs.items()]
    end = time.monotonic() + OWNERS_TIMEOUT_S
    for t in threads:
        t.start()
    for t in threads:
        t.join(max(0, end - time.monotonic()))
    return {k: done.get(k, (None, "시간 초과")) for k in jobs}


def read_inbox() -> dict:
    """지휘 자리와 대상 레포의 Inbox → {"threads": 보관 안 한 스레드 포함 모두, "bad": 못 읽은 줄 수, "failed": 못 읽은 폴더 수}."""
    got = inbox_read.inbox_load(inbox_read._inbox_dir(), {})
    if not got["ok"]:
        raise Stop("Inbox를 못 읽음")
    mine = {os.path.realpath(str(p)) for p in conductor.repos() + [conductor.seat()]}
    roots = {p["dir"]: (p["project"] or {}).get("root") for p in got["projects"]}
    projects = [p for p in got["projects"]
                if isinstance(roots[p["dir"]], str) and os.path.realpath(roots[p["dir"]]) in mine]
    names = {p["dir"] for p in projects}
    # 다른 레포의 폴더라고 확인된 것만 뺀다. 누구 것인지 모르면 못 읽은 폴더로 센다
    failed = [n for n in got["failed"] if n in names or not isinstance(roots.get(n), str) or not roots[n]]
    return {"threads": [t for p in projects for t in p["threads"]], "bad": sum(p["bad"] for p in projects),
            "failed": len(failed)}


def read_prs(repo: str) -> list:
    """레포의 최근 PR 목록. 실패하면 Stop."""
    args = [os.environ.get("CLAUDE_CONDUCTOR_GH") or "gh", "pr", "list", "-R", repo, "--state", "all",
            "--limit", str(PR_LIMIT), "--json", "number,state,headRefName,createdAt,mergedAt,url"]
    p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=GH_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)  # gh가 띄운 자식까지 끝낸다
        p.wait()
        raise Stop("gh 시간 초과")
    if p.returncode != 0:
        raise Stop("gh 실패")
    prs = json.loads(out.decode("utf-8"))
    for x in prs:
        x["_created"] = parse_time(x["createdAt"])
        x["_name"] = x["headRefName"].split("/")[-1]
        x["number"], x["state"] = int(x["number"]), str(x["state"])
    return prs


def track_prs(track: str, since: datetime, repos, owners: dict):
    """(트랙의 PR 목록, 못 읽은 이유 또는 None). 브랜치 마지막 낱말이 트랙 이름으로 시작하고, 트랙을 연 뒤에 만든 것."""
    if not repos:
        return [], "레포를 안 적음"
    found, why = [], None
    for repo in repos:
        prs, bad = owners[("gh", repo)]
        if bad:
            why = bad
            continue
        if len(prs) >= PR_LIMIT and min(x["_created"] for x in prs) >= since:
            why = f"PR이 {PR_LIMIT}개를 넘어 다 못 봄"
        found += [{"레포": repo, "번호": x["number"], "상태": x["state"], "브랜치": x["headRefName"], "주소": x.get("url")}
                  for x in prs if x["_created"] >= since
                  and (x["_name"] == track or x["_name"].startswith(track + "-"))]
    return sorted(found, key=lambda x: (x["레포"], x["번호"])), why


def note_status(text: str) -> str:
    """할 일 노트 글 → 머리(`---` 사이)의 status. 네 값 밖이면 Stop."""
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        raise Stop("노트에 머리가 없음")
    ends = [i for i, x in enumerate(lines[1:], 1) if x.rstrip() == "---"]
    found = [x[len("status:"):].strip().strip("\"'").strip() for x in lines[1:ends[0] if ends else 1]
             if x.startswith("status:")]
    if len(found) != 1 or found[0] not in STATUSES:
        raise Stop("노트의 status를 못 읽음")
    return found[0]


def read_misses(path) -> int:
    """놓친 것 원장 「## 원장」 표에서 안 닫힌 원인의 수. 표를 못 찾거나 칸이 어긋나면 Stop."""
    rows, inside = [], False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if rows:
                break
            inside = line[3:].strip().startswith("원장")
        elif inside and line.lstrip().startswith("|"):
            rows.append([c.strip().strip("*").strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]])
        elif rows:
            break
    if len(rows) < 2 or "상태" not in rows[0] or any(len(r) != len(rows[0]) for r in rows):
        raise Stop("misses.md의 원장 표를 못 읽음")
    at = rows[0].index("상태")
    return sum(1 for r in rows[2:] if r[at].startswith(("열림", "다시 열림")))


# ---- 상태

def _cell(items=(), why=None) -> dict:
    return {"ok": why is None, "why": why, "items": list(items)}


def build_state(rows, bad, seat: Path, today: str) -> dict:
    """장부와 주인들 → 칸마다 {"ok", "why", "items"}. 상태를 가르는 규칙은 여기에만 둔다."""
    opened = open_rows(rows)
    tracks = [r for r in opened if r["종류"] == "트랙"]
    jobs = {"inbox": read_inbox, "misses": lambda: read_misses(seat / "misses.md")}
    for r in tracks:
        for repo in r.get("링크", []):
            jobs[("gh", repo)] = lambda repo=repo: read_prs(repo)
        if "할 일 노트" in r:
            jobs[("note", r["할 일 노트"])] = lambda rel=r["할 일 노트"]: note_status(
                note_file(rel).read_text(encoding="utf-8-sig"))
    owners = gather(jobs)

    def plain(r):
        return {k: r[k] for k in ("번호", "트랙", "글", "날짜") if k in r}

    inbox, why = owners["inbox"]
    asks = [{"스레드": t["id"], "이름": t["name"], "질문": len(t["open"])}
            for t in (inbox or {}).get("threads", []) if t["open"] and not t["archived"]]
    if inbox and inbox["failed"]:
        why = f"Inbox 폴더 {inbox['failed']}개를 못 읽음"
    running = []
    for r in tracks:
        prs, pr_why = track_prs(r["트랙"], parse_time(r["시각"]), r.get("링크", []), owners)
        if "할 일 노트" in r:
            status, todo_why = owners[("note", r["할 일 노트"])]
            todo = _cell([{"노트": r["할 일 노트"], "상태": status}] if status else [], todo_why)
        else:
            todo = _cell()
        running.append({**plain(r), "PR": _cell(prs, pr_why), "할 일": todo})
    promises = [r for r in opened if r["종류"] == "약속"]
    dated = sorted((plain(r) for r in promises if "날짜" in r), key=lambda x: (x["날짜"], x["번호"]))
    misses, misses_why = owners["misses"]
    unread = [{"어디": "ledger.jsonl", "개수": len(bad), "행": [n for n, _ in bad]}] if bad else []
    if inbox and inbox["bad"]:
        unread.append({"어디": "Inbox", "개수": inbox["bad"]})
    return {
        "장부": {"ok": True, "why": None, "있음": True, "오늘": today},
        "내 차례": _cell(asks, why),
        "막힌 것": _cell(plain(r) for r in opened if r["종류"] == "막힘"),
        "날짜 지남": _cell(dict(x, 오늘=x["날짜"] == today) for x in dated if x["날짜"] <= today),
        "도는 트랙": _cell(running),
        "남은 부탁": _cell(plain(r) for r in opened if r["종류"] == "부탁"),
        "놓친 것": _cell([] if misses_why else [{"열린 원인": misses}], misses_why),
        "다음 약속": _cell([x for x in dated if x["날짜"] > today] + [plain(r) for r in promises if "날짜" not in r]),
        "볼트에 덜 적음": _cell(),
        "못 읽은 줄": _cell(unread),
    }


SHOW = 5
TEXT_MAX = 60
INDENT = 11
PR_STATES = {"OPEN": "열림", "MERGED": "머지됨", "CLOSED": "닫힘"}


def clean(text: str) -> str:
    """화면에 낼 글: 제어 문자와 줄바꿈은 빈칸으로, 60자에서 자른다."""
    text = "".join(" " if unicodedata.category(c) in ("Cc", "Zl", "Zp") else c for c in str(text)).strip()
    return text if len(text) <= TEXT_MAX else text[:TEXT_MAX - 1] + "…"


def _track_line(x: dict) -> str:
    parts, unknown = [x["트랙"]], []
    many = len({p["레포"] for p in x["PR"]["items"]}) > 1
    prs = [f"{p['레포'] if many else ''}#{p['번호']} {PR_STATES.get(p['상태'], clean(p['상태']))}" for p in x["PR"]["items"]]
    if prs:
        parts.append("PR " + " · ".join(prs[:SHOW]) + (f" 외 {len(prs) - SHOW}개" if len(prs) > SHOW else ""))
    elif x["PR"]["ok"]:
        parts.append("PR 못 찾음")
    if not x["PR"]["ok"]:
        unknown.append("PR 모름")
    if not x["할 일"]["ok"]:
        unknown.append("할 일 모름")
    else:
        parts.append(f"할 일 {x['할 일']['items'][0]['상태'].split()[0]}" if x["할 일"]["items"] else "할 일 노트 없음")
    return " · ".join(parts) + (f" ({' · '.join(unknown)})" if unknown else "")


def _short_date(day: str, today: str) -> str:
    return day[5:] if day[:4] == today[:4] else day


def render_state(state: dict) -> str:
    """사람용 글. 여기서는 다시 판정하지 않는다."""
    if not state["장부"]["ok"]:
        return f"[지휘 장부] 못 읽음: {clean(state['장부']['why'])}"
    if not state["장부"]["있음"]:
        return "[지휘 장부] 아직 없음"
    today = state["장부"]["오늘"]

    def note(x):
        head = f"{x['트랙']}: " if "트랙" in x else ""
        return f"{head}{clean(x['글'])} (#{x['번호']})"

    def due(x):
        return f"{_short_date(x['날짜'], today)}{' 오늘' if x.get('오늘') else ''} {note(x)}"

    def unread(x):
        rows = x.get("행") or []
        more = " …" if len(rows) > SHOW else ""
        return f"{x['개수']} ({x['어디']}{' ' + ', '.join(map(str, rows[:SHOW])) + more + '행' if rows else ''})"

    show = {"내 차례": lambda x: f"{clean(x['이름']) or '(이름 없음)'} {x['질문']} (Inbox)", "막힌 것": note, "날짜 지남": due,
            "도는 트랙": _track_line, "남은 부탁": note, "놓친 것": lambda x: f"열린 원인 {x['열린 원인']}", "다음 약속": due,
            "볼트에 덜 적음": lambda x: f"{x['트랙']} ({x['빠진 것']})", "못 읽은 줄": unread}
    out = ["[지휘 장부]"]
    for name, line in show.items():
        cell = state[name]
        items, tail = cell["items"], ""
        if name == "다음 약속":
            undated = [x for x in items if "날짜" not in x]
            items = [x for x in items if "날짜" in x]
            tail = f"날짜 없는 것 {len(undated)}개" if undated else ""
        lines = [line(x) for x in items[:SHOW]]
        if len(items) > SHOW:
            lines.append(f"외 {len(items) - SHOW}개")
        if tail:
            lines = lines[:-1] + [f"{lines[-1]} · {tail}"] if lines else [tail]
        if not cell["ok"]:
            lines.append(f"모름 ({clean(cell['why'])})")
        if not lines:
            if name in ("볼트에 덜 적음", "못 읽은 줄"):  # 있을 때만 보이는 줄
                continue
            lines = ["없음"]
        width = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in name)
        out.append(name + " " * max(2, INDENT - width) + lines[0])
        out += [" " * INDENT + x for x in lines[1:]]
    return "\n".join(out)


# ---- 명령

def cmd_add(a) -> int:
    path = ledger_path()
    if a.track is not None and not TRACK_RE.fullmatch(a.track):
        raise Stop(f"트랙 이름은 소문자 · 숫자 · - 만 됨: {a.track!r}")
    if a.kind in ("트랙", "막힘") and a.track is None:
        raise Stop(f"{a.kind}에는 --track이 있어야 함")
    links = [one_line(x, "링크") for x in a.link]
    if a.kind == "트랙":
        for x in links:
            if not REPO_RE.fullmatch(x):
                raise Stop(f"트랙의 링크는 owner/repo여야 함: {x!r}")
    row = {"시각": stamp(at_time(a.at)), "종류": a.kind, "트랙": a.track, "글": one_line(a.text, "글"),
           "할 일 노트": todo_path(a.todo) if a.todo is not None else None,
           "링크": links, "날짜": due_date(a.date)}
    with Ledger(path) as led:
        if a.kind == "트랙":
            for r in open_rows(led.rows):
                if r["종류"] == "트랙" and r.get("트랙") == a.track:
                    raise Stop(f"트랙 {a.track}은 이미 열려 있음 (#{r['번호']})")
        row = led.append(row)
    print(f"#{row['번호']} {a.kind} 적음")
    if a.kind == "트랙" and not links:
        print("레포를 안 적어 PR은 모름으로 보인다 (--link owner/repo)")
    return 0


def cmd_close(a) -> int:
    path = ledger_path()
    if a.text is not None and a.dropped is not None:
        raise Stop("글과 --dropped는 같이 쓰지 않음")
    text = one_line(a.text, "글") if a.text is not None else None
    dropped = one_line(a.dropped, "이유") if a.dropped is not None else None
    with Ledger(path) as led:
        row = next((r for r in led.rows if r["번호"] == a.number), None)
        if row is None:
            raise Stop(f"#{a.number} 줄이 없음" + (f" (못 읽은 줄 {len(led.bad)})" if led.bad else ""))
        kind = row["종류"]
        if "닫는 줄" in row:
            raise Stop(f"#{a.number}은 닫는 줄이라 닫지 않음")
        if kind == "판정":
            raise Stop(f"#{a.number}은 판정이라 닫지 않음")
        if a.number in _closed_numbers(led.rows):
            raise Stop(f"#{a.number}은 이미 닫힘")
        if kind == "트랙" and dropped is None:
            raise Stop(f"트랙은 done으로 끝낸다. 그만뒀으면 close {a.number} --dropped \"<이유>\"")
        if kind != "트랙" and dropped is not None:
            raise Stop(f"--dropped는 트랙에만 씀 (#{a.number}은 {kind})")
        new = led.append({"시각": stamp(now()), "종류": kind, "트랙": row.get("트랙"), "글": dropped or text,
                          "닫는 줄": a.number, "할 일 처리": "dropped" if dropped else None})
    print(f"#{a.number} {kind} 닫음 (#{new['번호']})")
    return 0


def cmd_state(a) -> int:
    seat = conductor.seat()
    if seat is None:
        raise Stop("지휘 설정에 지휘 자리가 없음")
    try:
        rows, bad = _parse((seat / "ledger.jsonl").read_bytes())
    except FileNotFoundError:
        state = {"장부": {"ok": True, "why": None, "있음": False}}
    except OSError as e:
        state = {"장부": {"ok": False, "why": e.strerror or str(e), "있음": True}}
    else:
        state = build_state(rows, bad, seat, now().date().isoformat())
    print(json.dumps(state, ensure_ascii=False) if a.json else render_state(state))
    return 0 if state["장부"]["ok"] else 1


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop(message)


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(prog="track_ledger.py", allow_abbrev=False, description="지휘 장부. 꼴과 종료 코드는 파일 머리 주석")
    sub = p.add_subparsers(dest="cmd", metavar="<명령>", required=True)

    c = sub.add_parser("add", allow_abbrev=False, help="한 줄 적는다")
    c.add_argument("kind", choices=KINDS, metavar="종류", help=" · ".join(KINDS))
    c.add_argument("text", metavar="글")
    c.add_argument("--track", help="트랙 이름 (트랙 · 막힘은 필수)")
    c.add_argument("--todo", help="할 일 노트. 세컨드브레인 기준 상대 경로")
    c.add_argument("--link", action="append", default=[], help="여러 번 쓸 수 있다. 트랙은 owner/repo")
    c.add_argument("--date", help="YYYY-MM-DD")
    c.add_argument("--at", help="이미 있던 일의 시각")
    c.set_defaults(run=cmd_add)

    c = sub.add_parser("close", allow_abbrev=False, help="부탁 · 막힘 · 약속을 닫는다")
    c.add_argument("number", type=int, metavar="번호")
    c.add_argument("text", nargs="?", metavar="글")
    c.add_argument("--dropped", metavar="이유", help="그만둔 트랙을 장부에서만 닫는다")
    c.set_defaults(run=cmd_close)

    c = sub.add_parser("state", allow_abbrev=False, help="지금 상태를 보인다")
    c.add_argument("--json", action="store_true", help="화면용 데이터")
    c.set_defaults(run=cmd_state)
    return p


def main(argv) -> int:
    try:
        a = build_parser().parse_args(argv)
        return a.run(a)
    except Stop as e:
        print(f"track_ledger: {e}", file=sys.stderr)
        return e.code
    except OSError as e:
        print(f"track_ledger: 장부를 읽거나 쓰지 못함: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
