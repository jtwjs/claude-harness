#!/usr/bin/env python3
"""규칙 인덱스 — 규칙 파일을 읽어 어느 규칙이 어디에 걸리고 막는 장치가 켜졌는지 답한다 (하네스 레포 ADR-078).

규칙 파일이 정본이다. 인덱스를 파일로 두지 않고 그때그때 만든다. 어떤 파일도 쓰거나 고치지 않는다.

Usage:
    rule_index.py [선택] list           # 규칙마다 한 줄
    rule_index.py [선택] for <파일...>  # 그 파일들에 걸리는 규칙만. 경로는 --root 기준. 아직 없는 파일도 된다
    rule_index.py [선택] check          # 오류와 알림(걸리는 파일이 0개인 규칙 파일 포함)
    rule_index.py [선택] check --removed <옛 경로...>  # 지우거나 옮긴 파일의 옛 경로를 주면, 그 때문에 낡은 규칙의 알림만 고른다
    rule_index.py [선택] gaps           # 폴더에 맞춘 규칙이 안 닿는 곳. 확장자마다 한 줄, 폴더마다 한 줄

선택:
    --root <레포>     기본은 지금 폴더의 git 최상위. paths: 를 이 폴더 기준으로 맞춘다
    --rules <폴더>    기본은 <root>/.claude/rules. 여러 번 줄 수 있다
    --harness <파일>  기본은 <root>/.claude/harness.json. 장치를 돌리는 명령이 verify 에 있는지 이 파일로 본다
    --template        하네스 레포의 템플릿을 본다. 장치 · 낡음 · 깨짐은 보지 않는다. gaps · --removed 와 같이 쓰지 않는다
    --json            다른 도구가 읽는 꼴. 칸은 더할 수 있지만 빼거나 뜻을 바꾸지 않는다
    --timeout <초>    린트 설정을 묻는 시간 제한(기본 60). 넘기면 그 앱의 eslint 장치는 모두 「모름」이다

장치는 확인된 것만 「켜짐」이다. 꺼진 장치를 켜짐으로 내면 그 규칙은 아무도 안 본다. 애매하면 「모름」이다.

한계:
    - 다른 설정이 있어야 움직이는 린트는 import(-x)/no-cycle 과 boundaries/* 만 그 설정을 본다.
      위 둘 말고는 플러그인 설정이 모자란 것을 모른다
    - 파일 안의 eslint-disable 주석은 안 본다. 파일 전체를 끈 주석이 있어도 「켜짐」으로 나온다
    - 경로 맞추기는 Claude Code 를 따라 한 것이다(`.gitignore` 와 같은 법). 시험한 꼴 밖에서는 다를 수 있다
    - 린트 설정을 읽는 일은 그 프로젝트의 설정 코드를 돌린다
    - Gradle · Maven 설정 파일 안에서 뺀 테스트는 안 본다
    - archunit 은 검사의 이름과 꺼 둔 표시만 본다. 본체를 다른 검사로 바꿔도 「켜짐」으로 나온다

Exit: 0 정상 · 1 check 가 오류를 찾음 · 2 쓰는 법이 틀렸거나 폴더를 못 읽음
"""
import argparse
import datetime
import functools
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN / "templates"
HOOK_FILE = PLUGIN / "hooks" / "deny-patterns.yaml"
LEDGER = re.compile(r"(?:(?:frontend|backend)[\w-]*|operations|design)\.md\Z")
# 쓰면서 생기는 파일과, 레포에 따라 일부만 있거나 하나도 없는 테스트 별명 파일. 없어도 깨진 것이 아니다
MAY_BE_MISSING = (".claude/observations.md", "src/shared/test/bdd.ts", "src/test/bdd.ts", "fixtures/index.ts")
GAP_FOLDERS = 20   # gaps 가 내는 폴더 줄의 상한

ID = r"[a-z0-9]+(?:-[a-z0-9]+)+"
RULE = re.compile(rf"- \*\*\[({ID})\]\*\*((?:\s*\((?:권함|사람)\))*)\s*(.*)\Z")
RULE_LIKE = re.compile(r"\s*[-*+]\s+\*\*\[[A-Za-z0-9]+[-_][\w-]*\][^*]*\*\*")
MARK = re.compile(r"\((안\s+켜진\s+)?장치:")   # 앞말은 이 레포에서 꺼져 있다는 표시다. rule_lay.py lift 가 붙이고 뗀다
KINDS = ("eslint", "archunit", "test", "config", "compiler")
DEVICE = re.compile(
    r"\s*([a-z]+)\s+(?:`([^`]+)`|([^\s`\"·]+))(?:\s+\"([^\"]+)\")?(?:\s+@\s+(?:`([^`]+)`|([^\s`\"·]+)))?\s*(?:·|\Z)")
JS_EXT = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
COMPILER_EXT = {"kotlin": (".kt",)}
LABEL = {"on": "켜짐", "off": "꺼짐", "unknown": "모름"}
JUDGE = {"machine": "기계", "hook": "기계(훅)", "ai": "AI", "human": "사람"}
NARROW = " (@로 좁힐 수 있음)"


class Bad(Exception):
    """확실히 못 읽은 꼴."""


class Usage(Exception):
    """쓰는 법이 틀렸거나 폴더를 못 읽음."""


# ── 경로 맞추기 ──────────────────────────────────────────

def expand(pat):
    """중괄호를 펼친다. 겹친 것도 펼친다."""
    start = pat.find("{")
    if start < 0:
        if "}" in pat:
            raise Bad(f"중괄호 짝이 안 맞음: {pat}")
        return [pat]
    depth, cut, parts = 0, start + 1, []
    for i in range(start, len(pat)):
        if pat[i] == "{":
            depth += 1
        elif pat[i] == "}":
            depth -= 1
            if depth == 0:
                parts.append(pat[cut:i])
                return [x for p in parts for x in expand(pat[:start] + p + pat[i + 1:])]
        elif pat[i] == "," and depth == 1:
            parts.append(pat[cut:i])
            cut = i + 1
    raise Bad(f"중괄호 짝이 안 맞음: {pat}")


@functools.lru_cache(maxsize=None)
def glob_re(pat):
    """파일 이름 전체를 맞춘다. 폴더에 맞아도 그 아래는 안 본다. verify 의 eslint 대상과 config 의 파일 이름에 쓴다.

    `**/` 는 0개 이상 폴더, `*` · `?` 는 / 를 안 넘는다. / 가 없으면 어느 폴더에서나, 앞의 / 는 맨 위에서만."""
    if not pat or re.search(r"[\[\]!\\]", pat) or pat.startswith("./") or pat.endswith("/"):
        raise Bad(f"못 읽는 경로 꼴: {pat!r}")
    outs = []
    for one in expand(pat):
        out, i = "" if "/" in one else "(?:.*/)?", 0
        one = one[1:] if one.startswith("/") else one
        while i < len(one):
            if one.startswith("**/", i) and (i == 0 or one[i - 1] == "/"):
                out, i = out + "(?:.*/)?", i + 3
            elif one.startswith("**", i):
                out, i = out + ".*", i + 2
            elif one[i] == "*":
                out, i = out + "[^/]*", i + 1
            elif one[i] == "?":
                out, i = out + "[^/]", i + 1
            else:
                out, i = out + re.escape(one[i]), i + 1
        outs.append(out)
    return re.compile("(?:" + "|".join(outs) + r")\Z")


@functools.lru_cache(maxsize=None)
def scope_re(pat):
    """paths: 와 장치의 @ 를 맞추는 법. `.gitignore` 와 같다(Claude Code 가 실제로 실은 기록과 견줌).

    끝의 `/**` 를 떼고, 파일 자신이나 그 위 폴더 중 하나라도 맞으면 걸린다.
    그래서 `deep/**` 는 src/deep/z.tsx 에도, `src/*` 는 src/deep/z.tsx 에도 걸린다."""
    glob_re(pat)
    cores = [glob_re(re.sub(r"(?<=[^/])/\*\*\Z", "", p)).pattern.removesuffix(r"\Z") for p in expand(pat)]
    return re.compile("(?:" + "|".join(cores) + r")(?:/.*)?\Z", re.S)


def hit(pats, path):
    return any(scope_re(p).match(path) for p in pats)


# ── 머리 읽기 ────────────────────────────────────────────

