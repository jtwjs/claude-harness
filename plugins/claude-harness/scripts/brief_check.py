#!/usr/bin/env python3
"""지시문 검사 — 채운 트랙 지시문에 틀의 칸이 다 있는지 본다. 세션을 열기 전에 돌린다. 파일을 고치지 않는다.

Usage:
    brief_check.py <지시문.md> [--template <틀.md>]
    brief_check.py --count [--template <틀.md>]     틀의 채울 칸 수만 낸다

    칸 이름의 정본은 틀(기본값 ../templates/.claude/references/track-brief.md)이다. 이 파일에는 칸 이름을 적지 않는다.
    표의 칸: 머리가 「| 항목 | 값 |」인 첫 표의 첫 열. 절: 「## 」 제목(「 (」 뒤는 뗀다).
    가리킴 절: 제목 아래 첫 목록 줄이 공통 글(track-common.md)을 가리키는 절. 제목과 가리킴 줄만 보고, 더 적은 줄은 안 본다.
    채울 칸 수 = 표의 칸 + 가리킴 절이 아닌 절 - 표의 칸과 이름이 같은 절.

    표의 칸에서 막는 것: 줄이 없음 · 빈 값 · 이유 없는 「해당 없음」 · 틀의 값에 <…> 자리표시가 있는데 그 값 그대로임 ·
    틀의 값에 「기준:」이 있는 칸인데 지시문에는 없거나, 그 뒤가 비거나, 이유 없는 「없음」임. 칸의 글이 맞는 말인지는 보지 않는다.
    「기준:」은 칸의 처음이나 문장 끝(마침표 · <br> · 백틱) 뒤에 온 것만 본다(「판단 기준:」은 아니다). 여럿이면 맨 끝 것이다.
    칸의 값에서 백틱 밖의 HTML 주석은 빼고 본다. 주석만 있으면 빈 값이다.
    코드 울타리와 HTML 주석 안의 제목 · 표는 세지 않는다. 줄 맨 앞에서 시작해 닫히는 <!-- 만 주석이다.

    통과면 stdout 「통과: N칸」, exit 0.
    빠진 것은 한 줄에 하나씩 stdout 「빠진 칸: <이름> — <까닭>」, exit 1.
    지시문이나 틀을 못 읽거나 틀에서 표의 칸을 못 찾으면 이유를 stderr, exit 2(사용법 오류도 2).
"""
import argparse
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / ".claude" / "references" / "track-brief.md"
COMMON = "track-common.md"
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
                                     description="채운 트랙 지시문에 틀의 칸이 다 있는지 본다")
    parser.add_argument("brief", nargs="?", metavar="지시문.md")
    parser.add_argument("--template", default=TEMPLATE, metavar="틀.md")
    parser.add_argument("--count", action="store_true", help="틀의 채울 칸 수만 낸다")
    args = parser.parse_args(argv)
    if args.count == (args.brief is not None):
        parser.error("지시문 파일이나 --count 가운데 하나만 준다")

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
    if problems:
        print("\n".join(problems))
        return 1
    print(f"통과: {count(template)}칸")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
