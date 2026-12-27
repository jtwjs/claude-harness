#!/usr/bin/env python3
"""카탈로그 카드 검사 · 저장소 세션 이름 읽기 · 이미 쓰인 개념 이름 읽기 (하네스 레포 ADR-066 · ADR-068).

카드 꼴 정본: docs/learning-level.md. 목록 정본: docs/learning-lists.md(이 스크립트 위치 기준).
카드: 글 안에서 첫째 줄이 「열쇠 」로 시작하는 첫 코드 블록(``` 로 열고 닫음).

Usage:
    catalog_card.py check <파일>   # 카드 검사. 「-」면 stdin
    catalog_card.py to <파일>      # 카드 repo 가 secondBrain.skipRepos 에 없으면 secondBrain.session 을 한 줄로 낸다. 「-」면 stdin
    catalog_card.py to --no-card   # 카드 없이 secondBrain.session 을 한 줄로 낸다. skipRepos 는 카드에만 걸려서 보지 않는다
    catalog_card.py names          # 저장소 카탈로그 카드의 머리말에서 개념마다 「slug<탭>name」 한 줄

설정: CLAUDE_CONDUCTOR_CONFIG(테스트용) 또는 ~/.claude/conductor.json
읽기만 한다. 파일을 쓰지 않고, 네트워크 · git 을 부르지 않는다.

Exit: 0 check: stdout JSON 하나 / to: stdout 세션 이름 한 줄 / names: 이름이 하나 이상
      1 check: 걸린 것마다 stdout 「card: <무엇>」 한 줄
        to: 카드에 repo 없음 · 설정 없음 · 깨짐 · 칸 없음 · 문자열 아님 · 빈 값 · skipRepos 꼴이 틀림 · 모으지 않는 레포. stderr 이유 한 줄
            --no-card 는 이 가운데 설정과 session 칸의 것만 본다
        names: 설정 · 저장소 · 맞는 폴더 · 이름이 없음. stderr 이유 한 줄(경로 · 파일 이름은 넣지 않는다)
      2 카드 없음 · 파일 못 읽음 · 목록 문서 못 읽음 · 사용법 틀림. stderr 한 줄
"""
import json
import os
import re
import sys
from pathlib import Path

USAGE = "사용법: catalog_card.py check <파일|-> | to <파일|-|--no-card> | names"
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
ENTRY_TAG = "kind/catalog-entry"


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


def _repo_ok(v: str) -> bool:
    """owner/name 꼴인가. .git 꼬리 · . · .. 조각은 꼴이 틀림이다(check 의 카드 repo · to 의 skipRepos 항목이 같이 쓴다)."""
    return bool(REQUIRED_KEYS["repo"].match(v)) and not v.endswith(".git") \
        and not any(p in (".", "..") for p in v.split("/"))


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
        elif not (_repo_ok(out[k]) if k == "repo" else rx.match(out[k])):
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
        if not 1 <= len(summary) <= 3:
            errs.append(f"작업 요약: 1 ~ 3줄이어야 함 ({len(summary)}줄)")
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


def _session() -> tuple:
    """지휘 설정의 (secondBrain, 저장소 세션 이름). 못 읽으면 이유를 내고 1 로 끝난다."""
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
    return sb, name.strip()


def to_session() -> int:
    print(_session()[1])
    return 0


def to(src: str) -> int:
    try:
        text = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        _die(2, f"파일을 못 읽음: {e}")
    card = _find_card(text)
    if card is None:
        _die(2, "카드 없음: 첫 줄이 「열쇠 」인 코드 블록이 없다")
    repos = []
    for pair in card[0][len("열쇠 "):].split():
        k, sep, v = pair.partition("=")
        if sep and k == "repo":
            repos.append(v)
    if len(repos) > 1:  # 어느 쪽을 읽어도 거르기를 비켜 갈 수 있다 — 보내지 않는다. 이유에 레포 이름을 넣지 않는다
        _die(1, "카드에 repo 열쇠가 둘 이상")
    repo = repos[0] if repos else None
    if not repo:
        _die(1, "카드에 repo 열쇠가 없음")
    sb, name = _session()
    # 모으지 않는 레포(하네스 레포 ADR-069 결정 5). 칸이 없으면 거르지 않는다. 이유에 레포 이름을 넣지 않는다
    skip = sb.get("skipRepos")
    if skip is not None:
        if not isinstance(skip, list) or not all(
                isinstance(r, str) and _repo_ok(r.strip()) for r in skip):
            _die(1, "secondBrain.skipRepos 꼴이 틀림")
        if repo.lower() in {r.strip().lower() for r in skip}:
            _die(1, "모으지 않는 레포")
    print(name)
    return 0


def _unquote(v: str) -> str:
    m = re.fullmatch(r"""(["'])(.*?)\1\s*(?:#.*)?""", v.strip())
    return m[2] if m else re.sub(r"(?:^|\s)#.*", "", v).strip()