def scalar(raw):
    """YAML 한 값. 확실히 못 읽으면 Bad."""
    s = raw.strip()
    if s[:1] in ("'", '"'):
        quote, out, i = s[0], "", 1
        while i < len(s):
            c = s[i]
            if c == quote:
                if quote == "'" and s[i + 1:i + 2] == "'":
                    out, i = out + "'", i + 2
                    continue
                rest = s[i + 1:]
                if rest.strip() and not re.match(r"\s+#", rest):
                    raise Bad(f"따옴표 뒤에 글자가 있음: {s}")
                return out
            if c == "\\" and quote == '"':
                esc = s[i + 1:i + 2]
                if esc not in ("\\", '"', "/", "n", "t"):
                    raise Bad(f"큰따옴표 안의 모르는 이스케이프 \\{esc}: {s}")
                out, i = out + {"n": "\n", "t": "\t"}.get(esc, esc), i + 2
                continue
            out, i = out + c, i + 1
        raise Bad(f"따옴표가 안 닫힘: {s}")
    s = re.sub(r"(?:^|\s+)#.*\Z", "", s)
    if s[:1] and (s[0] in "*&{}[]!|>%@`," or s.startswith(("- ", "? ", ": "))):
        raise Bad(f"따옴표로 감싸야 하는 값: {s}")
    if re.search(r":(?:\s|\Z)", s):
        raise Bad(f"따옴표 없는 값에 「: 」이 있음: {s}")
    return "" if s in ("~", "null") else s


def inline_list(raw):
    """한 줄 배열."""
    items, cur, quote, i = [], "", None, 1
    while i < len(raw):
        c = raw[i]
        if quote:
            if c == "\\" and quote == '"':
                cur, i = cur + raw[i:i + 2], i + 2
                continue
            quote = None if c == quote else quote
        elif c in "'\"" and not cur.strip():
            quote = c
        elif c == ",":
            items.append(cur)
            cur, i = "", i + 1
            continue
        elif c == "]":
            rest = raw[i + 1:]
            if rest.strip() and not re.match(r"\s+#", rest):
                raise Bad(f"배열 뒤에 글자가 있음: {raw}")
            if cur.strip():
                items.append(cur)
            got = [scalar(x) for x in items]
            if any(not x for x in got):
                raise Bad(f"빈 항목이 있음: {raw}")
            return got
        cur, i = cur + c, i + 1
    raise Bad(f"배열이 한 줄에서 안 닫힘: {raw}")


def split_commas(text):
    """중괄호 밖의 쉼표로 나눈 목록. 중괄호의 짝은 glob_re 가 본다."""
    items, cut, depth = [], 0, 0
    for i, c in enumerate(text):
        if c == "," and depth == 0:
            items.append(text[cut:i].strip())
            cut = i + 1
        depth += (c == "{") - (c == "}")
    items.append(text[cut:].strip())
    if not all(items):
        raise Bad(f"빈 항목이 있음: {text}")
    return items


def split_key(line):
    m = re.match(r"([A-Za-z_][\w-]*)\s*:(?:\s+(.*)|)\Z", line)
    if not m:
        raise Bad(f"못 읽는 줄: {line.strip()}")
    return m.group(1), (m.group(2) or "").strip()


def block_list(rows):
    """`- ` 목록. 줄마다 (줄 번호, 글)."""
    got = []
    indent = None
    for _, ln in rows:
        m = re.match(r"( *)-\s+(.*)\Z", ln)
        if not m or (indent is not None and len(m.group(1)) != indent):
            raise Bad(f"못 읽는 목록 줄: {ln.strip()}")
        indent = len(m.group(1))
        v = scalar(m.group(2))
        if not v:
            raise Bad("빈 항목이 있음")
        got.append(v)
    return got


def enforced_list(rows):
    """`- id:` · `by:` · `text:` 묶음 목록."""
    got, dash = [], None
    for no, ln in rows:
        m = re.match(r"( *)-( +)(.*)\Z", ln)
        if m and (dash is None or len(m.group(1)) == dash):
            dash = len(m.group(1))
            inner = dash + 1 + len(m.group(2))
            got.append({"line": no})
            body = m.group(3)
        else:
            lead = len(ln) - len(ln.lstrip(" "))
            if not got or lead != inner:
                raise Bad(f"enforced 의 들여쓰기를 못 읽음: {ln.strip()}")
            body = ln.strip()
        key, raw = split_key(body)
        if key in got[-1]:
            raise Bad(f"enforced 에 {key} 가 두 번 있음")
        got[-1][key] = scalar(raw)
    for e in got:
        for key in ("id", "by", "text"):
            if not e.get(key):
                raise Bad(f"enforced 항목에 {key} 가 없음")
        if not re.fullmatch(ID, e["id"]):
            raise Bad(f"enforced 의 id 꼴이 틀림: {e['id']}")
    return got


def read_head(lines):
    """(머리의 칸, 본문이 시작하는 줄 차례). 머리가 없으면 빈 칸."""
    if not lines or lines[0].rstrip() != "---":
        return {}, 0
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
    if end is None:
        raise Bad("머리가 안 닫힘")
    blocks = []
    for no in range(1, end):
        ln = lines[no].rstrip()
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        if "\t" in ln[:len(ln) - len(ln.lstrip())]:
            raise Bad("머리의 들여쓰기에 탭이 있음")
        if ln[0] not in " -":
            key, raw = split_key(ln)
            if any(b[0] == key for b in blocks):
                raise Bad(f"{key} 칸이 두 번 있음")
            blocks.append((key, raw, []))
        elif not blocks:
            raise Bad(f"못 읽는 줄: {ln.strip()}")
        else:
            blocks[-1][2].append((no + 1, ln))
    head = {}
    for key, raw, rows in blocks:
        if key not in ("paths", "code", "checked", "retired", "enforced"):
            continue
        raw = "" if raw.startswith("#") else raw
        if raw and rows:
            raise Bad(f"{key} 를 못 읽음: 값과 목록이 같이 있음")
        if key == "checked":
            head[key] = scalar(raw)
            try:
                datetime.datetime.strptime(head[key], "%Y-%m-%d")
            except ValueError:
                raise Bad("checked 는 YYYY-MM-DD 로 쓴다") from None
        elif raw.startswith("["):
            head[key] = inline_list(raw)
            if key == "enforced" and head[key]:
                raise Bad("enforced 는 id · by · text 묶음 목록으로 쓴다")
        elif key == "enforced":
            if raw:
                raise Bad("enforced 는 id · by · text 묶음 목록으로 쓴다")
            head[key] = enforced_list(rows)
        elif raw:
            one = scalar(raw)
            head[key] = (split_commas(one) if key == "paths" else [one]) if one else []
        else:
            head[key] = block_list(rows)
    for p in head.get("paths", []):
        glob_re(p)
    for c in head.get("code", []):
        try:
            re.compile(c)
        except re.error:
            raise Bad(f"code 의 정규식을 못 읽음: {c}") from None
    return head, end + 1


# ── 규칙 줄 ──────────────────────────────────────────────

def parse_devices(raw):
    """`<종류> `<이름>` "<찾을 글자>" @ `<볼 파일>`` 을 ` · ` 로 이은 것."""
    got, pos = [], 0
    while pos < len(raw):
        m = DEVICE.match(raw, pos)
        if not m:
            raise Bad(f"장치 꼴을 못 읽음: {raw}")
        kind, find, at = m.group(1), m.group(4), m.group(5) or m.group(6)
        if at:
            glob_re(at)
        name = m.group(2) or m.group(3)
        if kind == "config":
            glob_re(name)
            if not find:
                raise Bad(f"config 에는 찾을 글자를 쓴다: {raw}")
        got.append({"kind": kind, "name": name, "find": find, "at": at,
                    "by": raw[pos:m.end()].strip().rstrip("·").strip()})
        pos = m.end()
    if not got or raw.rstrip().endswith("·"):
        raise Bad(f"장치 꼴을 못 읽음: {raw}")
    return got


def visible(lines, start):
    """코드 블록과 HTML 주석을 뺀 본문. (줄 번호, 글)을 낸다."""
    fence, comment = None, False
    for no in range(start, len(lines)):
        ln = lines[no].rstrip()
        if fence:
            m = re.match(r"\s*(`{3,}|~{3,})\s*\Z", ln)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        out, i, span = "", 0, False
        if not comment:
            m = re.match(r"\s*(?:[-*+]\s+)?(`{3,}|~{3,})[^`]*\Z", ln)
            if m:
                fence = m.group(1)
                continue
        while i < len(ln):
            if comment:
                end = ln.find("-->", i)
                if end < 0:
                    break
                comment, i = False, end + 3
            elif not span and ln.startswith("<!--", i):
                comment, i = True, i + 4
            else:
                if ln[i] == "`":
                    span = not span and "`" in ln[i + 1:]
                out, i = out + ln[i], i + 1
        yield no + 1, out.rstrip()


