#!/usr/bin/env python3
"""설계서의 틀리면 안 되는 칸을 PRD에 복사하고, 세 장에 설계서의 지문을 적는다(하네스 레포 ADR-077 D7 · D16 · D17 · D18).

  python3 docs_copy.py DOCS_DIR            복사: 설계서의 정한 칸을 PRD의 복사 자리에 넣는다
  python3 docs_copy.py DOCS_DIR --stamp    지문: 세 장 머리에 설계서 칸마다의 지문을 적고, 바뀐 칸 이름을 낸다
  상대 경로는 레포 루트 기준

복사하는 칸(설계서 → PRD 제목):
  테스트 계획 → 수용 조건 · 6. 목표와 비목표(하위 칸까지) → 범위 · 8. 상황별 동작 → 상황별 동작
  우리 칸의 「제약」 · 「가정」 · 「비기능」 항목(들여 쓴 줄까지) → 같은 이름
  추정 모음이 있으면 「가정」은 거기서 뽑는다: 「확인하면 아는 사실」의 열린 줄(- [ ])과 「만들어 봐야 아는 것」의 줄.
    복사 표시의 이름은 그대로 「우리 칸의 가정」이다. 바꾸면 이미 쓴 PRD가 관문에서 걸린다
  4. 고른 안과 버린 안 → 결정. 주제 · 고른 안 · 주체 열만. 표가 아니면 복사하지 않고 알린다

복사 자리: PRD 제목 바로 아래의 두 줄 사이. 자리 밖의 글은 바꾸지 않는다. 코드 울타리 안의 제목 · 표시 줄은 세지 않는다.
  <!-- 복사 시작: 테스트 계획 -->
  <!-- 복사 끝: 테스트 계획 -->
PRD가 없으면 제목과 복사 자리만 든 PRD를 만든다.

지문은 --stamp만 적는다. 복사가 같이 적으면 고쳐 쓴 글을 다시 보지 않고도 시작 관문(gate.py)이 풀린다.

종료 코드: 0 했음 · 2 하지 않음(이유는 stderr. 파일은 하나도 바꾸지 않는다). 설계서는 쓰지 않는다.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
from design_doc_check import FENCE, cell, hit  # noqa: E402

DESIGN = "DESIGN-DOC.md"
DOCS = ("PRD.md", "ARCHITECTURE.md", "ADR.md")
DECISIONS = "4. 고른 안과 버린 안"
SECTIONS = [   # (표시에 쓰는 칸 이름, PRD 제목)
    ("테스트 계획", "수용 조건"),
    ("6. 목표와 비목표", "범위"),
    ("8. 상황별 동작", "상황별 동작"),
]
OURS = "우리 칸"
OUR_ITEMS = ("제약", "가정", "비기능")   # 항목 머리 = PRD 제목
GUESSES = "추정 모음"
GUESS_GROUPS = ("사용자만 아는 뜻", "확인하면 아는 사실", "만들어 봐야 아는 것")
DECISION_COLS = ("주제", "고른 안", "주체")
PRD_TITLES = ("무엇을", "왜", "키워드", "사용자 시나리오와 흐름", "범위", "상황별 동작", "비기능",
              "제약", "가정", "결정", "수용 조건", "남은 ⚠️")

TITLE_OF = {name: title for name, title in SECTIONS}
TITLE_OF.update({f"{OURS}의 {k}": k for k in OUR_ITEMS})
TITLE_OF[DECISIONS] = "결정"
NAME_OF = {title: name for name, title in TITLE_OF.items()}

_ANY_HEADING = re.compile(r"^ {0,3}#{1,6}\s+\S")
_TOP_HEADING = re.compile(r"^ {0,3}#{1,3}\s+\S")
_HEADING_LEVEL = re.compile(r"^ {0,3}(#{1,6})\s+\S")
_GUESS_NAME = r"[*_]*(" + "|".join(GUESS_GROUPS) + r")[*_]*\s*"
_GUESS_HEADING = re.compile(r"^\s*(#{1,6})\s+" + _GUESS_NAME + r"(?:$|[^\w\s])")
_GUESS_LINE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?" + _GUESS_NAME + r"(?:[(（](?:[^()（）]|\([^()]*\))*[)）])?[*_]*\s*[:：]?[*_]*\s*$")
_MARK_LIKE = re.compile(r"^ {0,3}<!--\s*복사 (?:시작|끝)")
_MARK = re.compile(r"^ {0,3}<!--\s*복사 (시작|끝):\s*(.+?)\s*-->\s*$")
_MARK_TEXT = re.compile(r"<!--\s*복사 (?:시작|끝)")
_STAMP_LIKE = re.compile(r"^ {0,3}<!--\s*설계서 지문")
_STAMP = re.compile(r"^ {0,3}<!--\s*설계서 지문:\s*(.*?)\s*-->\s*$")
_STAMP_ITEM = re.compile(r"(.+?)=([0-9a-f]{8})(?: · |$)")
OPEN_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[ \]")
_ITEM = re.compile(r"^(?:[-*+]|\d+[.)])\s+(.*)$")


class Refused(Exception):
    """글의 꼴 때문에 하지 않는다. 메시지가 이유다."""


# ── 글 읽기 ──────────────────────────────────────────────

def docs_dir(arg) -> Path:
    d = Path(arg)
    if d.is_absolute():
        return d
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return (Path(r.stdout.strip()) if r.returncode == 0 else Path.cwd()) / d


def read(path: Path) -> str:
    return path.read_bytes().decode("utf-8")   # 줄 끝 글자와 BOM을 그대로 둔다


def to_lines(text: str) -> list:
    """견줄 때 쓰는 줄. splitlines()는 U+2028 같은 글자에서도 잘라서 쓰지 않는다."""
    return [l[:-1] if l.endswith("\r") else l for l in text.lstrip("\ufeff").split("\n")]


def fenced(lines: list):
    """(줄마다 코드 울타리 안인가, 끝까지 안 닫혔나). 울타리 줄도 안으로 센다."""
    flags, fence = [], None
    for l in lines:
        m = FENCE.match(l)
        if fence is None:
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fence = (m.group(1)[0], len(m.group(1)))
            flags.append(fence is not None)
            continue
        flags.append(True)
        if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
            fence = None
    return flags, fence is not None


def trim(lines: list) -> list:
    a, b = 0, len(lines)
    while a < b and not lines[a].strip():
        a += 1
    while b > a and not lines[b - 1].strip():
        b -= 1
    return lines[a:b]


def _even_row(l: str, rule: bool) -> str:
    """표 한 줄을 칸 너비와 상관없는 꼴로. 칸 글자와 칸 수(빈 칸 포함)는 그대로다. rule은 구분 줄."""
    parts = re.split(r"(?<!\\)\|", l.strip())[1:]
    if len(parts) > 1 and not parts[-1]:   # 줄 끝 | 뒤의 빈 글자. 빈 칸이 아니다
        parts.pop()
    row = [c.strip() for c in parts]
    if rule and all(re.fullmatch(r":?-+:?", c) for c in row):
        row = [re.sub(r"-+", "-", c) for c in row]
    return l[:len(l) - len(l.lstrip())] + "| " + " | ".join(row) + " |"


def norm(lines: list) -> list:
    """견줄 때만 쓰는 꼴. 커밋할 때 표의 칸 너비를 맞추는 도구가 있어도 같은 글로 본다. 코드 울타리 안은 글자 그대로다."""
    out, nth = [], 0   # nth: 표 안에서 몇째 줄인가
    for l, inside in zip(lines, fenced(lines)[0]):
        nth = nth + 1 if not inside and l.lstrip().startswith("|") else 0
        out.append((_even_row(l, nth == 2) if nth else l).rstrip())
    return trim(out)


def cells(ln: str) -> list:
    """표 한 줄의 칸 — 셀 안 `\\|` 는 칸 나눔이 아니다."""
    parts = re.split(r"(?<!\\)\|", ln.strip())
    if parts and not parts[0].strip():
        parts = parts[1:]
    if parts and not parts[-1].strip():
        parts = parts[:-1]
    return [c.strip() for c in parts]


def find_heading(lines, flags, level, name, where):
    """제목 줄 번호. 없으면 None. 이름이 똑같은 것이 먼저고, 둘 이상이면 고르지 않는다."""
    want = (level, re.sub(r"^\d+\.\s*", "", name))
    heads = [(i, c) for i, l in enumerate(lines) if not flags[i] and (c := cell(l))]
    found = [i for i, c in heads if c == want] or [i for i, c in heads if hit(want, c)]
    if len(found) > 1:
        raise Refused(f"{where}에 「{name}」 제목이 {len(found)}개라 어느 것인지 모른다")
    return found[0] if found else None


def body_range(lines, flags, start, stop):
    """제목 줄 start 아래 본문의 (처음, 끝). stop에 맞는 다음 제목 앞까지."""
    end = start + 1
    while end < len(lines) and (flags[end] or not stop(lines[end])):
        end += 1
    return start + 1, end


# ── 설계서에서 뽑기 ───────────────────────────────────────

def our_items(lines, flags, notices) -> dict:
    """「우리 칸」의 항목을 머리 이름으로 나눈다. 항목은 다음 첫 단 항목 앞까지 이어지는 들여 쓴 줄을 품는다."""
    out = {k: [] for k in OUR_ITEMS}
    current, stray, labelled = None, [], False
    for i, l in enumerate(lines):
        if flags[i] and current is not None and (l.startswith((" ", "\t")) or (i and flags[i - 1])):
            current.append(l)
            continue
        m = None if flags[i] else _ITEM.match(l)
        if m:
            head, colon, _ = re.sub(r"\(.*?\)", "", m.group(1)).replace("*", "").replace("：", ":").partition(":")
            keys = [k for k in OUR_ITEMS if re.match(rf"\s*{k}(?:$|[\s:·,/])", head)]
            if keys and colon and any(k in head for k in OUR_ITEMS if k != keys[0]):
                raise Refused(f"설계서 「{OURS}」의 항목 하나에 이름이 둘이다. 나눠 쓴다: {l[:60]}")
            current = out[keys[0]] if keys else []
            labelled = labelled or bool(keys)
            if not keys and "사람이 볼 것" not in head:
                stray.append(l)
            current.append(l)
        elif not l.strip():
            if current is not None:
                current.append(l)
        elif current is not None and (l.startswith((" ", "\t")) or (
                lines[i - 1].strip() and not flags[i] and not _ANY_HEADING.match(l) and not l.startswith(("|", ">", "<")))):
            current.append(l)   # 들여 쓴 줄, 또는 빈 줄 없이 이어 쓴 문단
        else:
            current = None
            stray.append(l)
    if stray and not labelled:
        raise Refused(f"설계서 「{OURS}」에 「- 제약:」 · 「- 가정:」 · 「- 비기능 수치:」로 시작하는 항목이 없다")
    notices += [f"설계서 「{OURS}」의 이 줄은 복사하지 않았다: {l.strip()[:60]}" for l in stray]
    return {k: trim(v) for k, v in out.items()}


def _guess_group(line):
    """묶음 이름 줄이면 (이름, 제목 급). 문단 · 목록 줄이면 급은 7이고, 이름 뒤에 괄호와 콜론만 올 수 있다. 아니면 None."""
    if m := _GUESS_HEADING.match(line):
        return m.group(2), len(m.group(1))
    m = _GUESS_LINE.match(line)
    return (m.group(1), 7) if m else None


def guess_items(lines, flags) -> dict:
    """「추정 모음」의 {묶음 이름: 항목 목록}. 있는 묶음만 든다. 항목은 첫 줄과 더 들여 쓴 줄이고, 빈 줄은 뺀다.

    묶음은 다음 묶음 이름까지다. 항목 안의 더 들여 쓴 줄은 묶음 이름으로 보지 않는다. 세 이름이 아닌 제목이 나와도 끝난다(묶음 이름이 제목이면 같은 급이나 윗급만).
    """
    out, group, level, current, indent = {}, None, 7, None, 0
    for l, inside in zip(lines, flags):
        text = l.lstrip()
        depth = len(l) - len(text)
        if inside or not text:
            if current is not None and text:
                current.append(l)
            continue
        label = None if current is not None and depth > indent else _guess_group(l)
        heading = _HEADING_LEVEL.match(l)
        if label:
            (group, level), current = label, None
            out.setdefault(group, [])
        elif heading:
            current = None
            if level == 7 or len(heading.group(1)) <= level:
                group = None
        elif _ITEM.match(text) and (current is None or depth <= indent):
            current, indent = [text], depth
            if group:
                out[group].append(current)
        elif depth and current is not None:
            current.append(l[min(depth, indent):])
        else:
            current = None
    return out


def assumptions(lines, flags) -> list:
    """PRD 「가정」에 넣을 줄: 아직 확인 안 한 사실과 만들어 봐야 아는 것."""
    groups = guess_items(lines, flags)
    picked = [i for i in groups.get("확인하면 아는 사실", []) if OPEN_ITEM.match(i[0])] + groups.get("만들어 봐야 아는 것", [])
    return [l for item in picked for l in item]


def decision_table(lines, flags, notices):
    """주제 · 고른 안 · 주체 열만 뽑은 표. 그런 표가 없으면 None."""
    rows, rest, i, found = [], 0, 0, False
    while i < len(lines):
        if flags[i] or not lines[i].lstrip().startswith("|"):
            rest += bool(lines[i].strip())
            i += 1
            continue
        j = i
        while j < len(lines) and not flags[j] and lines[j].lstrip().startswith("|"):
            j += 1
        block = [cells(l) for l in lines[i:j]]
        head = block[0]
        at = [[n for n, c in enumerate(head) if (col in c if col == "주체" else c.startswith(col))]
              for col in DECISION_COLS]
        is_table = len(block) > 1 and all(re.fullmatch(r":?-+:?", c) for c in block[1])
        if is_table and all(len(a) == 1 for a in at):
            found = True
            for n, row in enumerate(block[2:]):
                if len(row) != len(head):
                    raise Refused(f"설계서 「{DECISIONS}」 표의 칸 수가 머리({len(head)})와 다르다({len(row)}): "
                                  f"{lines[i + 2 + n].strip()[:60]}")
                rows.append([row[a[0]] for a in at])
        else:
            rest += j - i
        i = j
    if not found:
        if rest:
            notices.append(f"설계서 「{DECISIONS}」이 주제 · 고른 안 · 주체 열이 있는 표가 아니라 복사하지 않았다")
        else:
            notices.append(f"설계서 「{DECISIONS}」이 비어 있어 복사하지 않았다")
        return None
    if rest:
        notices.append(f"설계서 「{DECISIONS}」의 표 밖 글 {rest}줄은 복사하지 않았다")
    return ["| " + " | ".join(r) + " |" for r in [list(DECISION_COLS), ["---"] * 3] + rows]


def extract(design: str):
    """({칸 이름: 줄 목록}, 알릴 것). 「고른 안과 버린 안」이 표가 아니면 그 칸은 빠진다."""
    lines = to_lines(design)
    flags, unclosed = fenced(lines)
    if unclosed:
        raise Refused("설계서에 닫지 않은 코드 울타리가 있어 칸의 끝을 모른다")
    out, notices, missing, found = {}, [], [], {}
    for name in [n for n, _ in SECTIONS] + [OURS, DECISIONS]:
        at = find_heading(lines, flags, 3, name, "설계서")
        if at is None:
            missing.append(name)
        else:
            found[name] = body_range(lines, flags, at, _TOP_HEADING.match)
    if missing:
        raise Refused("설계서에 칸이 없다(옛 꼴이면 손으로 옮긴다): " + " · ".join(missing))
    for name, _ in SECTIONS:
        a, b = found[name]
        out[name] = trim(lines[a:b])
        if not out[name]:
            notices.append(f"설계서 「{name}」 칸이 비어 있다. 복사 자리를 비워 둔다")
    a, b = found[OURS]
    ours = our_items(lines[a:b], flags[a:b], notices)
    source = {k: f"「{OURS}」에 「{k}」 항목이" for k in OUR_ITEMS}
    at = find_heading(lines, flags, 2, GUESSES, "설계서")
    if at is not None:
        if ours["가정"]:
            notices.append(f"설계서 「{OURS}」의 「가정」 항목은 복사하지 않았다. 가정은 「{GUESSES}」에서 뽑는다")
        a, b = body_range(lines, flags, at, lambda l: re.match(r"^ {0,3}#{1,2}\s+\S", l))
        ours["가정"] = assumptions(lines[a:b], flags[a:b])
        source["가정"] = f"「{GUESSES}」에 확인 안 한 사실과 만들어 봐야 아는 것이"
    notices += [f"설계서 {source[k]} 없다. 복사 자리를 비워 둔다" for k in OUR_ITEMS if not ours[k]]
    out.update({f"{OURS}의 {k}": v for k, v in ours.items()})
    a, b = found[DECISIONS]
    table = decision_table(lines[a:b], flags[a:b], notices)
    if table is not None:
        out[DECISIONS] = table

    plan = next((cells(l) for l in out["테스트 계획"] if l.lstrip().startswith("|")), None)
    lost = [c for c in ("맡는 쪽", "사람이 볼 것") if plan is not None and not any(h.startswith(c) for h in plan)]
    if lost:
        notices.append("설계서 「테스트 계획」 표에 열이 없다: " + " · ".join(lost))
    for name, body in out.items():
        if any(_MARK_TEXT.search(l) for l in body):
            raise Refused(f"설계서 「{name}」 칸에 복사 표시 글자가 있어 넣으면 자리가 깨진다")
        if fenced(body)[1]:
            raise Refused(f"설계서 「{name}」에서 뽑은 글에 닫지 않은 코드 울타리가 있다")
    return out, notices


# ── PRD의 복사 자리 ───────────────────────────────────────

def slots(lines, flags) -> dict:
    """{칸 이름: (시작 표시 줄, 끝 표시 줄)}"""
    out, opened = {}, None
    for i, l in enumerate(lines):
        if flags[i] or not _MARK_LIKE.match(l):
            continue
        m = _MARK.match(l)
        if not m or m.group(2) not in TITLE_OF:
            raise Refused(f"PRD의 복사 표시를 읽을 수 없다: {l.strip()[:80]}")
        kind, name = m.groups()
        if kind == "시작":
            if opened:
                raise Refused(f"PRD의 복사 자리 「{opened[0]}」에 끝 표시가 없다")
            if name in out:
                raise Refused(f"PRD에 복사 자리 「{name}」이 둘이다")
            opened = (name, i)
        else:
            if not opened or opened[0] != name:
                raise Refused(f"PRD의 복사 끝 표시 「{name}」에 맞는 시작 표시가 없다")
            out[name] = (opened[1], i)
            opened = None
    if opened:
        raise Refused(f"PRD의 복사 자리 「{opened[0]}」에 끝 표시가 없다")
    return out


def slot_block(name, body) -> list:
    inner = [""] + body + [""] if body else []
    return [f"<!-- 복사 시작: {name} -->"] + inner + [f"<!-- 복사 끝: {name} -->"]


def new_prd(design: str, parts: dict) -> str:
    lines = to_lines(design)
    flags, _ = fenced(lines)
    title = next((m.group(1) for i, l in enumerate(lines)
                  if not flags[i] and (m := re.match(r"^ {0,3}#\s+(.*?)\s*$", l))), "")
    title = re.sub(r"\s*설계 ?(?:문서|서)(?=\s*(?:\([^()]*\))?$)", "", title)
    out = [f"# PRD: {title}".rstrip(": ")]
    for t in PRD_TITLES:
        out += ["", f"## {t}"]
        name = NAME_OF.get(t)
        if name in parts:
            out += [""] + slot_block(name, parts[name])
    return "\n".join(out) + "\n"


def filled_prd(prd: str, parts: dict) -> str:
    """복사 자리 안만 바꾼 PRD."""
    raw = prd.split("\n")   # \r 을 품은 원래 줄. 자리 밖은 이 줄을 그대로 돌려준다
    lines = to_lines(prd)
    flags, unclosed = fenced(lines)
    if unclosed:
        raise Refused("PRD에 닫지 않은 코드 울타리가 있어 자리를 찾을 수 없다")
    have = slots(lines, flags)
    if DECISIONS in have and DECISIONS not in parts:
        raise Refused(f"PRD에 전에 복사한 결정 표가 있는데 설계서 「{DECISIONS}」이 이제 표가 아니다. 설계서를 표로 고친다")
    eol = "\r" if "\r\n" in prd else ""
    edits, absent, written = [], [], []
    for name, body in parts.items():
        block = [l + eol for l in slot_block(name, body)]
        if name in have:
            a, b = have[name]
            edits.append((a + 1, b, block[1:-1]))
            continue
        title = TITLE_OF[name]
        at = find_heading(lines, flags, 2, title, "PRD")
        if at is None:
            absent.append(title)
            continue
        a, b = body_range(lines, flags, at, lambda l: re.match(r"^ {0,3}#{1,2}\s+\S", l))
        if any(l.strip() for l in lines[a:b]):
            written.append(title)
            continue
        tail = [eol] if b < len(lines) else [""]
        if at == len(raw) - 1 and eol and not raw[at].endswith("\r"):
            raw[at] += eol
        edits.append((a, b, [eol] + block + tail))
    if written:
        raise Refused("PRD의 이 제목 아래에 복사 자리 없이 글이 있다(덮지 않는다. 새 꼴이면 그 글을 옮긴 뒤 다시 부른다): " + " · ".join(written))
    if absent:
        raise Refused("PRD에 제목이 없다. 빈 제목을 더한 뒤 다시 부른다: " + " · ".join(f"## {t}" for t in absent))
    for a, b, new in sorted(edits, reverse=True):
        raw[a:b] = new
    return "\n".join(raw)


# ── 지문 ─────────────────────────────────────────────────

def fingerprints(design: str) -> dict:
    """{칸 이름: sha256 앞 8자}. 칸은 ## · ### 제목에서 다음 ## · ### 앞까지다. 제목 줄도 센다."""
    lines = to_lines(design)
    flags, _ = fenced(lines)
    groups = [("맨 앞 글", [])]
    for i, l in enumerate(lines):
        c = None if flags[i] else cell(l)
        if c:
            groups.append((c[1].replace("--", "- -"), []))   # HTML 주석 안에 -- 를 두지 않는다
        groups[-1][1].append(l)
    out = {}
    for name, body in groups:
        key, n = name, 2
        while key in out:
            key, n = f"{name}({n})", n + 1
        out[key] = hashlib.sha256("\n".join(norm(body)).encode("utf-8")).hexdigest()[:8]
    return out