def _front_matter(path: Path) -> list:
    """머리말 줄들. 닫는 --- 가 없으면 머리말이 없는 것이다. 본문은 풀어 읽지 않는다."""
    lines = []
    with open(path, "rb") as f:
        if f.readline().decode("utf-8-sig").rstrip() != "---":
            return []
        for raw in f:
            line = raw.decode("utf-8").rstrip()
            if line == "---":
                return lines
            lines.append(line)
    return []


def _section(lines: list, key: str) -> tuple:
    """맨 위 칸 하나의 (같은 줄 값, 아래 줄들). 들여쓰지 않은 「- 」 줄도 그 칸의 것이다."""
    value, below = "", None
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] not in " -":
            if below is not None:
                break
            head, sep, rest = line.partition(":")
            if sep and head.strip() == key:
                value, below = rest.strip(), []
        elif below is not None:
            below.append(line)
    return value, below or []


def _tags(lines: list) -> list:
    value, below = _section(lines, "tags")
    m = re.match(r"\[(.*?)\]", value)
    if m:
        return [_unquote(x) for x in m[1].split(",")]
    return [_unquote(ln.strip()[2:]) for ln in below if ln.strip().startswith("- ")]


def _concepts(lines: list) -> list:
    """concepts 항목마다 slug · name. 항목 안 하위 목록 · 하위 칸은 들여쓰기로 가려 읽지 않는다."""
    items = []
    item_col = key_col = None
    for line in _section(lines, "concepts")[1]:
        col = len(line) - len(line.lstrip(" "))
        text = line[col:]
        if item_col is None:
            item_col = col
        if col == item_col and re.match(r"-(\s|$)", text):
            items.append({})
            rest = text[1:].lstrip()
            key_col = len(line) - len(rest) if rest else None
            col, text = key_col, rest
        elif items and key_col is None:
            key_col = col
        m = re.match(r"(slug|name):(?:\s+(.*))?$", text)
        if m and items and col == key_col:
            items[-1][m[1]] = _unquote(m[2] or "")
    return items


def _catalog_dirs(store: Path, pattern: str) -> list:
    """저장소 안에서 패턴에 맞는 폴더. 링크를 풀었을 때 저장소 밖이면 뺀다."""
    root = store.resolve()
    dirs = []
    for d in sorted(store.glob(pattern)):
        try:
            real = d.resolve()
            if d.is_dir() and (real == root or root in real.parents):
                dirs.append(d)
        except (OSError, RuntimeError):
            continue
    return dirs


def names() -> int:
    path = Path(os.environ.get("CLAUDE_CONDUCTOR_CONFIG") or Path.home() / ".claude" / "conductor.json")
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        _die(1, "지휘 설정 없음")
    except ValueError:
        _die(1, "지휘 설정이 깨짐")
    sb = cfg.get("secondBrain") if isinstance(cfg, dict) else None
    vals = []
    for key in ("path", "catalog"):
        v = sb.get(key) if isinstance(sb, dict) else None
        if v is None:
            _die(1, f"지휘 설정에 secondBrain.{key} 칸이 없음")
        if not isinstance(v, str):
            _die(1, f"secondBrain.{key} 이 문자열이 아님")
        if not v.strip():
            _die(1, f"secondBrain.{key} 이 비었음")
        vals.append(v.strip())
    pattern = vals[1]
    if pattern.startswith(("/", "~")) or ".." in pattern.split("/"):
        _die(1, "secondBrain.catalog 는 저장소 기준 폴더 패턴이어야 함")
    try:
        store = Path(vals[0]).expanduser()
        found = store.is_dir()
    except (OSError, ValueError, RuntimeError):
        found = False
    if not found:
        _die(1, "저장소 폴더 없음")
    try:
        dirs = _catalog_dirs(store, pattern)
    except (OSError, ValueError, NotImplementedError, IndexError, RuntimeError):
        _die(1, "secondBrain.catalog 패턴이 틀림")
    if not dirs:
        _die(1, "secondBrain.catalog 에 맞는 폴더 없음")

    used = {}
    for d in dirs:
        try:
            files = sorted(d.glob("*.md"))
        except OSError:
            continue
        for f in files:
            try:
                if f.is_symlink() or not f.is_file():
                    continue
                front = _front_matter(f)
            except (OSError, UnicodeDecodeError):
                continue
            if ENTRY_TAG not in _tags(front):
                continue
            for c in _concepts(front):
                slug = c.get("slug", "")
                if SLUG_RE.match(slug) and not used.get(slug):
                    name = re.sub(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]", " ", c.get("name", ""))
                    used[slug] = name.strip()
    if not used:
        _die(1, "카탈로그에 이미 쓰인 개념 이름이 없음")
    for slug in sorted(used):
        print(f"{slug}\t{used[slug]}")
    return 0


def main(argv: list) -> int:
    if len(argv) == 2 and argv[0] == "check":
        return check(argv[1])
    if argv == ["to", "--no-card"]:
        return to_session()
    if len(argv) == 2 and argv[0] == "to":
        return to(argv[1])
    if argv == ["names"]:
        return names()
    _die(2, USAGE)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