def ticked(ln):
    """백틱 안의 글. `<예: …>` 처럼 꺾쇠 안에 든 것은 채우기 전의 예시라 뺀다."""
    holes = [m.span() for m in re.finditer(r"<(?=\S)[^<>]*>", ln)]
    return [m.group(1) for m in re.finditer(r"`([^`]+)`", ln)
            if not any(a < m.start() and m.end() < b for a, b in holes)]


def new_rule(rid, text, line, source, f, human=False, should=False):
    return {"id": rid, "text": text, "line": line, "end": line, "source": source, "file": f,
            "human": human, "should": should, "devices": [], "status": None, "off_mark": False}


def last_mark(text):
    """규칙 글에서 장치 칸을 여는 곳. 없으면 None."""
    return next(reversed(list(MARK.finditer(text))), None)


def load_rule_file(path, shown):
    """규칙 파일 하나. 못 읽은 것은 errors 에 (줄, 글)로 남긴다."""
    data = path.read_bytes()
    lines = data.decode("utf-8", errors="replace").lstrip("\ufeff").splitlines()
    f = {"shown": shown, "head": {}, "errors": [], "rules": [], "refs": []}
    try:
        f["head"], start = read_head(lines)
    except Bad as e:
        f["errors"].append((1, f"머리 문법: {e}. 깨진 머리는 paths: 가 없는 것이 되어 늘 실린다"))
        # 머리를 못 읽어도 본문의 규칙은 보인다. 실제로도 늘 실린다
        start = next((i + 1 for i in range(1, len(lines)) if lines[i].rstrip() == "---"), 0)

    f["lines"], f["start"] = lines, start

    cur, gap = None, False
    for no, ln in visible(lines, start):
        f["refs"] += [(no, ref) for ref in ticked(ln)]
        m = RULE.match(ln)
        if m:
            cur = new_rule(m.group(1), m.group(3), no, "body", f, "사람" in m.group(2), "권함" in m.group(2))
            f["rules"].append(cur)
        elif RULE_LIKE.match(ln):
            f["errors"].append((no, "규칙 줄 꼴을 못 읽음. 줄 처음에 `- **[id]** 글`로 쓴다: " + ln.strip()[:60]))
            cur = None
        elif not ln.strip():
            gap = True
            continue
        elif cur and ln[0] in " \t":
            cur["text"], cur["end"] = (cur["text"] + " " + ln.strip()).strip(), no
        elif cur and not gap and not re.match(r"[-*+#|>]|\d+\.\s", ln):
            cur["text"], cur["end"] = cur["text"] + " " + ln.strip(), no   # 들여쓰지 않고 이어 쓴 줄도 마크다운에서는 같은 항목이다
        else:
            cur = None
        gap = False
    for r in f["rules"]:
        mark = last_mark(r["text"])
        if not mark:
            continue
        raw = re.sub(r"\.\Z", "", r["text"][mark.end():].rstrip())
        if not raw.endswith(")"):
            f["errors"].append((r["line"], f"[{r['id']}] 장치는 글 끝에 쓴다"))
            continue
        try:
            r["devices"] = parse_devices(raw[:-1].strip())
            r["text"], r["off_mark"] = r["text"][:mark.start()].strip(), bool(mark[1])
        except Bad as e:
            f["errors"].append((r["line"], f"[{r['id']}] {e}"))
    for e in f["head"].get("enforced", []):
        should = e["text"].startswith("(권함)")
        r = new_rule(e["id"], e["text"].removeprefix("(권함)").strip(), e["line"], "enforced", f, should=should)
        try:
            r["devices"] = parse_devices(e["by"])
        except Bad as err:
            f["errors"].append((e["line"], f"[{e['id']}] {err}"))
        r["by"] = e["by"]
        f["refs"] += [(e["line"], ref) for ref in ticked(e["text"])]
        f["rules"].append(r)
    return f


def load_hooks():
    """훅의 거절 조건. id 와 title 만 읽는다."""
    try:
        lines = HOOK_FILE.read_text(encoding="utf-8").splitlines()
    except OSError:
        print("rule_index: 훅의 거절 조건을 못 읽음", file=sys.stderr)
        return []
    f = {"shown": "hooks/" + HOOK_FILE.name, "head": {}}
    got = []
    for no, ln in enumerate(lines, 1):
        m = re.match(r"\s*-\s+id:\s*([\w-]+)", ln)
        if m:
            got.append(new_rule(m.group(1), "", no, "hook", f))
        m = re.match(r"\s+title:\s*(.+)\Z", ln)
        if m and got:
            got[-1]["text"] = m.group(1).strip().strip("\"'")
    return got


# ── verify 명령 읽기 ─────────────────────────────────────

def shell_parts(cmd):
    """명령을 [(낱말 목록, 뒤의 연산자)]로. 낱말은 (글, 따옴표 안이었나). 확실히 못 읽으면 None."""
    parts, words, cur, quoted, i = [], [], None, False, 0

    def flush():
        nonlocal cur, quoted
        if cur is not None:
            words.append((cur, quoted))
        cur, quoted = None, False

    while i < len(cmd):
        c = cmd[i]
        if c in "'\"":
            end = cmd.find(c, i + 1)
            chunk = cmd[i + 1:end]
            if end < 0 or (c == '"' and re.search(r"[\\`]", chunk)):
                return None
            cur, quoted, i = (cur or "") + chunk, True, end + 1
        elif c in "`()<>\\":
            return None
        elif c == "#" and cur is None:
            return None
        elif c in "&|;\n":
            flush()
            op = cmd[i:i + 2] if cmd[i:i + 2] in ("&&", "||") else ";" if c == "\n" else c
            if words:
                parts.append((words, op))
            elif op != ";":
                return None
            words, i = [], i + len(op)
        elif c.isspace():
            flush()
            i += 1
        else:
            cur, i = (cur or "") + c, i + 1
    flush()
    if words:
        parts.append((words, ""))
    elif parts and parts[-1][1] == ";":
        parts[-1] = (parts[-1][0], "")
    return parts


def swallowed(parts):
    """조각마다 실패해도 명령 전체가 성공할 수 있는가."""
    out, chain = [False] * len(parts), []
    for i, (_, op) in enumerate(parts):
        chain.append(i)
        if op not in ("", ";", "&"):
            continue
        whole = op != "" or any(parts[j][1] == "||" for j in chain)
        for j in chain:
            out[j] = whole or parts[j][1] == "|"
        chain = []
    for j in chain:
        out[j] = True
    return out


ES_FLAG = {"--quiet", "--fix", "--cache", "--color", "--no-color", "--no-inline-config", "--debug", "--stats",
           "--no-error-on-unmatched-pattern", "--exit-on-fatal-error", "--no-warn-ignored",
           "--report-unused-disable-directives", "--pass-on-no-patterns", "--fix-dry-run"}
ES_VALUE = {"--max-warnings", "--format", "-f", "--output-file", "-o", "--cache-location", "--cache-file",
            "--cache-strategy", "--fix-type", "--concurrency", "--report-unused-disable-directives-severity"}
WRAPPED = {"npx", "bunx", "pnpx"}
OPAQUE = {"turbo", "nx", "make", "just", "task", "run-s", "run-p", "npm-run-all", "npm-run-all2", "concurrently",
          "lerna", "bash", "sh", "zsh", "wireit", "lint-staged", "mise", "docker", "xargs", "find", "eval", "moon"}
GRADLE_TEST = {"test", "check", "build"}
GRADLE_COMPILE = GRADLE_TEST | {"classes", "testClasses", "assemble", "jar", "bootJar"}
MAVEN_TEST = {"test", "package", "verify", "install", "deploy", "integration-test"}


def under(folder, path):
    return folder == "." or path == folder or path.startswith(folder + "/")


def join(cwd, rel):
    return posixpath.normpath(posixpath.join(cwd, rel))


