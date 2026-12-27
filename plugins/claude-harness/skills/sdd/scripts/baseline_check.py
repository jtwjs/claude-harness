#!/usr/bin/env python3
"""기준선 검사 — 설계서 맨 앞 「기준선」 칸이 찼고 사용자만 아는 뜻이 다 닫혔는지 본다. 파일을 고치지 않는다.

Usage:
    baseline_check.py <설계서.md> [--brief <지시문.md>]

    설계서에 「## 기준선」이 없으면(그 칸이 없던 틀로 시작한 설계서) 검사하지 않는다.
    기준선: 본문이 비면 실패, 「없음: <이유>」면 통과. 아니면 「- 이것이 할 일(<표시>): <글>」 줄이 있어야 하고,
      표시에 누가 썼는지(「쓰고」 · 「씀」) · 「사용자가 동의」 · 날짜(YYYY-MM-DD)가 다 있어야 한다. 그 아래 더 적은 줄은 안 본다.
    추정 모음: 「사용자만 아는 뜻」 묶음에 열린 줄이 남거나 묶음을 못 찾으면 실패. 칸이 없으면 건너뛴다.
      닫힌 것은 「- [x]」 · 「1. [x]」 항목과 「없음」 · 「없음: <이유>」뿐이다. 체크박스 없는 항목 · 「- []」 · 맨 글 · 작은 제목까지 나머지는 다 열린 줄이다.
      항목보다 더 들여 쓴 줄은 제목이 아니면 그 항목에 이어 쓴 글이라 세지 않는다. 그 안의 빈 체크박스 항목(「- [ ]」 · 「- []」)은 센다. 빈 묶음은 통과다.
      묶음은 다음 묶음 이름(「확인하면 아는 사실」 · 「만들어 봐야 아는 것」)이나 칸의 끝까지다. 다른 제목에서는 끝나지 않는다.
    --brief: 지시문 표의 「의도」 값에서 맨 끝 「기준:」 뒤의 글과 할 일 줄의 글이 글자까지 같아야 한다.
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
sys.path.append(str(Path(__file__).resolve().parents[3] / "scripts"))   # 지시문을 읽는 법은 brief_check.py 하나다
from brief_check import GOAL_NONE, goal_words, read_lines, table_cells, visible_lines  # noqa: E402
from design_doc_check import cell, hit  # noqa: E402
from docs_copy import _HEADING_LEVEL, _ITEM, OPEN_ITEM, _guess_group  # noqa: E402

MEANINGS = "사용자만 아는 뜻"
CLOSED = re.compile(r"^(?:(?:[-*+]|\d+[.)])\s+\[[xX]\](?:\s|$)"
                    r"|(?:(?:[-*+]|\d+[.)])\s+)?없음\s*(?:\.?$|[:：]|[(（].*[)）]\.?$|[—–-]\s))")
EMPTY_BOX = re.compile(r"^(?:[-*+]|\d+[.)])\s+\[\s*\]")
NONE_WITH_WHY = re.compile(r"^(?:[-*+]\s+)?없음\s*:\s*\S")
GOAL = re.compile(r"^[-*+]\s+이것이 할 일\s*(?:\(([^()]*)\))?\s*:?\s*(.*?)\s*$")
AGREED = "사용자가 동의"
MARKS = (
    (re.compile(r"쓰고|씀"), "누가 썼는지(「<누가> 쓰고」)"),
    (re.compile(AGREED + r"\s*(?:,|$)"), f"「{AGREED}」"),
    (re.compile(r"\d{4}-\d{2}-\d{2}"), "날짜(YYYY-MM-DD)"),
)


def section(text, name):
    """「## <name>」 칸의 본문 줄. 칸이 없으면 None. HTML 주석과 코드 울타리 안은 뺀다."""
    body = None
    for line in visible_lines(text):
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
    """「사용자만 아는 뜻」 묶음의 열린 줄. 묶음을 못 찾으면 None.

    docs_copy.py 의 guess_items 와 끝나는 자리가 다르다. 그쪽은 다른 제목에서도 끝나고, 여기는 다음 묶음 이름에서만 끝난다.
    다음 묶음 이름은 이름만 있는 줄이다(괄호 설명과 콜론까지). 이름 뒤에 글이 이어지는 제목에서는 끝나지 않는다.
    """
    out, found, inside, indent = [], False, False, None   # indent: 지금 항목의 들여쓰기
    for line in body:
        text = line.strip()
        if not text:
            continue
        depth = len(line) - len(line.lstrip())
        nested = indent is not None and depth > indent
        label = None if nested else _guess_group(line)
        if label and (label[0] == MEANINGS or _guess_group(text.lstrip("# "))):
            inside, indent = label[0] == MEANINGS, None
            found = found or inside
            continue
        if _HEADING_LEVEL.match(line):   # 들여 쓴 제목도 앞 항목을 끝낸다. 묶음은 끝내지 않는다
            nested, indent = False, None
        elif not nested and _ITEM.match(text):
            indent = depth
        elif not depth:
            indent = None
        is_open = EMPTY_BOX.match(text) if nested else not CLOSED.match(text)
        if inside and is_open:
            out.append(text)
    return out if found else None


def meaning_problems(body):
    """「추정 모음」의 「사용자만 아는 뜻」 묶음에 열린 줄이 있거나 묶음을 못 찾으면 까닭."""
    opened = open_meanings(body)
    if opened is None:
        return [f"「추정 모음」에서 「{MEANINGS}」 묶음을 못 찾았다"]
    if not opened:
        return []
    boxless = sum(not OPEN_ITEM.match(text) for text in opened)
    detail = f"(그 가운데 체크박스가 없거나 꼴이 다른 줄 {boxless}개. 답을 받은 줄은 「- [x]」, 물을 것이 없으면 「없음」으로 쓴다)" if boxless else ""
    return [f"「추정 모음」의 {MEANINGS}에 열린 줄 {len(opened)}개{detail}. 사용자에게 묻고 닫는다"]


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
    out = [f"할 일 줄의 괄호에 {what} 표시가 없다" + (f". 동의를 받았으면 「{AGREED}」 바로 뒤에 쉼표를 둔다" if AGREED in what and AGREED in mark else "")
           for pattern, what in MARKS if not pattern.search(mark)]
    if not words:
        out.append("할 일 줄에 할 일이 비었다")
    return out


def problems(text):
    """설계서 글의 까닭 목록. 기준선 칸이 없으면 None(검사하지 않음)."""
    base = section(text, "기준선")
    if base is None:
        return None
    out = baseline_problems(base)
    guesses = section(text, "추정 모음")
    return out if guesses is None else out + meaning_problems(guesses)


def brief_goal(value):
    """지시문 「의도」 값의 기준 글. 없거나 「없음」이면 None."""
    words = goal_words(value)
    return words if words and not GOAL_NONE.match(words) else None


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
