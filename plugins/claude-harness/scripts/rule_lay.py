#!/usr/bin/env python3
"""규칙 깔기 — 깔 규칙의 초안을 만들고, 켜진 장치의 글을 옮기고, 꺼진 장치를 표시하고, 판을 견주고, 빠진 규칙을 찾는다 (하네스 레포 ADR-078).

손으로 하면 조용히 빠지는 일만 맡는다. 무엇을 고를지 묻고 레포로 복사하는 일은 harness-init 이 한다.
규칙을 읽고 장치를 판정하는 법은 rule_index.py 의 것을 그대로 쓴다.

Usage:
    rule_lay.py [선택] draft --out <폴더> [--templates <폴더>] [--with <파일>]... [--without <파일>]... [--llm <glob>]...
                                       # 깔 파일을 <폴더>/rules 와 <폴더>/references 에 만든다. 레포에는 안 쓴다
    rule_lay.py [선택] lift <규칙 폴더>  # 켜진 장치가 막는 규칙의 글을 본문에서 enforced: 로 옮긴다.
                                       # 글이 남는 규칙은 장치가 꺼졌으면 (안 켜진 장치: …), 켜졌으면 (장치: …) 로 맞춘다
    rule_lay.py [선택] diff --new <초안> [--base <초안>]   # 레포의 규칙을 새 판 · 옛 판 초안과 id 로 견준다
    rule_lay.py [선택] missing          # 걸리는 코드가 있는데 레포에 없는 표준 규칙

선택:
    --root <레포>      기본은 지금 폴더의 git 최상위
    --harness <파일>   기본은 <root>/.claude/harness.json. 앱 폴더 · 팩 · verify · 거절을 여기서 읽는다
    --timeout <초>     린트 설정을 묻는 시간 제한(기본 60)

레포에 쓰는 것은 lift 를 레포의 폴더에 돌린 때뿐이다.

한계:
    - 모노레포에서 공통 규칙(templates/.claude/rules)의 @ 에는 앱 폴더를 안 붙인다. 장치가 켜져 있어도 글이 남는다
    - 규칙 바로 아래에 딸린 코드 블록은 규칙의 글로 안 본다. lift 가 규칙을 옮겨도 그 블록은 본문에 남는다
    - 옛 팩 이름(stacks/README.md 「옮김표」의 「옛」)은 못 읽는다. harness.json 을 먼저 새 이름으로 바꾼다

Exit: 0 정상 · 1 일부를 못 함(이유를 냄) · 2 쓰는 법이 틀렸거나 못 읽음
"""
import argparse
import collections
import datetime
import json
import posixpath
import re
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rule_index as ri  # noqa: E402

ALWAYS = ("code-smells.md", "every-change.md", "non-obvious-patterns.md", "promotion.md", "rule-writing.md",
          "secrets.md", "system-docs.md", "testing.md")
LLM = "llm-pipeline.md"
NO_BASE = "다름(기준 없음)"
CHOOSE = ("템플릿만 바뀜", "둘 다 바뀜", NO_BASE, "새 규칙", "레포에 없음(기준 없음)", "템플릿에서 지움")


def warn(msg):
    print(f"rule_lay: {msg}", file=sys.stderr)


def row(*cells):
    print(" | ".join(cells))


# ── 설정과 깔 파일 ───────────────────────────────────────

class Setup:
    """harness.json 에서 읽는 것: 팩과 앱 폴더, 거절."""

    def __init__(self, root, given):
        self.path = Path(given).resolve() if given else root / ".claude" / "harness.json"
        self.packs, self.declined = [], {}
        if not given and not self.path.exists():
            warn(".claude/harness.json 이 없음. 팩이 없는 것으로 본다")
            return
        try:
            cfg = json.loads(self.path.read_text(encoding="utf-8"))
            packs = (cfg.get("stacks") or {}).get("packs") or []
            for p in packs:
                pack, app = p["pack"], posixpath.normpath(p.get("root") or ".")
                if not re.fullmatch(r"[\w-]+(?:/[\w-]+)?", pack) or app.startswith(("/", "..")):
                    raise ValueError(f"못 읽는 팩: {pack} · {app}")
                ri.glob_re(app)
                self.packs.append((pack, app))
            declined = (cfg.get("rules") or {}).get("declined") or {}
            self.declined = dict(declined)
        except (OSError, ValueError, TypeError, AttributeError, KeyError, ri.Bad) as e:
            raise ri.Usage(f"{self.path} 을 못 읽음: {e}") from None

    def apps(self, test):
        return list(dict.fromkeys(app for pack, app in self.packs if test(pack)))