def read_eslint(args, cwd):
    """eslint 가 보는 곳. 설정이나 대상을 바꾸는 선택이 있으면 unsure 에 까닭."""
    inv = {"tool": "eslint", "cwd": cwd, "targets": [], "globs": [], "unsure": None}
    i = 0
    while i < len(args):
        word, quoted = args[i]
        i += 1
        if word == "--":
            continue
        if word.startswith("-"):
            name = word.split("=")[0]
            if name in ES_VALUE:
                i += "=" not in word
            elif name not in ES_FLAG:
                inv["unsure"] = f"eslint 의 {name} 선택을 못 읽음"
            continue
        if "$" in word:
            inv["unsure"] = "eslint 의 대상을 못 읽음"
        elif re.search(r"[*?{\[!]", word):
            try:
                if not quoted or cwd != ".":
                    raise Bad("")
                glob_re(word)
                inv["globs"].append(word if "/" in word else "/" + word)
            except Bad:
                inv["unsure"] = "eslint 의 대상을 못 읽음"
        else:
            inv["targets"].append(join(cwd, word))
    if not inv["targets"] and not inv["globs"]:
        inv["targets"] = [cwd]
    return inv


def read_jvm(args, cwd, maven):
    words = [w for w, _ in args]
    inv = {"tool": "jvm", "cwd": cwd, "test": False, "compile": False, "unsure": None}
    skip, tasks, i = set(), [], 0
    while i < len(words):
        w = words[i]
        i += 1
        if w in ("-x", "--exclude-task") and not maven:
            skip.add(words[i].lstrip(":") if i < len(words) else "")
            i += 1
        elif w in ("-p", "--project-dir") and not maven and i < len(words):
            inv["cwd"] = join(cwd, words[i])
            i += 1
        elif w in ("-m", "--dry-run"):
            return inv
        elif w.startswith(("--tests", "-Dtest=", "-Dit.test=")) or w in ("-f", "-pl", "-b", "-c") or "$" in w:
            inv["unsure"] = "일부만 도는 빌드 명령을 못 읽음"
        elif w.startswith(("-DskipTests", "-Dmaven.test.skip")):
            skip.add("test")
        elif not w.startswith("-"):
            if ":" in w.lstrip(":"):
                inv["unsure"] = "모듈 하나만 도는 빌드 명령을 못 읽음"
            tasks.append(w.lstrip(":").split(":")[-1])
    if maven:
        inv["test"] = "test" not in skip and any(t in MAVEN_TEST for t in tasks)
        inv["compile"] = any(t in MAVEN_TEST | {"compile", "test-compile"} for t in tasks)
    else:
        tasks = [t for t in tasks if t not in skip]
        inv["test"] = "test" not in skip and any(t in GRADLE_TEST for t in tasks)
        inv["compile"] = not any(re.fullmatch(r"compile\w*|classes", s) for s in skip) and any(
            t in GRADLE_COMPILE or re.fullmatch(r"compile\w*Kotlin", t) for t in tasks)
    return inv


class Verify:
    """harness.json 의 verify 에서 eslint · Gradle · Maven 을 부르는 자리를 찾는다."""

    def __init__(self, root, harness=None):
        self.root, self.error, self.cfg = root, None, {}
        try:
            cfg = json.loads((harness or root / ".claude" / "harness.json").read_text(encoding="utf-8"))
            self.cfg = cfg["verify"] if isinstance(cfg.get("verify"), dict) else {}
            packs = (cfg.get("stacks") or {}).get("packs") or []
            roots = {posixpath.normpath(p["root"]) for p in packs if p.get("root")}
        except (OSError, ValueError, TypeError, AttributeError, KeyError):
            self.error, roots = f"{harness or '.claude/harness.json'} 을 못 읽음", set()
        self.apps = sorted(roots or {"."}, key=len, reverse=True)
        self.cfg = {k: v for k, v in self.cfg.items() if not k.startswith("$")}
        self.by_app = any(isinstance(v, dict) for v in self.cfg.values())
        self.cache = {}

    def app_of(self, path):
        """이 파일을 보는 verify 명령의 앱. 팩 루트 밖이어도 명령이 있으면 그 명령의 폴더다."""
        app = next((a for a in self.apps if under(a, path)), None)
        if app is not None:
            return app
        if not self.by_app:
            return "."
        folders = [posixpath.normpath(k) for k, v in self.cfg.items() if isinstance(v, dict)]
        return max((f for f in folders if under(f, path)), key=len, default=None)

    def calls(self, app):
        """(부르는 자리들, 못 따라간 명령)."""
        if app not in self.cache:
            found, opaque = [], []
            if self.by_app:
                box = next((v for k, v in self.cfg.items()
                            if isinstance(v, dict) and posixpath.normpath(k) == app), {})
                cwd = app
            else:
                box, cwd = self.cfg, "."
            for key, cmd in box.items():
                if isinstance(cmd, str) and cmd.strip() and not key.startswith("$"):
                    self.walk(shell_parts(cmd), cmd, cwd, False, (), found, opaque)
            self.cache[app] = found, opaque
        return self.cache[app]

    def walk(self, parts, shown, cwd, masked, stack, found, opaque):
        if parts is None:
            opaque.append(shown)
            return
        for (words, _), lost in zip(parts, swallowed(parts)):
            lost = lost or masked
            env = ""
            while words and (re.match(r"[A-Za-z_]\w*=", words[0][0]) or words[0][0] in ("cross-env", "env")):
                env += words[0][0] + " "
                words = words[1:]
            if not words:
                continue
            first = words[0][0]
            if first == "cd":
                if len(words) != 2 or "$" in words[1][0] or words[1][0].startswith(("~", "/")):
                    opaque.append(shown)
                    return
                cwd = join(cwd, words[1][0])
                continue
            self.command(words, env, shown, cwd, lost, stack, found, opaque)

    def command(self, words, env, shown, cwd, lost, stack, found, opaque):
        name, args = posixpath.basename(words[0][0]), words[1:]
        if name in WRAPPED:
            while args and args[0][0] in ("--no-install", "--no", "--yes", "-y", "--bun", "--"):
                args = args[1:]
            if args and not args[0][0].startswith("-"):
                self.command(args, env, shown, cwd, lost, stack, found, opaque)
            else:
                opaque.append(shown)
        elif name in ("pnpm", "npm", "yarn", "bun"):
            self.package(name, args, env, shown, cwd, lost, stack, found, opaque)
        elif name == "eslint":
            inv = read_eslint(args, cwd)
            if "ESLINT" in env or "NODE_OPTIONS" in env:
                inv["unsure"] = "eslint 앞의 환경 변수를 못 읽음"
            found.append({**inv, "lost": lost})
        elif name in ("gradlew", "gradle", "gradlew.bat", "mvn", "mvnw"):
            found.append({**read_jvm(args, cwd, name.startswith("mvn")), "lost": lost})
        elif name in OPAQUE or name.endswith((".sh", ".py", ".js", ".mjs", ".ts")) or name in ("node", "python3"):
            opaque.append(shown)

    def package(self, tool, args, env, shown, cwd, lost, stack, found, opaque):
        """패키지 매니저 명령. 스크립트면 package.json 을 따라간다."""
        dirs = {"pnpm": ("-C", "--dir"), "npm": ("--prefix",), "yarn": ("--cwd",), "bun": ("--cwd",)}[tool]
        while args and args[0][0].startswith("-"):
            w = args[0][0]
            if w in dirs and len(args) > 1:
                cwd, args = join(cwd, args[1][0]), args[2:]
            elif w in ("-s", "--silent"):
                args = args[1:]
            else:
                opaque.append(shown)
                return
        if not args:
            return
        verb, rest = args[0][0], args[1:]
        if verb in ("exec", "dlx", "x"):
            while rest and rest[0][0] in ("--", "--no", "--yes"):
                rest = rest[1:]
            if rest and not rest[0][0].startswith("-"):
                self.command(rest, env, shown, cwd, lost, stack, found, opaque)
            else:
                opaque.append(shown)
            return
        if verb in ("workspace", "workspaces"):
            opaque.append(shown)
            return
        script, must = verb, False
        if verb in ("run", "run-script"):
            while rest and rest[0][0] in ("-s", "--silent"):
                rest = rest[1:]
            if not rest or rest[0][0].startswith("-"):
                opaque.append(shown)
                return
            script, rest, must = rest[0][0], rest[1:], True
        elif verb == "t":
            script = "test"
        try:
            scripts = json.loads((self.root / cwd / "package.json").read_text(encoding="utf-8")).get("scripts") or {}
            body = scripts.get(script)
        except (OSError, ValueError, AttributeError):
            opaque.append(shown)
            return
        if isinstance(body, str):
            if (cwd, script) in stack or "ESLINT" in env or "NODE_OPTIONS" in env:
                opaque.append(shown)
                return
            parts = shell_parts(body)
            if tool == "npm":
                if any(w.startswith("-") for w, _ in rest[:1]) and rest[0][0] != "--":
                    opaque.append(shown)   # npm 은 -- 없는 선택을 자기가 먹는다
                    return
            if parts and rest:
                rest = rest[1:] if rest[0][0] == "--" else rest
                parts = parts[:-1] + [(parts[-1][0] + rest, parts[-1][1])]
            self.walk(parts, body, cwd, lost, stack + ((cwd, script),), found, opaque)
        elif must:
            opaque.append(shown)
        elif verb not in ("install", "i", "ci", "audit", "add"):
            self.command(args, env, shown, cwd, lost, stack, found, opaque)

    def ask(self, path, tool, need=None):
        """이 파일을 tool 로 보는 자리들. 없으면 (상태, 까닭)."""
        if self.error:
            return [], ("unknown", self.error)
        app = self.app_of(path)
        found, opaque = self.calls(app)
        label = {"eslint": "eslint 를", "test": "테스트를", "compile": "컴파일을"}[need or tool]
        good, why = [], None
        for inv in found:
            if inv["tool"] != tool or (need and not inv[need]):
                continue
            if inv["lost"]:
                why = why or ("off", f"verify 에서 {label} 돌리지만 실패를 삼킴")
            elif inv["unsure"]:
                why = ("unknown", inv["unsure"])
            elif tool == "eslint" and not (any(under(t, path) for t in inv["targets"]) or any(glob_re(g).match(path) for g in inv["globs"])):
                why = why or ("off", "verify 의 eslint 가 안 보는 폴더")
            elif tool == "jvm" and not under(inv["cwd"], path):
                why = why or ("off", "verify 의 빌드 명령이 안 보는 폴더")
            else:
                good.append(inv)
        if not good and opaque and (why is None or why[0] == "off"):
            why = ("unknown", f"verify 명령을 끝까지 못 따라감: {opaque[0][:60]}")
        return good, why or ("off", f"verify 에 {label} 돌리는 명령이 없음")


