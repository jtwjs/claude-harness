#!/usr/bin/env python3
"""지시문 검사 — 채운 트랙 지시문에 틀의 칸이 다 있고 적힌 이름이 맞는지 본다. 세션을 열기 전에 돌린다. 파일을 고치지 않는다.

Usage:
    brief_check.py <지시문.md> [--template <틀.md>] [--name <세션 이름>]
    brief_check.py --count [--template <틀.md>]     틀의 채울 칸 수만 낸다

    칸 이름의 정본은 틀(기본값 ../templates/.claude/references/track-brief.md)이다. 이 파일에는 이름을 견주는 두 칸(「보고할 곳」 · 「트랙」)만 적는다.
    표의 칸: 머리가 「| 항목 | 값 |」인 첫 표의 첫 열. 절: 「## 」 제목(「 (」 뒤는 뗀다).
    가리킴 절: 제목 아래 첫 목록 줄이 공통 글(track-common.md)을 가리키는 절. 제목과 가리킴 줄만 보고, 더 적은 줄은 안 본다.
    채울 칸 수 = 표의 칸 + 가리킴 절이 아닌 절 - 표의 칸과 이름이 같은 절.

    표의 칸에서 막는 것: 줄이 없음 · 빈 값 · 이유 없는 「해당 없음」 · 틀의 값에 <…> 자리표시가 있는데 그 값 그대로임 ·
    틀의 값에 「기준:」이 있는 칸인데 지시문에는 없거나, 그 뒤가 비거나, 이유 없는 「없음」임. 칸의 글이 맞는 말인지는 보지 않는다.
    「기준:」은 칸의 처음이나 문장 끝(마침표 · <br> · 백틱) 뒤에 온 것만 본다(「판단 기준:」은 아니다). 여럿이면 맨 끝 것이다.
    칸의 값에서 백틱 밖의 HTML 주석은 빼고 본다. 주석만 있으면 빈 값이다.
    코드 울타리와 HTML 주석 안의 제목 · 표는 세지 않는다. 줄 맨 앞에서 시작해 닫히는 <!-- 만 주석이다.

    이름에서 막는 것(지휘 설정에 지휘 자리가 있을 때만 본다. 빠진 칸으로 나온 칸은 건너뛴다):
    「보고할 곳」 칸의 첫 백틱 글자가 지휘 자리에서 도는 세션 어느 것의 이름과도 다름 ·
    --name 값에서 끝의 -verify · -impl · -impl<숫자> 하나를 뗀 글자가 「-<「트랙」 칸의 첫 백틱 글자>」로 끝나지 않음.
    도는 세션은 CLAUDE_CONDUCTOR_CLAUDE(테스트용. 없으면 claude)의 agents --json 으로 읽는다. 이름을 못 읽으면 막지 않고 stderr 에 알린다.

    통과면 stdout 「통과: N칸」, exit 0.
    틀린 것은 한 줄에 하나씩 stdout 「빠진 칸: <이름> — <까닭>」 · 「틀린 칸: 보고할 곳 — <까닭>」 · 「틀린 이름: <세션 이름> — <까닭>」, exit 1.
    지시문이나 틀을 못 읽거나 틀에서 표의 칸을 못 찾으면 이유를 stderr, exit 2(사용법 오류도 2. --count 와 --name 을 같이 준 것도 그렇다).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / ".claude" / "references" / "track-brief.md"
HOOKS_LIB = Path(__file__).resolve().parent.parent / "hooks" / "lib"
COMMON = "track-common.md"
REPORT_TO, TRACK = "보고할 곳", "트랙"
AGENTS_TIMEOUT_S = 20
NONE = "해당 없음"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
COMMENT_START = re.compile(r"^ {0,3}<!--")
CODE_OR_COMMENT = re.compile(r"(`[^`]*`)|<!--.*?-->")
HEAD = re.compile(r"^\|\s*항목\s*\|\s*값\s*\|\s*$")
ROW = re.compile(r"^\|([^|]*)\|(.*?)\|?\s*$")
RULE = re.compile(r"^[\s:-]+$")
SLOT = re.compile(r"<[^<>]+>")
GOAL_MARK = re.compile(r"(?:^|\.|`|<br\s*/?>)(\s*)기준:")
EDGE = re.compile(r"^(?:\s|<br\s*/?>)+|(?:\s|<br\s*/?>)+$")
GOAL_NONE = re.compile(r"^없음\s*(?:$|[^\w\s])")
GOAL_NONE_WITH_WHY = re.compile(r"^없음\s*:\s*\S")
CODE = re.compile(r"`([^`]+)`")
ROLE_TAIL = re.compile(r"-(?:verify|impl\d*)\Z")


def visible_lines(text):
    """코드 울타리와 HTML 주석을 뺀 줄. 닫지 않은 주석은 주석으로 보지 않는다(뒤의 줄을 조용히 잃지 않게)."""
    lines, out, i = text.splitlines(), [], 0
    fence = None   # 연 울타리 (문자, 길이)
    while i < len(lines):
        line, m = lines[i], FENCE.match(lines[i])
        i += 1
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
                fence = None
        elif m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = (m.group(1)[0], len(m.group(1)))
        elif COMMENT_START.match(line) and (end := next((k for k in range(i - 1, len(lines)) if "-->" in lines[k]), None)) is not None:
            i = end + 1
        else:
            out.append(line)
    return out


def goal_words(value):
    """칸 값의 기준 줄: 맨 끝 「기준:」 뒤의 글. 기준 줄이 없으면 None, 뒤가 비었으면 빈 글자."""
    found = list(GOAL_MARK.finditer(value))
    if not found:
        return None
    m = found[-1]
    words = EDGE.sub("", value[m.end():])
    if m.group(0).startswith("`") and not m.group(1):   # `기준:` 글 · `기준: 글` · `기준: 글`.
        words = words[1:] if words.startswith("`") else re.sub(r"`\s*\.?$", "", words)
    return EDGE.sub("", words).replace("\\|", "|")


def table_cells(lines):
    """첫 「항목 | 값」 표의 {칸 이름: 값}. 같은 이름이 둘이면 앞의 것."""
    start = next((i for i, l in enumerate(lines) if HEAD.match(l)), None)
    cells = {}
    if start is None:
        return cells
    for line in lines[start + 1:]:
        if not line.startswith("|"):
            break
        m = ROW.match(line)
        if m and not RULE.match(m.group(1)):
            cells.setdefault(m.group(1).strip(), m.group(2).strip())
    return cells


def sections(lines):
    """{절 이름: 그 절의 목록 줄}."""
    found, name = {}, None
    for line in lines:
        if line.startswith("## "):
            name = line[3:].split(" (", 1)[0].strip()
            found.setdefault(name, [])
        elif name is not None and line.startswith("- "):
            found[name].append(line)
    return found


def points_to_common(items):
    return bool(items) and COMMON in items[0]


def cell_problem(value, template_value):
    """칸의 값이 틀렸으면 까닭, 맞으면 None."""
    value = CODE_OR_COMMENT.sub(lambda m: m.group(1) or "", value).strip()
    if not value:
        return "값이 비었다"
    if value.rstrip(" .:") == NONE:
        return f"「{NONE}」에 이유가 없다. 「{NONE}: <이유>」나 「없음」으로 쓴다"
    if SLOT.search(template_value) and value == template_value:
        return "틀의 글 그대로다. 채우지 않았다"
    if goal_words(template_value):
        words = goal_words(value)
        if not words:
            return "「기준:」으로 시작하는 할 일 한 줄이 없다. 모르면 「기준: 없음: <이유>」로 쓴다"
        if GOAL_NONE.match(words) and not GOAL_NONE_WITH_WHY.match(words):
            return "「기준: 없음」에 이유가 없다. 「기준: 없음: <이유>」로 쓴다"
    return None


def check(brief, template):
    """두 글의 줄 목록을 견줘 빠진 것을 한 줄씩 낸다."""
    cells, heads = table_cells(brief), sections(brief)
    problems = []
    for name, template_value in table_cells(template).items():
        why = cell_problem(cells[name], template_value) if name in cells else "표에 줄이 없다"
        if why:
            problems.append(f"빠진 칸: {name} — {why}")
    for name, items in sections(template).items():
        if name not in heads:
            problems.append(f"빠진 칸: {name} — 「## {name}」 절이 없다")
        elif points_to_common(items) and not any(COMMON in l and f"「{name}」" in l for l in heads[name]):
            problems.append(f"빠진 칸: {name} — 공통 글({COMMON})을 가리키는 줄이 없다")
    return problems


def alive(pid):
    if type(pid) is not int or pid < 1:
        return False
    try:
        os.kill(pid, 0)
    except PermissionError:   # 남의 프로세스다. 살아 있다
        return True
    except (OSError, OverflowError):
        return False
    return True


def seat_sessions(seat):
    """(지휘 자리에서 도는 세션의 이름들, 못 읽은 까닭 또는 None). 다른 폴더의 세션은 버린다."""
    cmd = [os.environ.get("CLAUDE_CONDUCTOR_CLAUDE") or "claude", "agents", "--json"]
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=AGENTS_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return [], f"세션 목록 명령이 {AGENTS_TIMEOUT_S}초 안에 끝나지 않았다"
    except OSError:
        return [], "세션 목록 명령을 못 불렀다"
    if r.returncode:
        return [], "세션 목록 명령이 실패했다"
    try:
        found = json.loads(r.stdout)
        if not isinstance(found, list) or not all(isinstance(x, dict) for x in found):
            raise ValueError
        names = {x["name"] for x in found
                 if isinstance(x.get("name"), str) and x["name"] and isinstance(x.get("cwd"), str)
                 and alive(x.get("pid")) and Path(x["cwd"]).resolve().is_relative_to(seat)}
    except (ValueError, OSError, RuntimeError):   # 뒤의 둘은 폴더 경로를 못 풀 때
        return [], "세션 목록의 꼴이 다르다"
    return sorted(names), None if names else "지휘 자리에 도는 세션이 없다"


def first_code(value):
    """칸 값의 첫 백틱 글자. 없으면 None."""
    m = CODE.search(CODE_OR_COMMENT.sub(lambda m: m.group(1) or "", value))
    return m.group(1).strip() or None if m else None


def report_to_problems(value, seat):
    """「보고할 곳」 칸의 (틀린 줄 목록, 알림 목록)."""
    written = first_code(value)
    if written is None:
        return [], [f"「{REPORT_TO}」 칸에 백틱으로 적은 이름이 없어 이름을 보지 않았다"]
    names, why = seat_sessions(seat)
    if why:
        return [], [f"「{REPORT_TO}」 칸의 이름을 보지 않았다: {why}"]
    if written in names:
        return [], []
    return [f"틀린 칸: {REPORT_TO} — 「{written}」 세션이 지휘 자리에 없다. 지금 이름: {' · '.join(names)}. 지시문의 이 칸을 고친다"], []


def session_name_problems(value, name):
    """세션 이름과 「트랙」 칸을 견준 (틀린 줄 목록, 알림 목록)."""
    track = first_code(value)
    if track is None:
        return [], [f"「{TRACK}」 칸에 백틱으로 적은 이름이 없어 세션 이름을 보지 않았다"]
    if ROLE_TAIL.sub("", name).endswith(f"-{track}"):
        return [], []
    return [f"틀린 이름: {name} — 「{TRACK}」 칸({track})과 다르다. 여는 명령의 --name을 고친다. "
            f"「{TRACK}」 칸이 틀렸으면 지휘가 그 칸을 고친다"], []


def check_names(brief, template, name):
    """이름 둘의 (틀린 줄 목록, 알림 목록). 지휘 자리가 없으면 둘 다 비었다. name 이 None 이면 세션 이름은 안 본다."""
    sys.dont_write_bytecode = True  # 설치 폴더에 __pycache__ 를 남기지 않는다
    sys.path.insert(0, str(HOOKS_LIB))
    try:
        import conductor
        seat = conductor.seat()
    except Exception as e:  # noqa: BLE001 - 이름을 못 본 것으로 여는 일을 막지 않는다
        return [], [f"지휘 자리를 못 읽어 이름을 보지 않았다({type(e).__name__})"]
    if seat is None:
        return [], []
    cells, wanted = table_cells(brief), table_cells(template)
    problems, notes = [], []
    for cell, look in ((REPORT_TO, lambda v: report_to_problems(v, seat)),
                       (TRACK, lambda v: session_name_problems(v, name))):
        if cell == TRACK and name is None:
            continue
        if cell not in cells or cell_problem(cells[cell], wanted.get(cell, "")):
            continue   # check()가 빠진 칸으로 낸다
        bad, note = look(cells[cell])
        problems += bad
        notes += note
    return problems, notes


def count(template):
    cells = table_cells(template)
    return len(cells) + sum(1 for name, items in sections(template).items()
                            if name not in cells and not points_to_common(items))


def read_lines(path, what):
    """줄 목록. 못 읽으면 이유를 stderr 에 쓰고 None."""
    try:
        return visible_lines(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError) as e:
        print(f"{what}을 못 읽음: {path} ({getattr(e, 'strerror', None) or 'UTF-8이 아님'})", file=sys.stderr)
        return None


def main(argv):
    parser = argparse.ArgumentParser(prog="brief_check.py", allow_abbrev=False,
                                     description="채운 트랙 지시문에 틀의 칸이 다 있고 적힌 이름이 맞는지 본다")
    parser.add_argument("brief", nargs="?", metavar="지시문.md")
    parser.add_argument("--template", default=TEMPLATE, metavar="틀.md")
    parser.add_argument("--count", action="store_true", help="틀의 채울 칸 수만 낸다")
    parser.add_argument("--name", metavar="세션 이름", help="여는 세션의 이름. 「트랙」 칸과 견준다")
    args = parser.parse_args(argv)
    if args.count == (args.brief is not None):
        parser.error("지시문 파일이나 --count 가운데 하나만 준다")
    if args.count and args.name is not None:
        parser.error("--count 는 --name 과 같이 쓰지 않는다")

    template = read_lines(args.template, "틀")
    if template is None:
        return 2
    if not table_cells(template):
        print(f"틀에서 칸을 못 찾음: {args.template}", file=sys.stderr)
        return 2
    if args.count:
        print(count(template))
        return 0
    brief = read_lines(args.brief, "지시문")
    if brief is None:
        return 2
    problems = check(brief, template)
    wrong, notes = check_names(brief, template, args.name)
    problems += wrong
    for note in notes:
        print(f"brief_check: {note}", file=sys.stderr)
    if problems:
        print("\n".join(problems))
        return 1
    print(f"통과: {count(template)}칸")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