def has_playwright(folder):
    if any(folder.glob("playwright.config.*")) or any(folder.glob("playwright.*.config.*")):
        return True
    try:
        pkg = json.loads((folder / "package.json").read_text(encoding="utf-8"))
        return any("@playwright/test" in (pkg.get(k) or {})
                   for k in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"))
    except (OSError, ValueError, AttributeError, TypeError):
        return False


def has_fsd(folder):
    src = folder / "src"
    return (src / "shared").is_dir() and any((src / x).is_dir() for x in ("widgets", "features", "entities"))


CONDITIONS = {"e2e.md": (has_playwright, "Playwright"), "fsd.md": (has_fsd, "FSD 폴더")}


def candidates(root, setup, templates):
    """깔 수 있는 규칙 파일. (목록, 못 찾은 팩의 까닭)

    칸: name · src · apps(공통 규칙이면 None) · ok(까는 조건에 맞나) · why."""
    got, problems = {}, []
    front = setup.apps(lambda p: p.startswith("fe/"))
    script = bool(front or setup.apps(lambda p: p == "be/nestjs") or (root / "tsconfig.json").is_file())
    for src in sorted((templates / ".claude" / "rules").glob("*.md")):
        if src.name in ALWAYS:
            ok, why = True, "늘 깖"
        elif src.name == "typescript.md":
            ok, why = script, "TypeScript 를 쓴다" if script else "TypeScript 를 안 쓴다"
        elif src.name == LLM:
            ok, why = False, "--llm 을 안 줌"
        else:
            ok, why = False, "까는 때가 정해지지 않은 파일"
        got[src.name] = {"name": src.name, "src": src, "apps": None, "ok": ok, "why": why}

    folders = {}
    for pack, app in setup.packs:
        layer = pack.split("/")[0]
        for part in dict.fromkeys((layer, pack)):
            folders.setdefault(part, [])
            if app not in folders[part]:
                folders[part].append(app)
    for part, apps in folders.items():
        folder = templates / "stacks" / part
        if not folder.is_dir():
            problems.append(f"팩 폴더가 없음: stacks/{part}")
            continue
        for src in sorted((folder / "rules").glob("*.md")):
            mine, ok, why = apps, True, f"{part} 팩"
            if src.name in CONDITIONS and part == "fe":
                test, label = CONDITIONS[src.name]
                fit = [a for a in apps if test(root / a)]
                ok, mine = bool(fit), fit or apps
                why = f"{label} 있음" if ok else f"{label} 없음"
                if ok and len(fit) < len(apps):
                    why += f". {', '.join(fit)} 에만 붙임"
            got[src.name] = {"name": src.name, "src": src, "apps": mine, "ok": ok, "why": why}
    return list(got.values()), problems


# ── 초안 만들기 ──────────────────────────────────────────

def prefixed(pat, app):
    return pat if app == "." else f"{app}/{pat.lstrip('/')}"


def spread(pats, apps):
    """paths: 의 glob 마다 앱 폴더를 붙인다."""
    if apps is None:
        return pats
    return list(dict.fromkeys(prefixed(p, a) for a in apps for p in pats))


def spread_at(pat, apps):
    """장치의 @ 는 하나만 쓸 수 있어 중괄호로 묶는다."""
    if len(apps) == 1:
        return prefixed(pat, apps[0])
    if "." in apps:
        return "{" + ",".join(prefixed(pat, a) for a in apps) + "}"
    return "{" + ",".join(apps) + "}/" + pat.lstrip("/")


def read_text(path):
    """(BOM, 줄바꿈까지 든 줄들)."""
    text = path.read_bytes().decode("utf-8")
    bom = "\ufeff" if text.startswith("\ufeff") else ""
    return bom, text[len(bom):].splitlines(keepends=True)


def ending(line):
    return line[len(line.rstrip("\r\n")):] or "\n"


def key_rows(lines, start, key):
    """머리에서 그 칸의 (첫 줄, 끝 다음 줄) 차례. 없으면 None."""
    for i in range(1, start - 1):
        if re.match(rf"{key}\s*:", lines[i]):
            end = i + 1
            while end < start - 1 and re.match(r"\s*\Z|[ \t-]", lines[end]):
                end += 1
            while end > i + 1 and not lines[end - 1].strip():
                end -= 1
            return i, end
    return None


def rewrite_devices(text, change):
    """규칙 글의 장치에서 @ glob 만 바꾼다."""
    mark = ri.last_mark(text)
    if not mark:
        return text
    pos, stop = mark.end(), len(re.sub(r"\.?\s*\Z", "", text)) - 1
    out, last = "", 0
    while pos < stop:
        m = ri.DEVICE.match(text, pos, stop)
        if not m:
            raise ri.Bad("장치 꼴을 못 읽음")
        group = 5 if m.group(5) else 6
        if m.group(group):
            out += text[last:m.start(group)] + change(m.group(group))
            last = m.end(group)
        pos = m.end()
    return out + text[last:]


def make_rule(item, llm, today):
    """템플릿 규칙 하나를 깔 글로 바꾼다."""
    bom, lines = read_text(item["src"])
    f = ri.load_rule_file(item["src"], item["name"])
    if f["errors"]:
        raise ri.Bad("; ".join(msg for _, msg in f["errors"]))
    apps = item["apps"]
    move = apps is not None and apps != ["."]
    if move:
        for r in reversed(f["rules"]):
            if r["source"] == "body" and r["devices"]:
                span = slice(r["line"] - 1, r["end"])
                text = rewrite_devices("".join(lines[span]), lambda p: spread_at(p, apps))
                lines[span] = text.splitlines(keepends=True)
    at = key_rows(lines, f["start"], "checked")
    if at:
        lines[at[0]] = f"checked: {today}" + ending(lines[at[0]])
    at = key_rows(lines, f["start"], "paths")
    pats = llm if item["name"] == LLM else spread(f["head"].get("paths", []), apps) if move else None
    if at and pats is not None:
        start, end = at
        while item["name"] == LLM and lines[end].startswith("#"):
            end += 1
        lines[start:end] = [f"paths: {json.dumps(pats, ensure_ascii=False)}" + ending(lines[start])]
    return bom + "".join(lines)


def cmd_draft(args, root):
    setup = Setup(root, args.harness)
    templates = Path(args.templates).resolve() if args.templates else ri.TEMPLATES
    if not (templates / ".claude" / "rules").is_dir():
        raise ri.Usage(f"템플릿 폴더를 못 읽음: {templates}")
    out = Path(args.out).resolve()
    if out.is_relative_to(root):
        raise ri.Usage(f"초안은 레포 밖에 만든다: {out}")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ri.Usage(f"비어 있지 않은 폴더: {out}")
    llm = args.llm or []
    for p in llm:
        ri.glob_re(p)

    items, problems = candidates(root, setup, templates)
    names = {i["name"] for i in items}
    here = {p.name for folder in (templates, ri.TEMPLATES)
            for p in [*(folder / ".claude" / "rules").glob("*.md"), *(folder / "stacks").glob("**/rules/*.md")]}
    plus, minus = set(args.with_ or []), set(args.without or [])
    if LLM in plus:
        raise ri.Usage(f"{LLM} 은 --llm <glob> 으로 넣는다")
    if plus & minus:
        raise ri.Usage(f"--with 와 --without 에 같이 있음: {', '.join(sorted(plus & minus))}")
    for name in sorted(plus | minus):
        if name not in here:
            raise ri.Usage(f"그런 규칙 파일이 없음: {name}")
    now = names if templates == ri.TEMPLATES else {i["name"] for i in candidates(root, setup, ri.TEMPLATES)[0]}
    for name in sorted(plus - names - now):
        raise ri.Usage(f"붙일 앱이 없음: {name} 의 팩이 harness.json 의 stacks.packs 에 없음")

    laid, refs = [], collections.deque()
    today = datetime.date.today().isoformat()
    (out / "rules").mkdir(parents=True, exist_ok=True)

    def shown(cells, path):
        row(*cells, *(["레포에 이미 있음"] if (root / ".claude" / path).exists() else []))

    for item in items:
        name, ok, why = item["name"], item["ok"], item["why"]
        if name == LLM and llm:
            ok, why = True, "--llm " + ", ".join(llm)
        if name in plus and not ok:
            ok, why = True, "--with"
        if name in minus:
            ok, why = False, "--without"
        if not ok:
            shown(("뺌", name, why), f"rules/{name}")
            continue
        try:
            text = make_rule(item, llm, today)
        except (ri.Bad, UnicodeDecodeError) as e:
            problems.append(f"{name} 을 못 만듦: {e}")
            continue
        target = out / "rules" / name
        target.write_bytes(text.encode("utf-8"))
        problems += [f"{name} 초안을 다시 못 읽음: {msg}" for _, msg in ri.load_rule_file(target, name)["errors"]]
        laid.append(name)
        refs.append((name, text))
        shown(("깖", name, why), f"rules/{name}")

    sources = [templates / ".claude" / "references"]
    for pack, _ in setup.packs:
        sources += [templates / "stacks" / part / "references" for part in (pack, pack.split("/")[0])]
    done = set()
    while refs:
        owner, text = refs.popleft()
        for ref in re.findall(r"`\.claude/references/([\w.-]+)`", text):
            if ref in done:
                continue
            done.add(ref)
            src = next((s / ref for s in sources if (s / ref).is_file()), None)
            if src is None:
                problems.append(f"{owner} 가 가리킨 설명 파일이 없음: {ref}")
                continue
            (out / "references").mkdir(exist_ok=True)
            data = src.read_bytes()
            (out / "references" / ref).write_bytes(data)
            refs.append((ref, data.decode("utf-8", errors="replace")))
            shown(("깖", f"references/{ref}", f"{owner} 가 가리킴"), f"references/{ref}")
    for p in problems:
        warn(p)
    return 1 if problems else 0


# ── 켜진 장치의 글 옮기기 ────────────────────────────────

def rule_files(folder):
    """폴더 안 규칙 파일. 장부는 뺀다."""
    if not folder.is_dir():
        raise ri.Usage(f"규칙 폴더를 못 읽음: {folder}")
    return [(p, p.relative_to(folder).as_posix()) for p in sorted(folder.rglob("*.md")) if not ri.LEDGER.match(p.name)]


def devices_of(r):
    return tuple((d["kind"], d["name"], d["find"], d["at"]) for d in r["devices"])


def same_rule(r):
    return " ".join(r["text"].split()), devices_of(r), r["should"], r["human"]


def meaning(f):
    """옮기기 앞뒤가 같아야 하는 것."""
    head = {k: f["head"].get(k) for k in ("paths", "code", "checked", "retired")}
    return head, collections.Counter((r["id"], same_rule(r)) for r in f["rules"]), f["errors"]


def quote(s):
    return "'" + s.replace("'", "''") + "'"


def with_mark(text, off):
    """장치 칸을 여는 글자만 바꾼 규칙 글."""
    m = ri.last_mark(text)
    return text[:m.start()] + ("(안 켜진 장치:" if off else "(장치:") + text[m.end():]


def device_marks(f):
    return [(r["id"], r["off_mark"]) for r in f["rules"] if r["source"] == "body" and r["devices"]]


def lifted(path, f, rules, flips):
    """규칙들(rules)을 머리로 옮기고, 남는 규칙(flips)의 표시를 뒤집은 글."""
    bom, lines = read_text(path)
    eol = ending(lines[0])
    entries = []
    for r in rules:
        by = " · ".join(d["by"] for d in r["devices"])
        entries.append((r["id"], quote(by), quote(("(권함) " if r["should"] else "") + r["text"])))
    body = list(lines[f["start"]:])
    edits = [(r, True) for r in rules] + [(r, False) for r in flips]
    for r, gone in sorted(edits, key=lambda e: -e[0]["line"]):   # 뒤에서부터 고쳐야 앞 규칙의 줄 번호가 그대로다
        span = slice(r["line"] - 1 - f["start"], r["end"] - f["start"])
        body[span] = [] if gone else with_mark("".join(body[span]), not r["off_mark"]).splitlines(keepends=True)
    if not rules:
        return bom + "".join(lines[:f["start"]] + body)
    head = list(lines[:f["start"]]) or ["---" + eol, "---" + eol]

    at = key_rows(head, len(head), "enforced")
    dash, inner = "  ", "    "
    insert = len(head) - 1
    new = []
    if at and f["head"].get("enforced"):
        first = next(re.match(r"( *)-( +)", ln) for ln in head[at[0] + 1:at[1]] if re.match(r" *- ", ln))
        dash, inner = first.group(1), " " * len(first.group(0))
        insert = at[1]
    else:
        if at:
            del head[at[0]:at[1]]
            insert = at[0]
        new.append("enforced:" + eol)
    gap = inner[len(dash) + 1:]
    for rid, by, text in entries:
        new += [f"{dash}-{gap}id: {rid}{eol}", f"{inner}by: {by}{eol}", f"{inner}text: {text}{eol}"]
    head[insert:insert] = new
    return bom + "".join(head + body)


def broken_up(f, r):
    """규칙의 줄 사이에 코드 블록이나 주석이 끼었나. 지우면 그 글이 조용히 사라진다."""
    seen = dict(ri.visible(f["lines"], f["start"]))
    return any(seen.get(no) != f["lines"][no - 1].rstrip() for no in range(r["line"], r["end"] + 1))


def cmd_lift(args, root):
    Setup(root, args.harness)
    folder = Path(args.folder).resolve()
    paths = rule_files(folder)
    files = [(p, ri.load_rule_file(p, name)) for p, name in paths]
    project = ri.Project(root, args.timeout, Path(args.harness).resolve() if args.harness else None)
    project.judge([r for _, f in files for r in f["rules"] if r["source"] == "body"])
    moved = marked = kept = failed = 0
    for path, f in files:
        go, flips, marks = [], [], []   # marks 는 고친 뒤 남아야 할 (id, 꺼짐 표시)
        for r in f["rules"]:
            if r["source"] != "body" or not r["devices"]:
                continue
            broken = broken_up(f, r)
            if r["status"] == "on" and not r["human"] and not broken:
                go.append(r)
                continue
            kept += 1
            off = r["off_mark"] if r["status"] == "unknown" else r["status"] == "off"   # 모르면 그대로 둔다
            stuck = []
            if off != r["off_mark"]:
                if broken:
                    off, stuck = r["off_mark"], ["표시를 안 바꿈: 규칙 글 사이에 코드 블록이나 주석이 있음"]
                else:
                    flips.append(r)
            marks.append((r["id"], off))
            if r["status"] == "on":
                why = "사람이 보는 규칙" if r["human"] else "규칙 글 사이에 코드 블록이나 주석이 있음"
                row("글로 둠", r["id"], f["shown"], "켜짐", why, *stuck)
            else:
                row("글로 둠", r["id"], f["shown"], ri.LABEL[r["status"]], r["reason"], *stuck)
        reason = None
        if f["errors"]:
            reason = "; ".join(f"{no}줄 {msg}" for no, msg in f["errors"])
        elif (go or flips) and path.is_symlink():
            reason = "링크라서 고치지 않음"
        elif go or flips:
            try:
                data = lifted(path, f, go, flips).encode("utf-8")
                with tempfile.TemporaryDirectory() as tmp:
                    trial = Path(tmp) / "rule.md"
                    trial.write_bytes(data)
                    again = ri.load_rule_file(trial, f["shown"])
                    if meaning(again) != meaning(f) or device_marks(again) != marks:
                        reason = "고친 글을 다시 읽으니 규칙이 달라짐"
                if reason is None:
                    path.write_bytes(data)
            except (OSError, UnicodeDecodeError, StopIteration) as e:
                reason = f"못 고침: {e}"
        if reason:
            failed += 1
            row("안 고친 파일", f["shown"], reason)
            continue
        for r in go:
            row("옮김", r["id"], f["shown"])
        for r in flips:
            row("표시", r["id"], f["shown"], "(장치: …)" if r["off_mark"] else "(안 켜진 장치: …)")
        moved += len(go)
        marked += len(flips)
    print(f"옮김 {moved} · 표시 {marked} · 글로 둠 {kept} · 안 고친 파일 {failed}")
    return 1 if failed else 0


# ── 판 견주기 ────────────────────────────────────────────

class Copy:
    """한 판의 규칙 폴더."""

    def __init__(self, folder, label):
        self.files, self.rules, self.problems = {}, {}, []
        for path, name in rule_files(folder):
            f = ri.load_rule_file(path, name)
            self.files[name] = f
            self.problems += [f"{label} {name}:{no} {msg}" for no, msg in f["errors"]]
            for r in f["rules"]:
                if r["id"] in self.rules:
                    self.problems.append(f"{label} {name} 의 [{r['id']}] 가 겹침. 처음 것만 견줌")
                self.rules.setdefault(r["id"], r)


def verdict(base, new, repo):
    """옛 판이 없으면 base 는 None."""
    if repo == new:
        return "같음"
    if base is None:
        return NO_BASE
    if repo == base:
        return "템플릿만 바뀜"
    return "레포만 바뀜" if base == new else "둘 다 바뀜"


def as_text(r):
    marks = ("(권함) " if r["should"] else "") + ("(사람) " if r["human"] else "")
    devices = " · ".join(d["by"] for d in r["devices"])
    return marks + r["text"] + (f" (장치: {devices})" if devices else "")


def sides(word, base, new, repo):
    if word == "템플릿만 바뀜":   # 레포 글은 옛 판과 같다
        repo = None
    for label, text in (("옛", base), ("새", new), ("레포", repo)):
        if text is not None:
            print(f"  {label}: " + text.replace("\n", "\n    "))


def rest_of(f):
    """규칙 줄을 뺀 나머지 글. 빈 줄은 견주지 않는다."""
    skip = {no for r in f["rules"] if r["source"] == "body" for no in range(r["line"], r["end"] + 1)}
    return [ln.rstrip() for no, ln in enumerate(f["lines"][f["start"]:], f["start"] + 1)
            if no not in skip and ln.strip()]


def only_changed(texts):
    """판마다, 모든 판에 다 있지는 않은 줄만."""
    given = [t for t in texts if t is not None]
    return [None if t is None else "\n".join(x for x in t if not all(x in g for g in given)) or "(줄 순서나 수만 다름)"
            for t in texts]


def diff_files(old, new, repo, skip, count):
    """머리와 나머지 글."""
    for name, f in new.files.items():
        mine = repo.files.get(name)
        if mine is None or name in skip:
            continue
        was = old.files.get(name) if old else None
        for key in ("paths", "code"):
            trio = [None if x is None else x["head"].get(key, []) for x in (was, f, mine)]
            if key == "paths":   # paths: 가 없으면 늘 실리고, 비어 있으면 안 실린다
                trio = [None if x is None else x["head"].get(key, "없음") for x in (was, f, mine)]
            word = verdict(*trio)
            if word != "같음":
                count[word] += 1
                row(f"머리 {key}", name, word)
                sides(word, *(None if t is None else json.dumps(t, ensure_ascii=False) for t in trio))
        if was and f["rules"] and not was["rules"]:
            was = None   # id 가 없던 판은 규칙과 설명을 가를 수 없다
        trio = [None if x is None else rest_of(x) for x in (was, f, mine)]
        word = verdict(*trio)
        if word != "같음":
            count[word] += 1
            row("나머지 글", name, word)
            sides(word, *only_changed(trio))


def cmd_diff(args, root):
    def draft(path, label):
        return Copy(Path(path).resolve() / "rules", label)

    new, old = draft(args.new, "새 판"), draft(args.base, "옛 판") if args.base else None
    repo = Copy(root / ".claude" / "rules", "레포")
    count = collections.Counter()
    whole = {n for n, f in repo.files.items() if not f["rules"] and n in new.files and new.files[n]["rules"]}
    absent = [n for n in new.files if n not in repo.files]
    for name in sorted(whole):
        row("파일마다", name, "id가 없는 옛 사본")
    for name in absent:
        row("레포에 없는 파일", name)

    was = old.rules if old else {}
    for rid in dict.fromkeys([*new.rules, *was, *repo.rules]):
        b, n, r = was.get(rid), new.rules.get(rid), repo.rules.get(rid)
        if r is None:
            if n is None or n["file"]["shown"] in whole or n["file"]["shown"] in absent:
                continue
            word = "레포에서 뺌" if b else "새 규칙" if old else "레포에 없음(기준 없음)"
        elif n is None:
            word = "템플릿에서 지움" if b else "레포가 더함"
        else:
            word = verdict(b and same_rule(b), same_rule(n), same_rule(r))
        count[word] += 1
        moved = []
        if n and r and n["file"]["shown"] != r["file"]["shown"]:
            moved = [f"파일이 다름: 레포는 {r['file']['shown']}"]
        if word == "같음" and not moved:
            continue
        row(word, rid, (n or r)["file"]["shown"], *moved)
        if word in CHOOSE:
            sides(word, *(x and as_text(x) for x in (b, n, r)))
    diff_files(old, new, repo, whole, count)
    count["파일마다"], count["레포에 없는 파일"] = len(whole), len(absent)
    print(" · ".join(f"{k} {v}" for k, v in count.items() if v) or "견줄 것이 없음")
    problems = [*new.problems, *(old.problems if old else []), *repo.problems]
    for p in problems:
        warn(p)
    return 1 if problems else 0


# ── 빠진 규칙 ────────────────────────────────────────────

def code_hits(project, code):
    got = []
    for path in project.files:
        if path.endswith(".md") or path.startswith((".claude/", "docs/")):
            continue
        text = project.text(path)
        if "\0" not in text and any(re.search(c, text) for c in code):
            got.append(path)
    return got


def cmd_missing(args, root):
    setup = Setup(root, args.harness)
    version = json.loads((ri.PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    project = ri.Project(root, args.timeout)
    items, problems = candidates(root, setup, ri.TEMPLATES)
    folder = root / ".claude" / "rules"
    repo = Copy(folder, "레포") if folder.is_dir() else None
    names = {posixpath.basename(n): f for n, f in repo.files.items()} if repo else {}
    found = 0
    for item in items:
        name = item["name"]
        f = ri.load_rule_file(item["src"], name)
        if name in names:
            lost = [r["id"] for r in f["rules"] if r["id"] not in repo.rules]
            if names[name]["rules"] and lost:
                found += 1
                row("빠진 규칙", name, ", ".join(lost))
            continue
        if name in CONDITIONS:
            if not item["ok"]:
                continue
            why = item["why"]
        elif not item["ok"] and name != LLM:
            continue
        else:
            pats, code = f["head"].get("paths"), f["head"].get("code")
            if pats is None:
                why = "늘 실리는 규칙"
            else:
                pats = spread(pats, item["apps"])
                hits = [p for p in project.files if ri.hit(pats, p)]
                more = set(code_hits(project, code)) - set(hits) if code else set()
                hits += sorted(more)
                if not hits:
                    continue
                why = f"걸리는 파일 {len(hits)}개: {hits[0]}"
        found += 1
        said = setup.declined.get(name)
        if said == version:
            row("거절함", name, version)
        else:
            row("권함", name, why + (f" · {said}에서 거절함" if said else ""))
    if not found:
        print("빠진 것 없음")
    for p in [*problems, *(repo.problems if repo else [])]:
        warn(p)
    return 1 if problems else 0


# ── 들어오는 곳 ──────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(prog="rule_lay.py", usage=__doc__.split("Usage:\n")[1].split("\n\n레포에")[0])
    ap.add_argument("--root")
    ap.add_argument("--harness")
    ap.add_argument("--timeout", type=ri.positive, default=60)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("draft")
    p.add_argument("--out", required=True)
    p.add_argument("--templates")
    p.add_argument("--with", dest="with_", action="append")
    p.add_argument("--without", action="append")
    p.add_argument("--llm", action="append")
    sub.add_parser("lift").add_argument("folder")
    p = sub.add_parser("diff")
    p.add_argument("--new", required=True)
    p.add_argument("--base")
    sub.add_parser("missing")
    args = ap.parse_args()
    try:
        run = {"draft": cmd_draft, "lift": cmd_lift, "diff": cmd_diff, "missing": cmd_missing}[args.command]
        return run(args, ri.find_root(args.root))
    except (ri.Usage, ri.Bad, OSError) as e:
        warn(e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