# ── 코틀린 테스트 읽기 ───────────────────────────────────

def kotlin_views(text):
    """같은 길이의 글 둘: 주석을 지운 것, 주석과 문자열을 지운 것."""
    code, bare, i, n = [], [], 0, len(text)

    def put(chunk, in_code, in_bare):
        blank = re.sub(r"[^\n]", " ", chunk)
        code.append(chunk if in_code else blank)
        bare.append(chunk if in_bare else blank)

    while i < n:
        if text.startswith("//", i):
            end = text.find("\n", i)
            end = n if end < 0 else end
            put(text[i:end], False, False)
        elif text.startswith("/*", i):
            depth, end = 1, i + 2
            while end < n and depth:
                step = text[end:end + 2]
                depth += (step == "/*") - (step == "*/")
                end += 2 if step in ("/*", "*/") else 1
            put(text[i:end], False, False)
        elif text.startswith('"""', i):
            end = text.find('"""', i + 3)
            end = n if end < 0 else end + 3
            put(text[i:end], True, False)
        elif text[i] in "\"'`":
            m = re.compile(r"%s(?:\\.|[^\\\n%s])*%s?" % ((text[i],) * 3)).match(text, i)
            end = m.end()
            put(text[i:end], True, text[i] == "`")
        else:
            end = i + 1
            put(text[i], True, True)
        i = end
    return "".join(code), "".join(bare)


ANN = r"@(?:[a-z]+:)?[\w.]+(?:[ \t]*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?"
MODS = r"(?:private|internal|public|protected|open|final|abstract|lateinit|override|const|data|sealed)"
PRE = rf"((?:(?:{ANN}|\b{MODS}\b)\s*)*)"
CLASS = re.compile(PRE + r"\bclass\s+(\w+)")
OFF_MARK = re.compile(r"@(?:[\w.]*\.)?(?:ArchIgnore|Disabled\w*|Enabled\w*|Ignore)\b")


class KotlinTests:
    """한 앱의 src/test 안 클래스."""

    def __init__(self, root, files):
        self.classes = []
        for path in files:
            if not path.endswith(".kt") or "/src/test/" not in "/" + path:
                continue
            code, bare = kotlin_views((root / path).read_text(encoding="utf-8", errors="replace"))
            for m in CLASS.finditer(bare):
                start = bare.find("{", m.end())
                following = re.search(r"\bclass\s", bare[m.end():])
                if start < 0 or (following and m.end() + following.start() < start):
                    continue
                depth = 0
                for end in range(start, len(bare)):
                    depth += (bare[end] == "{") - (bare[end] == "}")
                    if depth == 0:
                        break
                self.classes.append({"path": path, "name": m.group(2), "ann": m.group(1),
                                     "ann_code": code[m.start(1):m.end(1)], "body": bare[start + 1:end]})


def top_level(body):
    """클래스 바로 아래 글만. 안쪽 중괄호의 글은 지운다."""
    out, depth = [], 0
    for c in body:
        depth -= c == "}"
        out.append(c if depth == 0 or c == "\n" else " ")
        depth += c == "{"
    return "".join(out)


# ── 린트 설정 묻기 ───────────────────────────────────────

ESLINT_JS = r"""
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
import path from "node:path";
let input = "";
for await (const chunk of process.stdin) input += chunk;
const { cwd, files, rules } = JSON.parse(input);
// 다른 설정이 있어야 움직이는 규칙. [이름, 빠진 설정의 이름을 내는 함수(있으면 null)]
const NEEDS = [
  [/^(import(?:-x)?)\/no-cycle$/, ([, p], s, ext) =>
    [s[`${p}/extensions`], ...Object.values(s[`${p}/parsers`] ?? {})].flat().includes(ext) ? null : `${p}/extensions`],
  [/^boundaries\//, (_, s) => Object.keys(s["boundaries/elements"] ?? {}).length ? null : "boundaries/elements"],
];
const missing = (name, settings, ext) => {
  for (const [re, check] of NEEDS) { const m = name.match(re); if (m) return check(m, settings ?? {}, ext); }
  return null;
};
const done = (o) => process.stdout.write("\n@@RULE_INDEX@@" + JSON.stringify(o), () => process.exit(0));
process.chdir(cwd);
let entry;
try { entry = createRequire(path.join(cwd, "package.json")).resolve("eslint"); } catch { entry = null; }
if (!entry) done({ error: "eslint 가 안 깔림" });
else {
  try {
    const mod = await import(pathToFileURL(entry).href);
    const ESLint = mod.ESLint ?? mod.default?.ESLint;
    if (Number(ESLint.version.split(".")[0]) < 9) done({ error: "eslint 9 아래 판의 설정은 못 읽음" });
    else {
      const eslint = new ESLint({ cwd });
      const texts = [], seen = new Map(), out = {};
      for (const [rel, abs] of files) {
        const config = await eslint.calculateConfigForFile(abs);
        if (!config) { out[rel] = null; continue; }
        out[rel] = {};
        for (const name of rules) {
          const v = config.rules?.[name];
          if (v === undefined) continue;
          const level = Array.isArray(v) ? v[0] : v;
          // 안내 글(message)은 금지가 아니다. 선택자가 사라져도 글자가 남아 켜짐으로 보인다
          const text = JSON.stringify(Array.isArray(v) ? v.slice(1) : [], (k, x) => (k === "message" ? undefined : x));
          if (!seen.has(text)) { seen.set(text, texts.length); texts.push(text); }
          out[rel][name] = [level === 2 || level === "error" ? 2 : level === 1 || level === "warn" ? 1 : 0, seen.get(text),
            missing(name, config.settings, path.extname(abs))];
        }
      }
      done({ files: out, texts });
    }
  } catch (e) { done({ error: "eslint 설정 오류" + (e?.code ? ` (${e.code})` : "") }); }
}
"""


