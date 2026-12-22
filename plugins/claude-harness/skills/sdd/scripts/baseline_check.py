#!/usr/bin/env python3
"""기준선 검사 — 설계서 맨 앞 「기준선」 칸이 찼고 사용자만 아는 뜻이 다 닫혔는지 본다. 파일을 고치지 않는다.

Usage:
    baseline_check.py <설계서.md> [--brief <지시문.md>]

    설계서에 「## 기준선」이 없으면(그 칸이 없던 틀로 시작한 설계서) 검사하지 않는다.
    기준선: 본문이 비면 실패, 「없음: <이유>」면 통과. 아니면 「- 이것이 할 일(<표시>): <글>」 줄이 있어야 하고,
      표시에 누가 썼는지(「쓰고」 · 「씀」) · 「사용자가 동의」 · 날짜(YYYY-MM-DD)가 다 있어야 한다. 그 아래 더 적은 줄은 안 본다.
    추정 모음: 「사용자만 아는 뜻」 묶음에 「- [ ]」 줄이 남으면 실패. 칸이 없으면 건너뛴다.
    --brief: 지시문 표의 「의도」 값에서 「기준:」 뒤 끝까지의 글과 할 일 줄의 글이 글자까지 같아야 한다.
      지시문에 「기준:」이 없거나 「없음」이면 견주지 않는다.
    한계: 정돈한 글인지 사용자가 친 글인지, 짐작으로 채웠는지는 가리지 못한다.

    통과 · 검사하지 않음이면 stdout 한 줄, exit 0. 실패는 까닭을 한 줄씩 stdout, exit 1.
    설계서나 지시문을 못 읽으면 이유를 stderr, exit 2(사용법 오류도 2).

구현 시작 관문(gate.py)이 problems() 를 지시문 없이 부른다.
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
from design_doc_check import FENCE, cell, hit  # noqa: E402

PLUGIN_SCRIPTS = Path(__file__).resolve().parents[3] / "scripts"
COMMENT = re.compile(r"<!--.*?-->", re.S)
ITEM = re.compile(r"^\s*[-*+]\s+")
OPEN_ITEM = re.compile(r"^\s*[-*+]\s+\[ \]")
NONE_WITH_WHY = re.compile(r"^(?:[-*+]\s+)?없음\s*:\s*\S")
NONE = re.compile(r"^없음(?:$|[\s:(])")
GOAL = re.compile(r"^[-*+]\s+이것이 할 일\s*(?:\(([^()]*)\))?\s*:?\s*(.*?)\s*$")
MARKS = (
    (re.compile(r"쓰고|씀"), "누가 썼는지(「<누가> 쓰고」)"),
    (re.compile(r"사용자가 동의"), "「사용자가 동의」"),
    (re.compile(r"\d{4}-\d{2}-\d{2}"), "날짜(YYYY-MM-DD)"),
)


def section(text, name):
    """「## <name>」 칸의 본문 줄. 칸이 없으면 None. HTML 주석과 코드 울타리 안은 뺀다."""
    body, fence = None, None   # fence: 연 울타리 (문자, 길이)
    for line in COMMENT.sub("", text).splitlines():
        m = FENCE.match(line)
        if fence is not None:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
                fence = None
            continue
        if m:
            fence = (m.group(1)[0], len(m.group(1)))
            continue
        c = cell(line)
        if c and c[0] == 2:
            if body is not None:
                break
            if hit((2, name), c):
                body = []
        elif body is not None:
            body.append(line)
    return body


def goal_line(body):
    """할 일 줄의 (표시, 글). 줄이 없으면 None."""
    m = next((m for m in map(GOAL.match, body) if m), None)
    return (m.group(1) or "", m.group(2)) if m else None


def open_meanings(body):
    """「사용자만 아는 뜻」 묶음의 열린 줄 수. 묶음은 그 줄 뒤 첫 목록이 끝나는 데까지다."""
    start = next((i for i, l in enumerate(body) if l.lstrip("#* ").startswith("사용자만 아는 뜻")), None)
    if start is None:
        return 0
    count, blank, in_list = 0, False, False
    for line in body[start + 1:]:
        if not line.strip():
            blank = True
        elif ITEM.match(line) or (in_list and line[0].isspace()):
            in_list = True
            count += bool(OPEN_ITEM.match(line))
        elif in_list or blank:
            break
    return count


def baseline_problems(body):
    filled = [l.strip() for l in body if l.strip()]
    if not filled:
        return ["기준선 칸이 비었다. 모르면 「없음: <이유>」로 쓴다"]
    if NONE_WITH_WHY.match(filled[0]):
        return []
    goal = goal_line(body)
    if goal is None:
        return ["기준선 칸에 「- 이것이 할 일(<누가> 쓰고 사용자가 동의, 날짜): …」 줄이 없다"]
    mark, words = goal
    out = [f"할 일 줄의 괄호에 {what} 표시가 없다" for pattern, what in MARKS if not pattern.search(mark)]
    if not words:
        out.append("할 일 줄에 할 일이 비었다")
    return out


def problems(text):
    """설계서 글의 까닭 목록. 기준선 칸이 없으면 None(검사하지 않음)."""
    base = section(text, "기준선")
    if base is None:
        return None
    out = baseline_problems(base)
    n = open_meanings(section(text, "추정 모음") or [])
    if n:
        out.append(f"「추정 모음」의 사용자만 아는 뜻에 열린 줄 {n}개. 사용자에게 묻고 닫는다")
    return out


def brief_goal(value):
    """지시문 「의도」 값의 기준 글. 없거나 「없음」이면 None."""
    _, found, tail = value.partition("기준:")
    words = tail.replace("\\|", "|").strip(" `")
    return words if found and words and not NONE.match(words) else None


def compare_goal(text, wanted):
    goal = goal_line(section(text, "기준선"))
    got = goal[1] if goal else ""
    if got == wanted:
        return []
    return ["지시문의 기준 줄과 설계서의 할 일 줄이 다르다", f"  지시문: {wanted}", f"  설계서: {got or '(할 일 줄 없음)'}"]


def main(argv):
    parser = argparse.ArgumentParser(prog="baseline_check.py", allow_abbrev=False,
                                     description="설계서의 기준선 칸과 사용자만 아는 뜻의 열린 줄을 본다")
    parser.add_argument("doc", metavar="설계서.md")
    parser.add_argument("--brief", metavar="지시문.md")
    args = parser.parse_args(argv)
    try:
        text = Path(args.doc).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        print(f"설계서를 못 읽음: {args.doc} ({getattr(e, 'strerror', None) or 'UTF-8이 아님'})", file=sys.stderr)
        return 2
    wanted = None
    if args.brief is not None:
        sys.path.insert(0, str(PLUGIN_SCRIPTS))
        from brief_check import read_lines, table_cells
        lines = read_lines(args.brief, "지시문")
        if lines is None:
            return 2
        wanted = brief_goal(table_cells(lines).get("의도", ""))
    found = problems(text)
    if found is None:
        print("기준선 칸 없음: 검사하지 않는다")
        return 0
    if wanted is not None:
        found += compare_goal(text, wanted)
    if found:
        print("\n".join(found))
        return 1
    print("기준선 통과" + (" · 지시문의 기준 줄과 같음" if wanted is not None else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
