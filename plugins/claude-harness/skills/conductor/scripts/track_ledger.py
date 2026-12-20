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

깨진 줄: JSON 객체가 아니거나, 번호 · 종류 · 시각 중 하나를 못 읽는 줄. 그대로 두고 따로 센다.
잠금: 지휘 폴더에 flock을 건다. 장부 파일에 걸면 거부된 명령이 빈 장부를 만든다.

Usage:
    track_ledger.py add <부탁|트랙|막힘|판정|약속> "<글>" [--track T] [--todo <노트 경로>] [--link L …]
                                                  [--date YYYY-MM-DD] [--at <시각>]
    track_ledger.py close <번호> ["<글>"]           # 부탁 · 막힘 · 약속
    track_ledger.py close <번호> --dropped "<이유>"  # 그만둔 트랙
    --at은 이미 있던 일을 옮겨 적을 때 쓴다. 시간대가 없으면 이 맥의 시간대로 읽는다

쓰는 명령은 지휘 자리에서만 돈다.
종료 코드: 0 됨 · 1 남은 것이 있거나 못 씀 · 2 잘못 부름. 이유는 stderr 한 줄.
"""
import argparse
import fcntl
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import conductor  # noqa: E402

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


def _parse_row(raw: bytes):
    """장부 한 줄 → dict. 깨진 줄이면 None."""
    try:
        row = json.loads(raw.decode("utf-8"))
        if not isinstance(row, dict) or not _is_number(row.get("번호")) or row.get("종류") not in KINDS:
            return None
        parse_time(row.get("시각"))
    except (ValueError, RecursionError):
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
    return {r["닫는 줄"] for r in rows if _is_number(r.get("닫는 줄"))}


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


def todo_path(text: str) -> str:
    """--todo 값 → 장부에 적을 상대 경로(`.md` 없이)."""
    text = one_line(text, "할 일 노트 경로")
    root = vault()
    if root is None:
        raise Stop("지휘 설정에 secondBrain.path가 없어 할 일 노트를 확인할 수 없음")
    rel = PurePosixPath(text[:-3] if text.endswith(".md") else text)
    if rel.is_absolute() or ".." in rel.parts or not rel.name:
        raise Stop("할 일 노트는 세컨드브레인 기준 상대 경로여야 함")
    real = Path(f"{root / rel}.md").resolve()
    if root not in real.parents:
        raise Stop("할 일 노트가 세컨드브레인 밖을 가리킴")
    if not real.is_file():
        raise Stop(f"할 일 노트가 없음: {rel}.md")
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
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text, re.ASCII):
            raise ValueError
        date.fromisoformat(text)
    except ValueError:
        raise Stop(f"날짜는 YYYY-MM-DD여야 함: {text!r}")
    return text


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