def ask_eslint(root, cwd, files, rules, timeout):
    """{"files": …, "texts": …} 또는 {"error": 까닭}. 일부만 받은 답은 쓰지 않는다."""
    folder = root / cwd
    if not folder.is_dir():
        return {"error": "린트를 돌릴 폴더가 없음"}
    ask = json.dumps({"cwd": str(folder), "files": [[f, str(root / f)] for f in files], "rules": rules})
    try:
        r = subprocess.run(["node", "--input-type=module", "-e", ESLINT_JS], input=ask, cwd=folder,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"error": "시간 넘김"}
    except OSError:
        return {"error": "node 를 안 찾음"}
    try:
        return json.loads(r.stdout.rsplit("@@RULE_INDEX@@", 1)[1])
    except (IndexError, ValueError):
        return {"error": "eslint 설정을 못 읽음"}


# ── 장치 확인 ────────────────────────────────────────────

def is_side(path):
    """테스트 · 스토리 · 생성물."""
    name = posixpath.basename(path)
    return bool(re.search(r"\.(?:test|spec|stories|msw|gen)\.", name) or name.startswith("generated.")
                or name.endswith(".d.ts") or "/src/test/" in "/" + path)


def all_on(results):
    """다 켜져야 켜짐."""
    for want in ("off", "unknown"):
        for r in results:
            if r[0] == want:
                return r
    return results[0]


def any_on(results):
    """하나라도 켜지면 켜짐."""
    for want in ("on", "unknown"):
        for r in results:
            if r[0] == want:
                return r
    return results[0]


class Project:
    def __init__(self, root, timeout, harness=None):
        self.root, self.timeout = root, timeout
        r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           capture_output=True)
        if r.returncode:
            raise Usage(f"git 레포가 아님: {root}")
        names = {os.fsdecode(p) for p in r.stdout.split(b"\0") if p}
        self.files = sorted(n for n in names if (root / n).is_file())
        self.verify = Verify(root, harness)
        self.lint, self.kotlin, self.texts = {}, {}, {}

    def text(self, path):
        if path not in self.texts:
            try:
                self.texts[path] = (self.root / path).read_text(encoding="utf-8", errors="replace")
            except OSError:
                self.texts[path] = ""
        return self.texts[path]

    def scope(self, rule, given):
        """장치를 볼 파일."""
        pats, code = rule["file"]["head"].get("paths"), rule["file"]["head"].get("code")
        if given is None:
            files = self.files if pats is None else [f for f in self.files if hit(pats, f)]
        else:
            files = [f for f in given if self.matches(pats, code, f)]
        ats = [d["at"] for d in rule["devices"]]
        if all(ats):
            files = [f for f in files if hit(ats, f)]
        return [f for f in files if not is_side(f)] or files

    def matches(self, pats, code, path):
        if pats is None or hit(pats, path):
            return True
        return bool(code) and (self.root / path).is_file() and any(re.search(c, self.text(path)) for c in code)

    def judge(self, rules, given=None):
        """규칙마다 장치의 상태를 채운다."""
        work = [(r, self.scope(r, given)) for r in rules if r["devices"]]
        self.prepare_lint(work)
        for rule, files in work:
            for d in rule["devices"]:
                mine = [f for f in files if not d["at"] or hit([d["at"]], f)]
                d["status"], d["reason"] = self.over(mine, lambda f, d=d: self.one(d, f))
            rule["status"], rule["reason"] = self.over(files, lambda f, r=rule: self.combined(r, f))

    @staticmethod
    def over(files, ask):
        """파일 전부가 막혀야 켜짐. 까닭에는 처음 안 막힌 파일을 적는다."""
        if not files:
            return "unknown", "맞는 파일이 없음"
        unsure = None
        for f in files:
            status, why = ask(f)
            if status == "off":
                return "off", f"{f}: {why}"
            if status == "unknown" and unsure is None:
                unsure = why
        return ("unknown", unsure) if unsure is not None else ("on", "")

    def combined(self, rule, path):
        kinds = {}
        for d in rule["devices"]:
            if not d["at"] or hit([d["at"]], path):
                kinds.setdefault(d["kind"], []).append(self.one(d, path))
        return any_on([all_on(v) for v in kinds.values()])

    def one(self, d, path):
        kind = d["kind"]
        if kind not in KINDS:
            return "unknown", f"모르는 장치 종류 {kind}"
        ext = {"eslint": JS_EXT, "archunit": (".kt",), "compiler": COMPILER_EXT.get(d["name"])}.get(kind)
        if kind == "compiler" and not ext:
            return "unknown", f"모르는 컴파일러 {d['name']}"
        if ext and not path.endswith(ext):
            return "off", f"{kind} 가 못 막는 파일" + ("" if d["at"] else NARROW)
        if self.verify.error:
            return "unknown", self.verify.error
        if self.verify.app_of(path) is None:
            return "off", "어느 앱에도 안 드는 파일" + ("" if d["at"] else NARROW)
        tool, need = ("eslint", None) if kind == "eslint" else ("jvm", "compile" if kind == "compiler" else "test")
        calls, why = self.verify.ask(path, tool, need)
        if not calls:
            return why
        if kind == "compiler":
            return "on", ""
        return getattr(self, "by_" + kind)(d, path, calls)

    def prepare_lint(self, work):
        """린트를 부르는 폴더마다 한 번에 묻는다."""
        want = {}
        for rule, files in work:
            for d in rule["devices"]:
                if d["kind"] != "eslint" or self.verify.error:
                    continue
                for f in files:
                    if f.endswith(JS_EXT) and self.verify.app_of(f) and (not d["at"] or hit([d["at"]], f)):
                        for inv in self.verify.ask(f, "eslint")[0]:
                            box = want.setdefault(inv["cwd"], (set(), set()))
                            box[0].add(f)
                            box[1].add(d["name"])
        for cwd, (files, rules) in want.items():
            self.lint[cwd] = ask_eslint(self.root, cwd, sorted(files), sorted(rules), self.timeout)

    def by_eslint(self, d, path, calls):
        results = []
        for inv in calls:
            got = self.lint[inv["cwd"]]
            if "error" in got:
                results.append(("unknown", got["error"]))
            elif got["files"][path] is None:
                results.append(("off", "린트가 안 보는 파일"))
            else:
                level, text, lack = got["files"][path].get(d["name"], (0, None, None))
                if level != 2:
                    results.append(("off", "경고로만 켜짐" if level == 1 else f"{d['name']} 가 안 켜짐"))
                elif d["find"] and not any(x in got["texts"][text] for x in d["find"].split("|") if x):
                    results.append(("off", f"설정에 찾을 글자가 없음: {d['find']}"))
                elif lack:
                    results.append(("unknown", f"{d['name']} 가 움직이는 데 필요한 설정이 확인 안 됨: {lack}"))
                else:
                    results.append(("on", ""))
        return any_on(results)

    def tests_of(self, path, calls):
        app = self.verify.app_of(path)
        if app not in self.kotlin:
            self.kotlin[app] = KotlinTests(self.root, [f for f in self.files if self.verify.app_of(f) == app]).classes
        return [c for c in self.kotlin[app] if any(under(inv["cwd"], c["path"]) for inv in calls)]

    def by_archunit(self, d, path, calls):
        if "/src/main/" not in "/" + path:
            return "off", "archunit 이 안 보는 파일" + ("" if d["at"] else NARROW)
        find = re.compile(PRE + rf"\b(?:val|fun)\s+`?{re.escape(d['name'])}`?(?!\w)")
        results = []
        for c in self.tests_of(path, calls):
            if not re.search(r"@(?:[\w.]*\.)?AnalyzeClasses\b", c["ann"]):
                continue
            for m in find.finditer(top_level(c["body"])):
                if not re.search(r"@(?:[a-z]+:)?(?:[\w.]*\.)?ArchTest\b", m.group(1)):
                    continue
                if OFF_MARK.search(m.group(1)) or OFF_MARK.search(c["ann"]) or "abstract" in c["ann"]:
                    results.append(("off", f"{d['name']} 에 꺼 두는 표시가 있음"))
                    continue
                results.append(self.analyzed(c, path))
        return any_on(results) if results else ("off", f"{d['name']} 검사가 없음")

    def analyzed(self, c, path):
        """그 검사가 보는 패키지에 이 파일이 드는가."""
        if "OnlyIncludeTests" in c["ann"]:
            return "off", "테스트 코드만 보는 검사"
        m = re.search(r"\bpackages\s*=\s*(?:\[([^\]]*)\]|(\"[^\"]*\"))", c["ann_code"])
        if not m:
            return "unknown", "검사가 보는 패키지를 못 읽음"
        packages = re.findall(r"\"([^\"$]+)\"", m.group(1) or m.group(2))
        if not packages:
            return "unknown", "검사가 보는 패키지를 못 읽음"
        found = None
        if (self.root / path).is_file():
            found = re.search(r"^\s*package\s+([\w.`]+)", kotlin_views(self.text(path))[1], re.M)
        here = found.group(1).replace("`", "") if found else re.sub(
            r"\A.*?/src/main/[^/]+/", "", "/" + posixpath.dirname(path)).replace("/", ".")
        for p in packages:
            p = p.rstrip(".")
            if here == p or here.startswith(p + "."):
                return "on", ""
        return "off", f"검사가 안 보는 패키지 {here}"

    def by_test(self, d, path, calls):
        found = [c for c in self.tests_of(path, calls) if c["name"] == d["name"]]
        if not found:
            return "off", f"{d['name']} 테스트가 없음"
        for c in found:
            if OFF_MARK.search(c["ann"]) or OFF_MARK.search(c["body"]) or "abstract" in c["ann"]:
                return "off", f"{d['name']} 에 꺼 두는 표시가 있음"
            if not re.search(r"@(?:[\w.]*\.)?Test\b", c["body"]):
                return "off", f"{d['name']} 에 @Test 가 없음"
        return "on", ""

    def by_config(self, d, path, calls):
        app = self.verify.app_of(path)
        key = re.match(r"([\w.-]+)\s*([:=])\s*(.+)\Z", d["find"])
        wants = [w.strip() for w in (key.group(3) if key else d["find"]).split("|") if w.strip()]
        seen = False
        for f in self.files:
            if self.verify.app_of(f) != app or not glob_re(d["name"]).match(f):
                continue
            for ln in self.text(f).splitlines():
                ln = re.sub(r"(?:^\s*(?:#|//|!)|\s#).*\Z", "", ln)
                if not key:
                    seen = seen or any(w in ln for w in wants)
                    continue
                m = re.match(rf"\s*(?:-\s+)?[\"']?(?:[\w-]+\.)*{re.escape(key.group(1))}[\"']?\s*[:=]\s*(.*?)\s*\Z", ln)
                if m:
                    if m.group(1).rstrip(",").strip("\"'") not in wants:
                        return "off", f"{f} 에 다른 값이 있음"
                    seen = True
        return ("on", "") if seen else ("off", f"설정에 그 값이 없음: {d['find']}")


