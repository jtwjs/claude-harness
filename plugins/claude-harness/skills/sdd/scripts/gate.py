#!/usr/bin/env python3
"""구현 시작 관문 — 열린 「정할 것」이 있거나 세 장이 설계서와 다르거나 기준선이 안 섰으면 목록 + 종료 2.

설계 결정이 다 나기 전에 계획 · 구현을 시작하지 않게 한다(하네스 레포 ADR-022 D6 3번 · 하네스 레포 ADR-023 R1 · R2).
설계서의 조건이 옮기다 빠지거나, 옮긴 뒤 설계서만 바뀐 채로 시작하지 않게 한다(하네스 레포 ADR-077 D7 · D18).
옛 러너에서 옮겼다(하네스 레포 ADR-028). 문서는 읽기만 하고, 끝날 때 훅 기록에 한 줄을 남긴다(하네스 레포 ADR-136).

  python3 gate.py DOCS_DIR      상대 경로는 레포 루트 기준

종료 코드: 0 걸린 것 없음(ADR · PRD 가 없을 때 포함) · 2 막음. 첫 줄이 까닭을 가른다
  기준선 N줄 · 열린 「정할 것」 N개 · 글이 다름 N곳 · 견주다 오류(글을 읽지 못함. 예외 이름과 글을 그대로 낸다)

세는 것:
  ADR.md  제목에 「결정할 것」이 든 절 안의 표에서 주체 칸이 빈 행. 주체 칸이 없는 표는 모든 행
  PRD.md  「남은 ⚠️」 제목 절 또는 불렛 라벨 아래 첫 단 항목. 「→ 결정:」 · 「막지 않음:」 · 「없음」 항목은 뺀다
  복사한 칸  PRD 복사 자리의 글이 설계서에서 다시 뽑은 글(docs_copy.py)과 다르거나, 있어야 할 자리가 없음
  지문       세 장 머리의 설계서 지문이 지금 설계서와 다르거나 없음
  기준선     설계서 「기준선」 칸이 비었거나 동의 표시가 없음 · 「추정 모음」의 사용자만 아는 뜻에 열린 줄(baseline_check.py).
             설계서나 그 칸이 없으면 세지 않는다

견주지 않는 때: 설계서가 없음 · 옛 꼴(PRD에 복사 표시가 없고 세 장에 지문도 없음. 한 줄로 알린다)
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
import baseline_check  # noqa: E402
import docs_copy  # noqa: E402
from docs_copy import cells as _cells  # noqa: E402
sys.path.append(str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import hook_fail  # noqa: E402

_LIST_ITEM = r"(?:[-*+]|\d+[.)])"   # 불렛 · 번호 목록
_OPEN_MARK = "남은 ⚠"   # 변이 선택자(U+FE0F) 있든 없든


def _md_heading(ln: str):
    m = re.match(r"^(#+)\s+(.*)$", ln)
    return (len(m.group(1)), m.group(2)) if m else None


def _prd_open(t: str) -> bool:
    return "→ 결정:" not in t and "막지 않음:" not in t and not re.match(r"없음(?:$|[\s(])", t)


def _adr_open(text: str) -> list:
    out = []
    level, header, owner = None, None, None   # 「결정할 것」 절 급 · 지금 표 머리 · 주체 칸 번호
    for ln in text.splitlines():
        h = _md_heading(ln)
        if h:
            if level is not None and h[0] <= level:
                level = None
            if "결정할 것" in h[1]:
                level = h[0]
            header = None
            continue
        if level is None:
            continue
        if not ln.lstrip().startswith("|"):
            header = None
            continue
        cells = _cells(ln)
        if header is None:
            header = cells
            owner = next((i for i, c in enumerate(cells) if "주체" in c), None)
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        if owner is None or owner >= len(cells) or not cells[owner]:
            out.append(f"ADR {cells[0]}: {cells[1] if len(cells) > 1 else ''}".rstrip())
    return out


def _prd_open_items(text: str) -> list:
    out = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        h = _md_heading(ln)
        label = re.match(rf"^(\s*){_LIST_ITEM}\s+(?:\*\*)?{_OPEN_MARK}️?(?:\*\*)?(.*)$", ln)
        if h and _OPEN_MARK in h[1]:
            j = i + 1
            while j < len(lines) and not ((hh := _md_heading(lines[j])) and hh[0] <= h[0]):
                j += 1
        elif label:
            ind = len(label.group(1))
            inline = re.sub(r"^[\s*:：—–-]+", "", label.group(2)).strip()   # 라벨 줄에 붙여 쓴 내용 — 앞 ** · : · 줄표는 벗긴다
            if inline and not inline.startswith("(") and _prd_open(inline):
                out.append(f"PRD: {inline}")
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip()) > ind):
                j += 1
        else:
            i += 1
            continue
        bullets = [(len(m.group(1)), m.group(2)) for m in
                   (re.match(rf"^(\s*){_LIST_ITEM}\s+(.*?)\s*$", x) for x in lines[i + 1:j]) if m]
        top = min((b[0] for b in bullets), default=0)
        out += [f"PRD: {t}" for k, t in bullets if k == top and _prd_open(t)]   # 「- 없음 (…)」은 항목 없음 표시
        i = j
    return out


def open_decisions(docs_dir) -> list:
    d = Path(docs_dir)
    out = []
    if (d / "ADR.md").is_file():
        out += _adr_open((d / "ADR.md").read_text(encoding="utf-8"))
    if (d / "PRD.md").is_file():
        out += _prd_open_items((d / "PRD.md").read_text(encoding="utf-8"))
    return out


def baseline_items(d: Path) -> list:
    doc = d / "DESIGN-DOC.md"
    if not doc.is_file():
        return []
    return [f"기준선: {p}" for p in baseline_check.problems(doc.read_text(encoding="utf-8-sig")) or []]


def main(argv, note) -> int:
    if len(argv) != 1:
        print("사용: gate.py DOCS_DIR", file=sys.stderr)
        return 2
    d = note["place"] = docs_copy.docs_dir(argv[0])
    items, state, diffs, base, errors = [], "", [], [], []
    try:
        items = open_decisions(d)
    except Exception as e:   # 못 읽은 글을 통과로 세지 않는다
        errors.append(f"「정할 것」을 읽다: {type(e).__name__}: {e}")
    try:
        state, diffs = docs_copy.compare(d)
    except Exception as e:
        errors.append(f"설계서와 세 장을 견주다: {type(e).__name__}: {e}")
    try:
        base = baseline_items(d)
    except Exception as e:
        errors.append(f"기준선을 읽다: {type(e).__name__}: {e}")
    has_docs = (d / "ADR.md").is_file() or (d / "PRD.md").is_file()
    old = "세 장이 옛 꼴이라 설계서와 견주지 않는다" if state == "옛 꼴" and has_docs else ""
    if not items and not diffs and not base and not errors:
        if not has_docs:
            note.update(result="skip", detail="nodocs")
            print(f"구현 시작 관문: ADR · PRD 없음 — 막지 않는다 ({d})")   # 경로 오타와 가를 수 있게
        else:
            print("구현 시작 관문: 열린 「정할 것」 0" + (" · 설계서와 다른 글 0" if state == "견줌" else ""))
        if old:
            print(old)
        return 0
    if items or diffs or base:   # 견주다 오류만 있으면 막은 것이 아니라 못 본 것이다
        note["result"] = "blocked"
        # 낱말의 뜻은 records.json 의 values.detail 에 있다. 정본 검사가 detail 이 든 줄의 글자를 읽어서 한 줄에 둔다
        note["detail"] = "+".join(w for w, hit in (("baseline", base), ("open", items), ("differs", diffs)) if hit)
    why = []
    if errors:
        why.append("견주다 오류")
    if base:
        why.append(f"기준선 {len(base)}줄 — 설계서의 기준선 · 추정 모음을 닫은 뒤 다시")
    if items:
        why.append(f"열린 「정할 것」 {len(items)}개 — 지휘(또는 사람)에게 묻고 닫은 뒤 다시")
    if diffs:
        why.append(f"글이 다름 {len(diffs)}곳 — 줄마다 적은 법대로 고친 뒤 다시")
    print("구현 시작 관문: " + " · ".join(why))
    for it in errors + base + items + diffs:
        print(f"  - {it}")
    if old:
        print(old)
    return 2


if __name__ == "__main__":
    hook_fail.gate("gate", lambda note: main(sys.argv[1:], note), {0: "pass"})