def read_stamp(text: str, where: str):
    """(지문 줄 번호, {칸: 지문}). 없으면 (None, None)."""
    lines = to_lines(text)
    flags, _ = fenced(lines)
    at = [i for i, l in enumerate(lines) if not flags[i] and _STAMP_LIKE.match(l)]
    if not at:
        return None, None
    m = _STAMP.match(lines[at[0]])
    if len(at) > 1 or not m:
        raise Refused(f"{where}의 지문 줄이 둘 이상이거나 읽을 수 없다. 그 줄을 지우고 --stamp를 다시 부른다")
    return at[0], dict(_STAMP_ITEM.findall(m.group(1)))


def stamped(text: str, prints: dict, where: str) -> str:
    raw = text.split("\n")
    line = "<!-- 설계서 지문: " + " · ".join(f"{k}={v}" for k, v in prints.items()) + " -->"
    eol = "\r" if "\r\n" in text else ""
    at, _ = read_stamp(text, where)
    if at is not None:
        raw[at] = line + ("\r" if raw[at].endswith("\r") else "")
        return "\n".join(raw)
    lines = to_lines(text)
    flags, _ = fenced(lines)
    head = next((i for i, l in enumerate(lines) if not flags[i] and _ANY_HEADING.match(l)), None)
    if head is None:
        raise Refused(f"{where}에 제목이 없어 지문을 둘 자리가 없다")
    if head == len(raw) - 1:   # 제목이 줄 바꿈 없이 끝나는 글
        raw[head] += eol
        return "\n".join(raw + [line])
    raw.insert(head + 1, line + eol)
    return "\n".join(raw)