# ── 명령 셋 ──────────────────────────────────────────────

def judge_of(r):
    if r["source"] == "hook":
        return "hook"
    if r["status"] == "on":
        return "machine"
    return "human" if r["human"] else "ai"


def as_json(r):
    head = r["file"]["head"]
    return {"id": r["id"], "level": "should" if r["should"] else "must", "judge": judge_of(r),
            "paths": head.get("paths"), "code": head.get("code"),
            "devices": [{"by": d["by"], "status": d["status"], "reason": d["reason"]} for d in r["devices"]],
            "status": r["status"], "source": r["source"], "file": r["file"]["shown"], "line": r["line"],
            "text": r["text"]}


def as_line(r):
    head = r["file"]["head"]
    if r["source"] == "hook":
        where = "명령"
    else:
        where = "늘" if head.get("paths") is None else ", ".join(head["paths"]) or "경로 없음"
        if head.get("code"):
            where += " · 코드 " + ", ".join(head["code"])
    devices = " · ".join(f"{d['by']} {LABEL[d['status']]}" + (f"({d['reason']})" if d["reason"] else "")
                         for d in r["devices"])
    if len(r["devices"]) > 1:
        devices += f" → {LABEL[r['status']]}"
    return " | ".join([r["id"], "권함" if r["should"] else "지킴", where, JUDGE[judge_of(r)], devices or "-",
                       f"{r['file']['shown']}:{r['line']}"])


def restore_line(r):
    return f"- **[{r['id']}]** {'(권함) ' if r['should'] else ''}{r['text']} (장치: {r['by']})"


def cmd_list(rules, as_js):
    if as_js:
        print(json.dumps({"version": 1, "rules": [as_json(r) for r in rules]}, ensure_ascii=False, indent=2))
        return
    for r in rules:
        print(as_line(r))


def cmd_for(rules, as_js):
    ai = [r for r in rules if judge_of(r) == "ai"]
    if as_js:
        print(json.dumps({"version": 1, "rules": [as_json(r) for r in rules], "ai": [r["id"] for r in ai]},
                         ensure_ascii=False, indent=2))
        return
    for r in rules:
        print(as_line(r))
        if r["source"] == "enforced" and r["status"] != "on":
            print(f"  글: {r['text']}")
    print("AI가 볼 것: " + (", ".join(r["id"] + ("(권함)" if r["should"] else "") for r in ai) or "없음"))


def file_ref(raw):
    """백틱 안의 글이 파일 경로면 그 경로, 아니면 None."""
    ref = re.sub(r"(?::\d+(?:-\d+)?|#[^/]*)\Z", "", raw)
    if "/" not in ref or re.search(r"[*<>{}…\s$]|://", ref) or ref.startswith(("~", "/", "../")):
        return None
    ref = ref.removeprefix("./")
    return ref if re.search(r"[^/]\.[A-Za-z][A-Za-z0-9]*\Z", ref) else None


def template_has(ref):
    if LEDGER.match(posixpath.basename(ref)):
        return True
    if (TEMPLATES / ref).exists():
        return True
    parts = ref.split("/")
    return (len(parts) > 2 and parts[1] in ("rules", "references")
            and any(TEMPLATES.glob("stacks/**/" + "/".join(parts[1:]))))


def changed_after(root, path, day):
    """처음 더한 커밋을 빼고, day 뒤에 바뀐 마지막 날. 없으면 None."""
    r = subprocess.run(["git", "-C", str(root), "log", "--format=%cs", "--", ":(literal)" + path],
                       capture_output=True, text=True)
    days = r.stdout.split()[:-1]
    return max(days) if r.returncode == 0 and days and max(days) > day else None


def reaches(project, f, path):
    """paths: 가 있는 규칙 파일이 path 에 걸리나. 자기 머리의 code: 줄이 자기 패턴에 맞는 것은 세지 않는다."""
    code = None if path == f["shown"] else f["head"].get("code")
    return project.matches(f["head"]["paths"], code, path)


def cmd_check(files, rules, project, root, template, as_js, removed=()):
    """removed(지우거나 옮긴 옛 경로)를 주면 그 경로를 가리킨 「깨짐」과 그 경로가 걸리던 0개 알림만 낸다. 오류는 그대로다."""
    errors, notes = [], []
    gone = []   # removed 를 가리킨 「깨짐」 줄
    seen = {}
    retired = {i: f["shown"] for f in files for i in f["head"].get("retired", [])}
    for r in rules:
        at = f"{r['file']['shown']}:{r['line']}"
        if r["id"] in seen:
            errors.append(f"{at} id 겹침 [{r['id']}]: {seen[r['id']]} 에도 있음")
        seen.setdefault(r["id"], at)
        if r["id"] in retired:
            errors.append(f"{at} 지운 id 다시 씀 [{r['id']}]: {retired[r['id']]} 의 retired 에 있음")
    for f in files:
        head = f["head"]
        errors += [f"{f['shown']}:{no} {msg}" for no, msg in f["errors"]]
        if "paths" in head and not head["paths"] and not (template and head.get("code")):
            errors.append(f"{f['shown']}:1 paths: 가 비었음. 어느 파일에도 안 걸린다")
        done = set()
        for no, raw in f["refs"]:
            ref = file_ref(raw)
            if not ref or ref in done:
                continue
            done.add(ref)
            if ref.startswith(".claude/"):
                if ref not in MAY_BE_MISSING and not (template_has(ref) if template else (root / ref).exists()):
                    if LEDGER.match(ref.removeprefix(".claude/rules/")):   # 장부는 안 깔 수 있다
                        notes.append(f"{f['shown']}:{no} 장부 없음: {ref}")
                    else:
                        errors.append(f"{f['shown']}:{no} 가리킨 파일이 없음: {ref}")
                    continue
            if template:
                continue
            real = [ref] if (root / ref).is_file() else [x for x in project.files if x.endswith("/" + ref)]
            if not real:
                was_removed = any(("/" + x).endswith("/" + ref) for x in removed)   # 앱 폴더를 빼고 짧게 적은 것도 맞춘다
                if not ref.startswith(".claude/") and (was_removed or ref not in MAY_BE_MISSING):
                    notes.append(f"{f['shown']}:{no} 깨짐: {ref} 가 없음")
                    if was_removed:
                        gone.append(notes[-1])
                continue
            for x in real if head.get("checked") else []:
                day = changed_after(root, x, head["checked"])
                if day:
                    notes.append(f"{f['shown']}:{no} 다시 볼 것: {x} 가 {day} 에 바뀜(checked {head['checked']})")
    for r in rules if not template else []:
        at = f"{r['file']['shown']}:{r['line']}"
        if r["source"] == "enforced" and r["status"] != "on":
            why = r.get("reason") or "장치 꼴을 못 읽음"
            notes.append(f"{at} 막는 장치가 {LABEL[r['status'] or 'unknown']}인데 글도 없음 [{r['id']}]: {why}\n"
                         f"  되돌릴 줄: {restore_line(r)}")
        elif r["source"] == "body" and r["status"] == "on":
            notes.append(f"{at} 글을 빼도 됨 [{r['id']}]: 장치가 켜짐")
    if removed:
        notes = gone
    empty = [] if template else [
        f["shown"] for f in files
        if f["head"].get("paths") and not any(reaches(project, f, x) for x in project.files)
        and (not removed or any(hit(f["head"]["paths"], x) for x in removed))]   # 지운 파일은 글이 없어 code: 는 못 본다
    if empty:
        notes.append(f"걸리는 파일 0개: {', '.join(empty)} ({len(empty)}개)")
    if as_js:
        print(json.dumps({"version": 1, "errors": errors, "notices": notes}, ensure_ascii=False, indent=2))
    else:
        for e in errors:
            print("오류 " + e)
        for n in notes:
            print("알림 " + n)
        print(f"규칙 {sum(r['source'] != 'hook' for r in rules)}개 · 오류 {len(errors)} · 알림 {len(notes)}")
    return 1 if errors else 0


