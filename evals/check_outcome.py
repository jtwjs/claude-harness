#!/usr/bin/env python3
"""결과 채점 case의 llm 채점기 기계 검사(ADR-020 ②). 파일을 쓰지 않는다.

사용: python3 evals/check_outcome.py [<evals 폴더>]   # 기본: 이 파일이 있는 폴더

- 대상: prompt.md 머리의 tags에 `outcome`이 있는 case
- 실패 1: case의 llm 채점기(graders/*.md 중 `type: llm`)가 3~4개가 아니다
- 실패 2: llm 채점기 본문에 첫 점검 regex 채점기 문구가 들어 있다.
  문구 = 발동 점검 case(`*-fire-*` · `*-quiet-*`)의 graders/*.md 중 `type: regex`인 파일의 본문 줄(빈 줄 제외).
  문구는 글자 그대로 찾는다(정규식으로 풀지 않는다). 풀면 `src/api|api/orders` 같은 줄이 경로를 적은 기준에 걸린다
- 종료: 0 통과 · 1 실패(실패 줄마다 `FAIL <case>/<파일>: <이유>`)
"""
import re
import sys
from pathlib import Path


def split_front(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def front_value(front: str, key: str) -> str:
    m = re.search(rf"^{key}:\s*(.*)$", front, re.M)
    return m.group(1).strip() if m else ""


def tags(case: Path):
    p = case / "prompt.md"
    if not p.is_file():
        return []
    raw = front_value(split_front(p)[0], "tags").strip("[]")
    return [t.strip().strip("'\"") for t in raw.split(",") if t.strip()]


def first_check_phrases(root: Path):
    phrases = set()
    for case in sorted(root.iterdir()):
        if not case.is_dir() or not re.search(r"-(fire|quiet)-", case.name):
            continue
        for g in sorted((case / "graders").glob("*.md")):
            front, body = split_front(g)
            if front_value(front, "type") != "regex":
                continue
            phrases.update(line.strip() for line in body.splitlines() if line.strip())
    return phrases


def main(argv) -> int:
    root = Path(argv[0]) if argv else Path(__file__).resolve().parent
    phrases = first_check_phrases(root)
    fails, checked = [], 0
    for case in sorted(root.iterdir()):
        if not case.is_dir() or "outcome" not in tags(case):
            continue
        checked += 1
        llm = []
        for g in sorted((case / "graders").glob("*.md")):
            front, body = split_front(g)
            if front_value(front, "type") == "llm":
                llm.append((g, body))
        if not 3 <= len(llm) <= 4:
            fails.append(f"FAIL {case.name}: llm 채점기 {len(llm)}개 (3~4개여야 한다)")
        for g, body in llm:
            for ph in sorted(phrases):
                if ph in body:
                    fails.append(f"FAIL {case.name}/{g.name}: 첫 점검 regex 문구 「{ph}」가 있다")
    for line in fails:
        print(line)
    print(f"outcome case {checked}개 · 첫 점검 문구 {len(phrases)}개 · 실패 {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