def changed(old: dict, new: dict) -> list:
    return [k for k in new if old.get(k) != new[k]] + [f"{k}(없어짐)" for k in old if k not in new]


# ── 관문이 쓰는 견주기 ────────────────────────────────────

def has_marks(text: str) -> bool:
    lines = to_lines(text)
    flags, unclosed = fenced(lines)
    return any(_MARK_LIKE.match(l) and (unclosed or not f) for l, f in zip(lines, flags))


def _first_diff(want: list, got: list) -> str:
    for n in range(max(len(want), len(got))):
        w = want[n] if n < len(want) else "(없음)"
        g = got[n] if n < len(got) else "(없음)"
        if w != g:
            return f"설계서 「{w[:100]}」 / PRD 「{g[:100]}」"
    return ""


def compare(d: Path):
    """(상태, 다른 곳 목록). 상태: 설계서 없음 · 옛 꼴 · 견줌. 읽지 못하면 예외를 그대로 올린다."""
    if not (d / DESIGN).is_file():
        return "설계서 없음", []
    texts = {n: read(d / n) for n in DOCS if (d / n).is_file()}
    prd = texts.get("PRD.md")
    marked = prd is not None and has_marks(prd)
    if not marked and not any(_STAMP_LIKE.match(l) for t in texts.values() for l, f in
                              zip(to_lines(t), fenced(to_lines(t))[0]) if not f):
        return "옛 꼴", []
    design, out = read(d / DESIGN), []
    again = "다시 복사한다(docs_copy.py)"
    try:
        parts, _ = extract(design)
        lines = to_lines(prd or "")
        flags, unclosed = fenced(lines)
        if unclosed:
            raise Refused("PRD에 닫지 않은 코드 울타리가 있다")
        have = slots(lines, flags)
        for name, body in parts.items():
            if name not in have:
                out.append(f"복사한 칸 「{name}」: PRD에 복사 자리가 없다 → {again}")
                continue
            a, b = have[name]
            want, got = norm(body), norm(lines[a + 1:b])
            if want != got:
                out.append(f"복사한 칸 「{name}」: {_first_diff(want, got)} → {again}")
        for name in have:
            if name not in parts:
                out.append(f"복사한 칸 「{name}」: 설계서의 칸이 이제 표가 아니다 → 설계서를 표로 고치고 {again}")
    except Refused as e:
        out.append(f"복사한 칸을 견줄 수 없는 꼴: {e} → 그 자리를 고치고 {again}")
    prints = fingerprints(design)
    for n, t in texts.items():
        try:
            _, old = read_stamp(t, n)
        except Refused as e:
            out.append(str(e))
            continue
        if old is None:
            out.append(f"{n}: 설계서 지문이 없다 → 글을 설계서와 견준 뒤 docs_copy.py --stamp")
        elif changed(old, prints):
            out.append(f"{n}: 지문을 적은 뒤 설계서가 바뀌었다({' · '.join(changed(old, prints))}) "
                       "→ 바뀐 칸을 보고 세 장을 고친 뒤 docs_copy.py --stamp")
    return "견줌", out


