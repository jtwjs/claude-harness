#!/usr/bin/env python3
"""다음 플러그인 버전 — 원격 main과 열린 PR을 보고 번호를 내고, 버전 파일 셋을 함께 고친다. 이 레포에서만 쓴다.

Usage:
    scripts/next-version.py <minor|patch>     원격 main과 열린 PR 머리의 plugin.json에서 가장 큰 버전의 다음 번호
    scripts/next-version.py --write <X.Y.Z>   버전 파일 셋을 고친다. 셋이 지금 같은 값이고 받은 번호가 더 클 때만

stdout  찾기: 번호 한 줄 · 쓰기: 없음
stderr  찾기: 가장 큰 버전을 찾은 곳과 이 명령의 한계, 못 읽었으면 곳마다 까닭 · 쓰기: 고친 파일이나 못 쓴 까닭
Exit    0 됨 · 1 못 읽은 곳이 있음, 또는 쓰지 못함(셋 다 그대로) · 2 사용법 오류

보고 고치는 레포는 지금 폴더가 아니라 이 스크립트가 놓인 레포다.
찾기는 플러그인의 next_adr.py로 PR을 읽는다. 바꾸는 것은 origin/main뿐이다. gh는 CLAUDE_CONDUCTOR_GH로 바꿔 끼운다.
쓰기는 버전 파일 셋만 있으면 된다. 그 칸의 값 말고는 글자를 그대로 둔다.
"""
import argparse
import copy
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "main"
NAME = "claude-harness"
PLUGIN_JSON = "plugins/claude-harness/.claude-plugin/plugin.json"
LIMIT_NOTE = "PR이 아직 없는 번호는 모른다. 이미 내준 번호가 있으면 그보다 큰 번호를 쓴다"
VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def say(text) -> None:
    print(text, file=sys.stderr)


def parse(text):
    """X.Y.Z → 숫자 셋. 꼴이 다르면 None. 글자로 견주면 0.99.0이 0.100.0보다 커진다."""
    m = VERSION_RE.fullmatch(text) if isinstance(text, str) else None
    return tuple(map(int, m.groups())) if m else None


def show(version) -> str:
    return ".".join(map(str, version))


# ---- 찾기

def find(part: str) -> int:
    sys.path.insert(0, str(ROOT / "plugins/claude-harness/skills/conductor/scripts"))
    import next_adr  # 쓰기는 플러그인 파일 없이도 돌아야 해서 여기서 부른다

    def version_at(commit):
        try:
            return parse(json.loads(next_adr.git_out(ROOT, "show", f"{commit}:{PLUGIN_JSON}") or "")["version"])
        except (ValueError, TypeError, KeyError):
            return None

    found, unread = [], []

    def look(where, commit):
        version = version_at(commit)
        if version:
            found.append((version, where))
        else:
            unread.append(f"{where}: plugin.json의 버전을 읽지 못함")

    prs = []
    try:  # 목록을 먼저 받는다. 그 뒤에 머지된 PR은 새로 받는 main에 들어 있다
        prs = next_adr.open_prs(next_adr.slug_of(ROOT), ("number", "headRefOid"))
        next_adr.fetch_heads(ROOT, prs)
    except next_adr.Unread as e:
        unread.append(f"열린 PR: {e}")
        prs = []
    try:
        look(BASE, next_adr.fetch_base(ROOT, BASE))
    except next_adr.Unread as e:
        unread.append(f"{BASE}: {e}")
    for pr in prs:
        look(f"PR #{pr['number']}", pr["headRefOid"])

    if unread:
        for line in unread:
            say(f"못 읽음 · {line}")
        say("번호를 내지 않음")
        return 1
    top, where = max(found, key=lambda x: x[0])
    major, minor, patch = top
    say(f"가장 큰 버전: {show(top)} ({where})")
    say(LIMIT_NOTE)
    print(show((major, minor + 1, 0) if part == "minor" else (major, minor, patch + 1)))
    return 0


