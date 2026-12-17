#!/usr/bin/env python3
"""학습 카드 검사 · 저장소 세션 이름 읽기 (하네스 레포 ADR-066).

카드 꼴 정본: docs/learning-level.md. 목록 정본: docs/learning-lists.md(이 스크립트 위치 기준).
카드: 글 안에서 첫째 줄이 「열쇠 」로 시작하는 첫 코드 블록(``` 로 열고 닫음).

Usage:
    catalog_card.py check <파일>   # 카드 검사. 「-」면 stdin
    catalog_card.py to             # 지휘 설정의 secondBrain.session 을 한 줄로 낸다

설정: CLAUDE_CONDUCTOR_CONFIG(테스트용) 또는 ~/.claude/conductor.json
읽기만 한다. 파일을 쓰지 않고, 네트워크 · git 을 부르지 않는다.

Exit: 0 check: stdout JSON 하나 / to: stdout 세션 이름 한 줄
      1 check: 걸린 것마다 stdout 「card: <무엇>」 한 줄
        to: 설정 없음 · 깨짐 · 칸 없음 · 문자열 아님 · 빈 값. stderr 이유 한 줄
      2 카드 없음 · 파일 못 읽음 · 목록 문서 못 읽음 · 사용법 틀림. stderr 한 줄
"""
import json
import os
import re
import sys
from pathlib import Path

USAGE = "사용법: catalog_card.py check <파일|-> | to"
LISTS = Path(__file__).resolve().parent.parent / "docs" / "learning-lists.md"
REQUIRED_KEYS = {
    "source_kind": re.compile(r"^[a-z0-9-]+$"),
    "repo": re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$"),
    "pr": re.compile(r"^(\d+|-)$"),
    "issue": re.compile(r"^(\d+(,\d+)*|-)$"),
    "session": re.compile(r"^\S+$"),
    "date": re.compile(r"^\d{4}-\d{2}-\d{2}$"),
    "harness": re.compile(r"^\d+\.\d+\.\d+$"),
    "model": re.compile(r"^\S+$"),
}
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TECH_RE = re.compile(r"^(.+?) \[(.+)\]$")
SAME_ABOVE = ("위와 같", "위 세 줄", "위 요약")
FIELDS = ("slug", "form", "tech", "area", "keywords")
FORMS = ("지식", "패턴")


def _die(code: int, msg: str):
    print(f"catalog_card: {msg}", file=sys.stderr)
    sys.exit(code)


def _load_lists() -> dict:
    try:
        text = LISTS.read_text(encoding="utf-8")
    except OSError as e:
        _die(2, f"목록 문서를 못 읽음: {e}")
    lists, cur = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = lists.setdefault(line[3:].strip(), [])
        elif cur is not None and line.startswith("- "):
            cur.append(line[2:].split(" — ", 1)[0].strip())
    return lists


def _find_card(text: str):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith("```"):
                j += 1
            body = lines[i + 1:j]
            if body and body[0].startswith("열쇠 "):
                return body
            i = j + 1
        else:
            i += 1
    return None


def _split(v: str) -> list:
    return [x.strip() for x in v.split(",") if x.strip()]