def cmd_gaps(files, ledgers, project, as_js):
    """git 이 아는 파일마다 세 층 중 하나: 폴더 규칙 닿음 · 공통 규칙만 · 늘 실리는 것만.

    공통 규칙은 그 확장자의 파일 전부에 걸리는 규칙 파일이다. 확장자마다 따로 가른다.
    장부는 규칙 파일이 아니지만 그 paths: 가 닿는 파일은 맡은 곳이 있는 것이라, 그 확장자 전부에 걸려도 닿음으로 센다."""
    ledgers = [f for f in ledgers if f["head"].get("paths")]
    scoped = [f for f in files if f["head"].get("paths") is not None]
    groups = {}   # 확장자(없으면 파일 이름) → {파일: 걸리는 규칙 파일들}
    for path in project.files:
        name = posixpath.basename(path)
        key = posixpath.splitext(name)[1] or name
        groups.setdefault(key, {})[path] = {f["shown"] for f in scoped if reaches(project, f, path)}
    exts, folders = [], {}
    for key, reach in groups.items():
        common = set.intersection(*reach.values())
        row = {"key": key, "files": len(reach), "folder": 0, "common": 0, "always": 0, "common_rules": sorted(common)}
        for path, rules in reach.items():
            layer = "folder" if rules - common or any(reaches(project, f, path) for f in ledgers) else "common" if rules else "always"
            row[layer] += 1
            d = folders.setdefault(posixpath.dirname(path) or ".", {"uncovered": 0, "files": 0})
            d["files"] += 1
            d["uncovered"] += layer != "folder"
        exts.append(row)
    exts.sort(key=lambda x: (-x["files"], x["key"]))
    gaps = sorted(({"dir": k, **v} for k, v in folders.items() if v["uncovered"]),
                  key=lambda x: (-x["uncovered"], x["dir"]))
    shown, more = gaps[:GAP_FOLDERS], len(gaps[GAP_FOLDERS:])
    if as_js:
        print(json.dumps({"version": 1, "exts": exts, "folders": shown, "more": more}, ensure_ascii=False, indent=2))
        return
    for x in exts:
        print(f"{x['key']} | 파일 {x['files']} | 폴더 규칙 닿음 {x['folder']} · 공통 규칙만 {x['common']}"
              f" · 늘 실리는 것만 {x['always']} | 공통: {', '.join(x['common_rules']) or '-'}")
    for x in shown:
        print(f"{x['dir']}/ | 안 닿음 {x['uncovered']} / 파일 {x['files']}")
    if more:
        print(f"외 {more}개")


# ── 들어오는 곳 ──────────────────────────────────────────

def positive(raw):
    value = float(raw)
    if not 0 < value < float("inf"):
        raise ValueError
    return value


def find_root(given):
    if given:
        root = Path(given)
    else:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if r.returncode:
            raise Usage("git 레포 안에서 부르거나 --root 를 준다")
        root = Path(r.stdout.rstrip("\n"))
    if not root.is_dir():
        raise Usage(f"폴더를 못 읽음: {root}")
    return root.resolve()


def shown_path(path, root):
    for base in (root, PLUGIN):
        if path.is_relative_to(base):
            return path.relative_to(base).as_posix()
    return str(path)


def rel_files(paths, root):
    got = []
    for p in paths:
        full = Path(os.path.normpath(root / p))
        if not full.is_relative_to(root):
            full = full.parent.resolve() / full.name   # /tmp 처럼 링크를 거친 절대 경로
        if not full.is_relative_to(root) or full == root:
            raise Usage(f"레포 밖의 파일: {p}")
        got.append(full.relative_to(root).as_posix())
    return got


def run(args):
    if args.command == "gaps" and args.template:
        raise Usage("gaps 는 --template 과 같이 쓰지 않는다")
    if args.command == "check" and args.removed and args.template:
        raise Usage("--removed 는 --template 과 같이 쓰지 않는다")
    root = find_root(args.root)
    folders = [Path(f).resolve() for f in args.rules or []]
    if not folders:
        folders = ([TEMPLATES / ".claude" / "rules", *sorted((TEMPLATES / "stacks").glob("**/rules"))]
                   if args.template else [root / ".claude" / "rules"])
    paths = []
    for folder in folders:
        if not folder.is_dir():
            raise Usage(f"규칙 폴더를 못 읽음: {folder}")
        paths += [p for p in sorted(folder.rglob("*.md")) if p not in paths and not LEDGER.match(p.name)]
    files = [load_rule_file(p, shown_path(p, root)) for p in paths]
    if args.command != "check":
        for f in files:
            for no, msg in f["errors"]:
                print(f"rule_index: {f['shown']}:{no} {msg}", file=sys.stderr)
    rules = [r for f in files for r in f["rules"]]
    project = None if args.template and args.command != "for" else Project(
        root, args.timeout, Path(args.harness).resolve() if args.harness else None)
    if args.command == "gaps":   # 장치는 안 본다
        ledgers = [load_rule_file(p, shown_path(p, root)) for folder in folders
                   for p in sorted(folder.rglob("*.md")) if LEDGER.match(p.name)]
        cmd_gaps(files, ledgers, project, args.json)
        return 0
    given = None
    if args.command == "for":
        given = rel_files(args.files, root)
        rules = [r for r in rules
                 if any(project.matches(r["file"]["head"].get("paths"), r["file"]["head"].get("code"), g) for g in given)]
    if args.template:
        for r in rules:
            for d in r["devices"]:
                d["status"], d["reason"] = "unknown", "템플릿이라 확인하지 않음"
            r["status"] = "unknown" if r["devices"] else None
    else:
        project.judge(rules, given)
    if args.command == "for":
        cmd_for(rules, args.json)
        return 0
    rules += load_hooks()
    if args.command == "list":
        cmd_list(rules, args.json)
        return 0
    return cmd_check(files, rules, project, root, args.template, args.json, rel_files(args.removed, root))


def main():
    ap = argparse.ArgumentParser(prog="rule_index.py", usage=__doc__.split("Usage:\n")[1].split("\n\n장치는")[0])
    ap.add_argument("--root")
    ap.add_argument("--rules", action="append")
    ap.add_argument("--harness")
    ap.add_argument("--template", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--timeout", type=positive, default=60)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("for").add_argument("files", nargs="+")
    sub.add_parser("check").add_argument("--removed", nargs="+", default=[], metavar="옛경로")
    sub.add_parser("gaps")
    try:
        return run(ap.parse_args())
    except (Usage, OSError) as e:
        print(f"rule_index: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