# ── 실행 ─────────────────────────────────────────────────

def write_all(files: dict) -> None:
    """옆에 다 써 둔 다음 바꿔 끼운다. 쓰다 실패하면 원래 파일은 그대로다."""
    ready = []
    try:
        for path, text in files.items():
            tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
            ready.append((tmp, path))
            tmp.write_bytes(text.encode("utf-8"))
            if path.exists():
                shutil.copymode(path, tmp)
        for tmp, path in ready:
            os.replace(tmp, path)
    finally:
        for tmp, _ in ready:
            if tmp.exists():
                tmp.unlink()


def run(d: Path, stamp: bool) -> list:
    """할 일을 하고 낼 줄을 돌려준다. 하지 않으면 Refused."""
    if not (d / DESIGN).is_file():
        raise Refused(f"설계서가 없다: {d / DESIGN}")
    for n in DOCS:
        if (d / n).is_symlink():
            raise Refused(f"{n}이 다른 파일을 가리키는 링크라 쓰지 않는다")
    design = read(d / DESIGN)
    old = {d / n: read(d / n) for n in DOCS if (d / n).is_file()}
    prd = d / "PRD.md"
    new, say = {}, []
    if stamp:
        if prd not in old or not has_marks(old[prd]):
            raise Refused("PRD에 복사 자리가 없다. 먼저 복사한다(옛 꼴의 세 장에는 지문을 적지 않는다)")
        prints = fingerprints(design)
        for path, text in old.items():
            _, before = read_stamp(text, path.name)
            new[path] = stamped(text, prints, path.name)
            diff = [] if before is None else changed(before, prints)
            say.append(f"{path.name}: " + ("지문을 처음 적었다" if before is None else
                                           "바뀐 칸 " + " · ".join(diff) if diff else "바뀐 칸 없음"))
    else:
        parts, notices = extract(design)
        new[prd] = filled_prd(old[prd], parts) if prd in old else new_prd(design, parts)
        state = "새로 만들었다" if prd not in old else "그대로다" if new[prd] == old[prd] else "복사 자리를 바꿨다"
        say = [f"PRD.md: {state}({len(parts)}칸)"] + [f"알림: {n}" for n in notices]
    write_all({p: t for p, t in new.items() if old.get(p) != t})
    return say


def main(argv) -> int:
    args = [a for a in argv if a != "--stamp"]
    if len(args) != 1 or args[0].startswith("-") or len(argv) - len(args) > 1:
        print("사용: docs_copy.py DOCS_DIR [--stamp]", file=sys.stderr)
        return 2
    try:
        print("\n".join(run(docs_dir(args[0]), "--stamp" in argv)))
        return 0
    except Refused as e:
        print(f"하지 않았다: {e}", file=sys.stderr)
    except (OSError, UnicodeError) as e:
        print(f"하지 않았다: 파일을 읽거나 쓰지 못했다 — {type(e).__name__}: {e}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