def check(src: str) -> int:
    try:
        text = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        _die(2, f"파일을 못 읽음: {e}")
    lists = _load_lists()
    card = _find_card(text)
    if card is None:
        _die(2, "카드 없음: 첫 줄이 「열쇠 」인 코드 블록이 없다")

    errs = []
    out = {}
    for pair in card[0][len("열쇠 "):].split():
        k, sep, v = pair.partition("=")
        if not sep:
            errs.append(f"열쇠 줄: 「키=값」 꼴이 아님 {pair}")
            continue
        out[k] = v
    for k, rx in REQUIRED_KEYS.items():
        if k not in out:
            errs.append(f"열쇠 줄: {k} 없음")
        elif not rx.match(out[k]) or (k == "repo" and (
                out[k].endswith(".git") or any(p in (".", "..") for p in out[k].split("/")))):
            errs.append(f"열쇠 줄: {k} 꼴이 틀림 ({out[k]})")

    rest = card[1:]
    # 작업 요약
    summary = []
    if "작업 요약" not in [ln.strip() for ln in rest]:
        errs.append("작업 요약: 칸 없음")
    else:
        start = [ln.strip() for ln in rest].index("작업 요약") + 1
        for ln in rest[start:]:
            if ln.startswith("목적"):
                break
            if ln.strip():
                summary.append(ln.strip())
        lo, hi = (3, 3) if out.get("source_kind") == "sdd" else (1, 3)
        if not lo <= len(summary) <= hi:
            want = "3줄" if lo == hi else "1 ~ 3줄"
            errs.append(f"작업 요약: {want}이어야 함 ({len(summary)}줄)")
        if any(s in ln for ln in summary for s in SAME_ABOVE):
            errs.append("작업 요약: 「위와 같음」 대신 세 줄 요약을 그대로 넣는다")
    out["summary"] = summary

    # 개념 블록
    # 개념 칸은 목적 줄 다음부터 읽는다. 작업 요약 · 목적 줄의 낱말을 칸으로 읽지 않게 한다
    after = [ln.strip() for ln in rest].index("작업 요약") + 1 if "작업 요약" in [ln.strip() for ln in rest] else 0
    purpose = next((i for i in range(after, len(rest)) if rest[i].startswith("목적")), None)
    body = rest[purpose + 1:] if purpose is not None else rest
    blocks = []
    orphan = None
    for ln in body:
        head, _, val = ln.partition(" ")
        if head == "name":
            blocks.append({"name": val.strip(), "_twice": []})
        elif head in FIELDS and not blocks:
            orphan = orphan or head
        elif blocks and head in FIELDS:
            if head in blocks[-1] and head not in blocks[-1]["_twice"]:
                blocks[-1]["_twice"].append(head)
            blocks[-1][head] = val.strip()
    if orphan:
        errs.append(f"개념 블록: name 줄 없이 {orphan}")
    if not 1 <= len(blocks) <= 3:
        errs.append(f"개념 블록: 1 ~ 3개여야 함 ({len(blocks)}개)")
    new = {"source_kind": [], "category": [], "area": []}
    concepts = []
    cats_known = lists.get("기술 카테고리", [])
    areas_known = lists.get("문제 분야", [])
    for n, b in enumerate(blocks, 1):
        tag = f"개념 {n}({b['name']})"
        if not b["name"]:
            tag = f"개념 {n}"
            errs.append(f"{tag}: name 값 없음")
        for f in b["_twice"]:
            errs.append(f"{tag}: {f} 칸이 두 번 — name 줄이 빠졌나")
        for f in FIELDS:
            if not b.get(f):
                errs.append(f"{tag}: {f} 없음")
        slug = b.get("slug", "")
        if slug and not SLUG_RE.match(slug):
            errs.append(f"{tag}: slug 꼴이 틀림 ({slug})")
        form = b.get("form", "")
        if form and form not in FORMS:
            errs.append(f"{tag}: form 은 {' · '.join(FORMS)} 중 하나 ({form})")
        techs, cats = [], []
        for item in _split(b.get("tech", "")):
            m = TECH_RE.match(item)
            if not m:
                errs.append(f"{tag}: tech 「이름 [카테고리]」 꼴이 아님 ({item})")
                continue
            techs.append(m.group(1).strip())
            cats.append(m.group(2).strip())
            base = m.group(2).split("/", 1)[0].strip()
            if base not in cats_known and m.group(2).strip() not in new["category"]:
                new["category"].append(m.group(2).strip())
        if b.get("tech") and not _split(b["tech"]):
            errs.append(f"{tag}: tech 값 없음")
        area = _split(b.get("area", ""))
        for a in area:
            if a not in areas_known and a not in new["area"]:
                new["area"].append(a)
        if b.get("area") and not area:
            errs.append(f"{tag}: area 값 없음")
        kw = _split(b.get("keywords", ""))
        if b.get("keywords") and not kw:
            errs.append(f"{tag}: keywords 값 없음")
        concepts.append({"name": b["name"], "slug": slug, "form": form, "tech": techs, "category": cats,
                         "area": area, "keywords": kw})
    out["concepts"] = concepts

    # 내 한 줄
    idx = next((i for i, ln in enumerate(rest) if ln.startswith("내 한 줄")), None)
    if idx is None:
        errs.append("내 한 줄: 칸 없음")
    elif rest[idx][len("내 한 줄"):].strip() or any(ln.strip() for ln in rest[idx + 1:]):
        errs.append("내 한 줄: 사용자만 채운다. 비워 둔다")

    sk = out.get("source_kind")
    if sk and sk not in lists.get("source_kind", []):
        new["source_kind"].append(sk)
    out["new"] = new

    if errs:
        for e in errs:
            print(f"card: {e}")
        return 1
    print(json.dumps(out, ensure_ascii=False))
    return 0


def to() -> int:
    path = Path(os.environ.get("CLAUDE_CONDUCTOR_CONFIG") or Path.home() / ".claude" / "conductor.json")
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        _die(1, f"지휘 설정 없음: {path}")
    except ValueError:
        _die(1, f"지휘 설정이 깨짐: {path}")
    sb = cfg.get("secondBrain") if isinstance(cfg, dict) else None
    name = sb.get("session") if isinstance(sb, dict) else None
    if name is None:
        _die(1, "지휘 설정에 secondBrain.session 칸이 없음")
    if not isinstance(name, str):
        _die(1, "secondBrain.session 이 문자열이 아님")
    if not name.strip():
        _die(1, "secondBrain.session 이 비었음")
    print(name.strip())
    return 0


def main(argv: list) -> int:
    if len(argv) == 2 and argv[0] == "check":
        return check(argv[1])
    if argv == ["to"]:
        return to()
    _die(2, USAGE)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
