#!/usr/bin/env python3
"""튜토리얼 틀 고정 표시 수 검사 — 저장한 결과 HTML의 data-part 수가 틀과 같은지 본다.

틀의 채움 자리 대신 본문을 새로 쓰면 고정 표시(data-part="이름")가 빠진다. 그 결과를 저장 뒤에 잡는다.
틀은 이 스크립트 위치 기준 ../assets/tutorial-template.html 이다(인자로 받지 않는다).
틀에 있는 이름마다 결과의 수가 틀과 같아야 한다. --drop 으로 준 이름은 결과에서 0이어야 한다.
어떤 파일도 쓰지 않는다.

Usage:
    part_check.py <결과 HTML> [--drop 이름]…

출력(stdout): 다 맞으면 「고정 표시 수 같음」 한 줄.
    다르면 다른 이름마다 「<이름> 틀 N · 결과 M」 한 줄(--drop 이름은 틀 수 자리에 0).
이유 한 줄은 stderr 에 쓴다.
Exit: 0 다 맞음 · 1 하나라도 다름 · 2 사용법 오류 / 결과 파일이나 틀을 못 읽음
"""
import os
import re
import sys

PART_RE = re.compile(r"""data-part\s*=\s*(["'])([^"']*)\1""")
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "tutorial-template.html")


def count(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    out = {}
    for m in PART_RE.finditer(text):
        out[m.group(2)] = out.get(m.group(2), 0) + 1
    return out


def main(argv):
    files, drop = [], []
    i = 0
    while i < len(argv):
        if argv[i] == "--drop":
            if i + 1 >= len(argv):
                print("--drop 뒤에 이름이 없다", file=sys.stderr)
                return 2
            drop.append(argv[i + 1])
            i += 2
        else:
            files.append(argv[i])
            i += 1
    if len(files) != 1:
        print("사용법: part_check.py <결과 HTML> [--drop 이름]…", file=sys.stderr)
        return 2
    try:
        tpl = count(TEMPLATE)
    except OSError:
        print("틀을 못 읽었다: assets/tutorial-template.html", file=sys.stderr)
        return 2
    if not os.path.isfile(files[0]):
        print("결과 파일이 없다", file=sys.stderr)
        return 2
    try:
        got = count(files[0])
    except OSError:
        print("결과 파일을 못 읽었다", file=sys.stderr)
        return 2

    lines = []
    for name in sorted(set(tpl) | set(drop)):
        want = 0 if name in drop else tpl[name]
        have = got.get(name, 0)
        if want != have:
            lines.append(f"{name} 틀 {want} · 결과 {have}")
    if lines:
        print("\n".join(lines))
        return 1
    print("고정 표시 수 같음")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