# ---- 쓰기

class CannotWrite(Exception):
    pass


def market_entry(data):
    entry, = [p for p in data["plugins"] if p["name"] == NAME]
    return entry


# 파일 → 버전 칸을 품은 객체를 찾는 법
CELLS = {".claude/harness.json": lambda data: data["harness"], PLUGIN_JSON: lambda data: data,
         ".claude-plugin/marketplace.json": market_entry}


def read_cell(name, holder):
    """(지금 글, 읽은 값, 지금 버전)."""
    try:
        text = (ROOT / name).read_bytes().decode("utf-8")
        data = json.loads(text)
        version = holder(data)["version"]
    except (OSError, ValueError, TypeError, KeyError):
        raise CannotWrite(f"{name}: 버전 칸을 읽지 못함")
    if not parse(version):
        raise CannotWrite(f"{name}: 버전이 X.Y.Z 꼴이 아님")
    return text, data, version


def replaced(name, text, data, holder, old, new) -> bytes:
    """그 칸의 값만 바꾼 글. 같은 값이 다른 칸에도 있을 수 있어, 바꾼 뒤 다시 읽어 그 칸만 달라진 자리를 고른다."""
    want = copy.deepcopy(data)
    holder(want)["version"] = new
    for m in re.finditer(r'("version"\s*:\s*")%s"' % re.escape(old), text):
        out = text[:m.end(1)] + new + text[m.end() - 1:]
        if json.loads(out) == want:
            return out.encode("utf-8")
    raise CannotWrite(f"{name}: 버전 칸의 자리를 찾지 못함")


def swap_all(files: dict) -> None:
    """{경로: (앞 바이트, 새 바이트)}를 모두 바꾼다. 도중에 실패하면 바꾼 것을 되돌린다."""
    temps, done = {}, []
    try:
        for path, (_, new) in files.items():
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
            temps[path] = tmp
            with os.fdopen(fd, "wb") as f:
                f.write(new)
            shutil.copymode(path, tmp)
        for path, tmp in temps.items():
            os.replace(tmp, path)
            done.append(path)
    except BaseException:
        for path in done:
            path.write_bytes(files[path][0])
        raise
    finally:
        for tmp in temps.values():
            if os.path.exists(tmp):
                os.unlink(tmp)


def write(new: str) -> int:
    try:
        cells = {name: read_cell(name, holder) for name, holder in CELLS.items()}
        now = {version for _, _, version in cells.values()}
        if len(now) > 1:
            raise CannotWrite("세 파일의 버전이 다름: " + " · ".join(f"{name} {c[2]}" for name, c in cells.items()))
        old, = now
        if parse(new) <= parse(old):
            raise CannotWrite(f"받은 번호 {new}가 지금 버전 {old}보다 크지 않음")
        files = {(ROOT / name).resolve(): (text.encode("utf-8"), replaced(name, text, data, CELLS[name], old, new))
                 for name, (text, data, _) in cells.items()}
        try:
            swap_all(files)
        except OSError:
            raise CannotWrite("파일을 쓰지 못함")
    except CannotWrite as e:
        say(f"쓰지 않음 · {e}")
        return 1
    for name in CELLS:
        say(f"{name}: {old} → {new}")
    return 0


def main(argv) -> int:
    p = argparse.ArgumentParser(prog="next-version.py", allow_abbrev=False, description="다음 플러그인 버전을 내거나 쓴다")
    way = p.add_mutually_exclusive_group(required=True)
    way.add_argument("part", nargs="?", choices=("minor", "patch"), help="올릴 자리")
    way.add_argument("--write", metavar="X.Y.Z", help="버전 파일 셋에 쓸 번호")
    a = p.parse_args(argv)
    if a.write is None:
        return find(a.part)
    if not parse(a.write):
        p.error("--write에는 X.Y.Z 꼴의 번호를 준다")
    return write(a.write)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
