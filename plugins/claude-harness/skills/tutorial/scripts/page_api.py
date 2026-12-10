#!/usr/bin/env python3
"""튜토리얼 연관 페이지 찾기 — 페이지 파일에서 API를 이름 단위로 따라가 연관 페이지를 낸다 (하네스 레포 ADR-050 D3).

규칙의 정본은 references/page-map.md 「연관 페이지 찾기」다. 이 스크립트는 그 규칙을 옮긴 것이다.
- 페이지 파일 전체(`X.getLayout = …` 문장 제외)에서 시작한다.
- 가져온 이름은 그 이름이 정의된 본문만 본다. 같은 파일의 다른 내보내기는 따라가지 않는다.
  같은 파일 안에서 그 본문이 부르는 최상위 도우미는 따라간다. 깊이를 끊지 않는다.
- 주석 · 문자열 속 글자는 이름이 아니다. `.` 뒤 이름은 따라가지 않는다(`import * as NS`의 `NS.이름`만 예외).
- 요청 클라이언트 호출은 fetch · axios · ky · --client 이름, 또는 클라이언트로 판정된 정의를 `이름(` · `이름.메서드(`로
  부르는 자리다(사이에 타입 인자 `<…>` 가능). 정의 본문에 그 호출의 첫 인자가 글자 문자열('…' · "…" · `…`)인 것이
  하나라도 있으면 그 정의가 API 함수다(본문은 더 따라가되 그 안에서는 감싸기로 들어가지 않는다). 호출은 있는데 첫 인자가 모두 글자가 아니면(변수 · 객체 ·
  빈 괄호) 클라이언트(감싸기)다: axios.create({…}) · 인스턴스 생성 함수 · 그 결과 상수 · 공용 get(url).
  클라이언트 안으로도 따라간다. --client 는 첫 인자가 글자가 아닌 감싸기를 클라이언트로 더 알려 줄 때 쓴다.
- 두 페이지 이상이 부르고, 넘긴 페이지 수의 8할 이상이 부르는 API는 common으로 빼고 apis · related에 넣지 않는다.
안전: .ts .tsx .js .jsx .mjs .cjs 파일과 tsconfig.json · jsconfig.json만 연다. 레포 루트 밖(링크를 푼 실제 경로 기준)은
열지 않고 unresolved에 낸다. 출력 경로는 모두 레포 기준 상대 경로다. 어떤 파일도 쓰지 않는다.

Usage:
    page_api.py <레포 루트> <페이지 파일 …> [--skip 이름]… [--client 이름]…
        페이지 파일은 레포 기준 상대 경로 또는 레포 안 절대 경로

출력(stdout, JSON 한 덩어리):
    {"pages": [{"page": 경로, "apis": [{"name", "def": 정의 파일, "line": "파일:줄"}],
                "related": [{"page": 경로, "apis": [이름 …]}]}],
     "common": [{"name", "def", "pages": 수}],
     "unresolved": ["가져오는 파일: 가져온 곳"]}

이유 한 줄은 stderr 에 쓴다.
Exit: 0 정상(못 푼 것이 있어도) · 2 사용법 오류(레포 루트가 폴더가 아님 · 페이지 파일이 없거나 레포 밖 · 페이지 0개)
"""
import json
import os
import re
import sys

EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
CONFIGS = ("tsconfig.json", "jsconfig.json")
TOP_KW = re.compile(r"[ \t]*(export|import|const|let|var|function|class|async|type|interface)\b")
NAME_RE = re.compile(r"[A-Za-z_$][\w$]*")
CLOSE = {"(": ")", "[": "]", "{": "}"}


QUOTE_KW = {"return", "case", "typeof", "void", "in", "of", "instanceof", "throw", "yield", "await",
            "delete", "else", "do", "new"}


def quote_opens(src, i):
    """src[i] 따옴표가 문자열 시작이면 참. 바로 앞이 이름 글자면, 그 낱말이 키워드일 때만 참."""
    s = i - 1
    while s >= 0 and (src[s].isalnum() or src[s] in "_$"):
        s -= 1
    word = src[s + 1:i]
    return not word or word in QUOTE_KW


def scan(src):
    """(t1, t2). t1: 주석을 빈칸으로. t2: 주석 · 문자열 글자까지 빈칸으로(`${…}` 안은 남김). 줄바꿈은 지킨다."""
    t1, t2 = list(src), list(src)
    n = len(src)

    def blank(arr, a, b):
        for k in range(a, min(b, n)):
            if arr[k] != "\n":
                arr[k] = " "

    stack = []  # 템플릿 `${…}` 안의 중괄호 깊이

    def template(j):
        while j < n:
            c = src[j]
            if c == "\\":
                blank(t2, j, j + 2)
                j += 2
            elif c == "`":
                return j + 1
            elif c == "$" and src[j + 1:j + 2] == "{":
                stack.append(0)
                return j + 2
            else:
                blank(t2, j, j + 1)
                j += 1
        return n

    i = 0
    while i < n:
        c = src[i]
        nx = src[i + 1:i + 2]
        if c == "/" and nx == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            blank(t1, i, j)
            blank(t2, i, j)
            i = j
        elif c == "/" and nx == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            blank(t1, i, j)
            blank(t2, i, j)
            i = j
        elif c in "'\"" and quote_opens(src, i):
            # 이름 글자 바로 뒤 따옴표(Don't)는 문자열 시작이 아니다(키워드 뒤 return'x' 는 문자열). 줄 안에서 안 닫히면 문자열이 아니었던 것으로 본다
            j = i + 1
            while j < n and src[j] != c and src[j] != "\n":
                j += 2 if src[j] == "\\" else 1
            if j < n and src[j] == c:
                blank(t2, i + 1, j)
                i = j + 1
            else:
                i += 1
        elif c == "`":
            i = template(i + 1)
        else:
            if stack:
                if c == "{":
                    stack[-1] += 1
                elif c == "}":
                    if stack[-1] == 0:
                        stack.pop()
                        i = template(i + 1)
                        continue
                    stack[-1] -= 1
            i += 1
    return "".join(t1), "".join(t2)


def match_close(t, i):
    """t[i]가 여는 괄호일 때 짝 닫는 괄호 다음 자리. 없으면 len(t)."""
    want = [CLOSE[t[i]]]
    j = i + 1
    while j < len(t) and want:
        c = t[j]
        if c in CLOSE:
            want.append(CLOSE[c])
        elif c in ")]}":
            if c == want[-1]:
                want.pop()
        j += 1
    return j


def skip_angle(t, j):
    """t[j]가 `<`일 때 짝 `>` 다음 자리(`=>`의 `>`는 세지 않는다). 없으면 len(t)."""
    depth = 0
    n = len(t)
    while j < n:
        if t[j] == "<":
            depth += 1
        elif t[j] == ">" and t[j - 1] != "=":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return n


def body_brace(t, j):
    """매개변수 괄호 짝 다음 자리 j 에서 function 본문 `{` 자리. `:` 반환 타입은 건너뛴다. 없으면 -1."""
    n = len(t)
    while j < n and t[j] in " \t\n":
        j += 1
    if j >= n or t[j] != ":":
        return t.find("{", j)
    j += 1
    expect = True  # 타입 조각을 기다린다
    while j < n:
        c = t[j]
        if c in " \t\n":
            j += 1
        elif c == "{" and not expect:
            return j
        elif c in "{([":
            j = match_close(t, j)
            expect = False
        elif c == "<":
            j = skip_angle(t, j)
            expect = False
        elif c in "|&":
            expect = True
            j += 1
        elif t.startswith("=>", j):
            expect = True
            j += 2
        else:
            expect = False
            j += 1
    return -1


def stmt_end(t, i):
    """깊이 0의 `;` 또는 다음 최상위 문장 줄 앞까지."""
    depth = 0
    j = i
    n = len(t)
    while j < n:
        c = t[j]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth = max(0, depth - 1)
        elif depth == 0 and c == ";":
            return j + 1
        elif depth == 0 and c == "\n" and TOP_KW.match(t, j + 1):
            return j
        j += 1
    return n


def depths(t):
    out = [0] * (len(t) + 1)
    d = 0
    for k, c in enumerate(t):
        out[k] = d
        if c in "([{":
            d += 1
        elif c in ")]}":
            d = max(0, d - 1)
    out[len(t)] = d
    return out


IMPORT_RE = re.compile(r"(?m)^[ \t]*import\s+(type\s+)?([\w$\s{},*]*?)\s*from\s*(['\"])([^'\"\n]+)\3[ \t]*;?")
SIDE_IMPORT_RE = re.compile(r"(?m)^[ \t]*import\s*(['\"])[^'\"\n]+\1[ \t]*;?")
EXPORT_FROM_RE = re.compile(
    r"(?m)^[ \t]*export\s+(type\s+)?(\*\s+as\s+[\w$]+|\*|\{[^}]*\})\s*from\s*(['\"])([^'\"\n]+)\3[ \t]*;?")
EXPORT_LIST_RE = re.compile(r"(?m)^[ \t]*export\s+(type\s+)?\{([^}]*)\}[ \t]*;?")
DEF_RE = re.compile(
    r"(?m)^[ \t]*(?P<exp>export\s+)?(?P<dft>default\s+)?"
    r"(?:(?:async\s+)?function\b\s*\*?\s*(?P<fn>[\w$]+)?"
    r"|(?:abstract\s+)?class\b\s*(?P<cls>[\w$]+)?"
    r"|(?:const|let|var)\s+(?P<var>[\w$]+)"
    r"|(?P<expr>))")
LAYOUT_RE = re.compile(r"(?m)^[ \t]*[\w$]+\.getLayout\s*=")


def specs(body):
    """`{ A, B as C, default as D, type E }` 안쪽 → [(가져온 이름, 이 파일 이름)]."""
    out = []
    for part in body.split(","):
        part = part.strip()
        if not part or part.startswith("type "):
            continue
        m = re.match(r"([\w$]+)(?:\s+as\s+([\w$]+))?$", part)
        if m:
            out.append((m.group(1), m.group(2) or m.group(1)))
    return out


class Mod:
    """파일 하나를 읽은 결과."""

    def __init__(self, rel, src):
        self.rel = rel
        t1, t2 = scan(src)
        self.t1, self.t2 = t1, t2
        self.imports = {}    # 이 파일 이름 → (가져온 곳, 가져온 이름)
        self.ns = {}         # NS → 가져온 곳
        self.reexp = {}      # 내보내는 이름 → (가져온 곳, 그쪽 이름)
        self.star = []       # export * from 가져온 곳
        self.exports = {}    # 내보내는 이름 → 이 파일 이름
        self.defs = {}       # 이름 → (시작, 끝)
        self.excluded = []   # 본문이 아닌 범위(가져오기 · 내보내기 문장)
        for m in IMPORT_RE.finditer(t1):
            self.excluded.append((m.start(), m.end()))
            if m.group(1):
                continue
            clause, src_ = m.group(2), m.group(4)
            brace = re.search(r"\{([^}]*)\}", clause)
            if brace:
                for a, b in specs(brace.group(1)):
                    self.imports[b] = (src_, a)
                clause = clause[:brace.start()] + clause[brace.end():]
            nsm = re.search(r"\*\s*as\s+([\w$]+)", clause)
            if nsm:
                self.ns[nsm.group(1)] = src_
                clause = clause[:nsm.start()] + clause[nsm.end():]
            dm = re.match(r"\s*([\w$]+)", clause)
            if dm:
                self.imports[dm.group(1)] = (src_, "default")
        for m in SIDE_IMPORT_RE.finditer(t1):
            self.excluded.append((m.start(), m.end()))
        for m in EXPORT_FROM_RE.finditer(t1):
            self.excluded.append((m.start(), m.end()))
            if m.group(1):
                continue
            what, src_ = m.group(2), m.group(4)
            if what == "*":
                self.star.append(src_)
            elif what.startswith("*"):
                self.reexp[what.split()[-1]] = (src_, "*")
            else:
                for a, b in specs(what[1:-1]):
                    self.reexp[b] = (src_, a)
        for m in EXPORT_LIST_RE.finditer(t1):
            if any(a <= m.start() < b for a, b in self.excluded):
                continue
            self.excluded.append((m.start(), m.end()))
            if not m.group(1):
                for a, b in specs(m.group(2)):
                    self.exports[b] = a
        dep = depths(t2)
        for m in DEF_RE.finditer(t2):
            if dep[m.start()] != 0 or any(a <= m.start() < b for a, b in self.excluded):
                continue
            exp, dft = bool(m.group("exp")), bool(m.group("dft"))
            if dft and not exp:
                continue
            if m.group("var"):
                name = m.group("var")
                end = stmt_end(t2, m.end())
            elif m.group("fn") is not None or "function" in m.group(0):
                name = m.group("fn") or "default"
                p = t2.find("(", m.end())
                q = body_brace(t2, match_close(t2, p)) if p >= 0 else t2.find("{", m.end())
                end = match_close(t2, q) if q >= 0 else stmt_end(t2, m.end())
            elif m.group("cls") is not None or "class" in m.group(0):
                name = m.group("cls") or "default"
                q = t2.find("{", m.end())
                end = match_close(t2, q) if q >= 0 else stmt_end(t2, m.end())
            elif dft:
                end = stmt_end(t2, m.end())
                alias = re.fullmatch(r"\s*([\w$]+)\s*;?\s*", t2[m.end():end])
                if alias:
                    self.exports["default"] = alias.group(1)
                    self.excluded.append((m.start(), end))
                    continue
                name = "default"
            else:
                continue
            self.defs.setdefault(name, (m.start(), end))
            if exp:
                self.exports["default" if dft else name] = name

    def body(self, start, end):
        t = list(self.t2[start:end])
        for a, b in self.excluded:
            for k in range(max(a, start), min(b, end)):
                if t[k - start] != "\n":
                    t[k - start] = " "
        return "".join(t)

    def line(self, pos):
        return self.t2.count("\n", 0, pos) + 1


def occurrences(text, base, ns):
    """본문의 이름 → [(이름, 자리, NS 또는 None)]. `.` 뒤 이름은 빼고 `NS.이름`만 남긴다."""
    out = []
    for m in NAME_RE.finditer(text):
        if m.start() > 0 and (text[m.start() - 1].isalnum() or text[m.start() - 1] in "_$"):
            continue
        k = m.start() - 1
        while k >= 0 and text[k] in " \t\n":
            k -= 1
        if k >= 0 and text[k] == "." and not text[max(0, k - 2):k + 1] == "...":
            j = k - 1
            while j >= 0 and text[j] in " \t\n":
                j -= 1
            s = j
            while s >= 0 and (text[s].isalnum() or text[s] in "_$"):
                s -= 1
            prev = text[s + 1:j + 1]
            if prev and prev in ns and (s < 0 or text[s] != "."):
                out.append((m.group(0), base + m.start(), prev))
            continue
        out.append((m.group(0), base + m.start(), None))
    return out


def call_arg(m, j, end):
    """이름 끝 자리 j 에서 `.메서드` · `<타입 인자>` 를 건너뛰고 `(` 이면 첫 인자의 첫 글자(주석만 지운 글 기준).
    부르는 꼴이 아니면 None. 빈 괄호는 빈 글자."""
    t = m.t2
    n = min(end, len(t))

    def ws(k):
        while k < n and t[k] in " \t\n":
            k += 1
        return k

    j = ws(j)
    if j < n and t[j] == ".":
        mm = NAME_RE.match(t, ws(j + 1))
        if not mm:
            return None
        j = ws(mm.end())
    if j < n and t[j] == "<":
        depth, k = 0, j
        while k < n and k - j < 300 and t[k] != ";":
            if t[k] == "<":
                depth += 1
            elif t[k] == ">" and t[k - 1] != "=":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        if depth != 0:
            return None
        j = ws(k + 1)
    if j >= n or t[j] != "(":
        return None
    k = ws(j + 1)
    if k >= n or t[k] == ")":
        return ""
    return m.t1[k]


class Repo:
    def __init__(self, root, skip, clients):
        self.root = root
        self.skip = set(skip)
        self.clients = {"axios", "ky"} | set(clients)
        self.mods = {}
        self.cfg = {}
        self.unresolved = set()
        self.kind_cache = {}

    def inside(self, path):
        return path == self.root or path.startswith(self.root + os.sep)

    def rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, "/")

    def load(self, real):
        if real not in self.mods:
            try:
                with open(real, encoding="utf-8", errors="replace") as f:
                    self.mods[real] = Mod(self.rel(real), f.read())
            except OSError:
                self.mods[real] = None
        return self.mods[real]

    def config(self, d):
        """가장 가까운 tsconfig/jsconfig → (baseUrl 폴더 또는 None, [(앞, 뒤, [대상 …])], 설정 폴더)."""
        if d in self.cfg:
            return self.cfg[d]
        res = None
        for name in CONFIGS:
            p = os.path.join(d, name)
            if os.path.isfile(p) and not os.path.islink(p):
                try:
                    with open(p, encoding="utf-8", errors="replace") as f:
                        t1, _ = scan(f.read())
                    data = json.loads(re.sub(r",(\s*[}\]])", r"\1", t1))
                    co = data.get("compilerOptions") or {}
                    base = co.get("baseUrl")
                    base_dir = os.path.normpath(os.path.join(d, base)) if isinstance(base, str) else None
                    rules = []
                    for k, v in (co.get("paths") or {}).items():
                        if k.count("*") > 1 or not isinstance(v, list):
                            continue
                        pre, _, post = k.partition("*")
                        rules.append((pre, post, "*" in k, [x for x in v if isinstance(x, str)]))
                    res = (base_dir, rules, d)
                except (OSError, ValueError, AttributeError):
                    res = (None, [], d)
                break
        if res is None:
            parent = os.path.dirname(d)
            res = self.config(parent) if d != self.root and self.inside(parent) else (None, [], d)
        self.cfg[d] = res
        return res

    def resolve_spec(self, mod_real, spec):
        """가져온 곳 → 실제 파일 경로 또는 None. 레포 밖이면 unresolved에 적는다."""
        here = os.path.dirname(mod_real)
        if spec.startswith("/"):
            self.unresolved.add(f"{self.mods[mod_real].rel}: (절대 경로)")
            return None
        if spec.startswith("."):
            bases = [os.path.normpath(os.path.join(here, spec))]
        else:
            base_dir, rules, cdir = self.config(here)
            bases = []
            root_of_paths = base_dir or cdir
            for pre, post, star, targets in rules:
                if star and spec.startswith(pre) and spec.endswith(post) and len(spec) >= len(pre) + len(post):
                    mid = spec[len(pre):len(spec) - len(post)]
                    bases += [os.path.normpath(os.path.join(root_of_paths, t.replace("*", mid, 1))) for t in targets]
                elif not star and spec == pre:
                    bases += [os.path.normpath(os.path.join(root_of_paths, t)) for t in targets]
            if not bases and base_dir:
                bases = [os.path.normpath(os.path.join(base_dir, spec))]
            if not bases:
                return None
        for b in bases:
            if not self.inside(b):
                self.unresolved.add(f"{self.mods[mod_real].rel}: {spec}")
                return None
            cands = [b] + [b + e for e in EXTS] + [os.path.join(b, "index" + e) for e in EXTS]
            for c in cands:
                if not c.endswith(EXTS) or os.path.basename(c).startswith(".env"):
                    continue
                if os.path.lexists(c):
                    real = os.path.realpath(c)
                    if not self.inside(real):
                        self.unresolved.add(f"{self.mods[mod_real].rel}: {spec}")
                        return None
                    if os.path.isfile(real):
                        return real
        if spec.startswith("."):
            self.unresolved.add(f"{self.mods[mod_real].rel}: {spec}")
        return None

    def export_target(self, real, name, seen=None):
        """파일 real 이 내보내는 name → (파일, 이 파일 이름) 또는 None."""
        seen = seen if seen is not None else set()
        if (real, name) in seen:
            return None
        seen.add((real, name))
        m = self.load(real)
        if m is None:
            return None
        if name in m.exports:
            return self.local_target(real, m.exports[name], seen)
        if name in m.reexp:
            src_, other = m.reexp[name]
            t = self.resolve_spec(real, src_)
            return self.export_target(t, other, seen) if t and other != "*" else None
        if name in m.defs:
            return (real, name)
        for src_ in m.star:
            t = self.resolve_spec(real, src_)
            if t:
                r = self.export_target(t, name, seen)
                if r:
                    return r
        return None

    def local_target(self, real, name, seen=None):
        m = self.load(real)
        if m is None:
            return None
        if name in m.defs:
            return (real, name)
        if name in m.imports:
            src_, other = m.imports[name]
            t = self.resolve_spec(real, src_)
            return self.export_target(t, other, seen) if t else None
        return None

    def target(self, real, name, ns):
        if ns:
            t = self.resolve_spec(real, self.mods[real].ns[ns])
            return self.export_target(t, name) if t else None
        return self.local_target(real, name)

    def def_occ(self, key):
        real, name = key
        m = self.mods[real]
        a, b = m.defs[name]
        return m, occurrences(m.body(a, b), a, m.ns)

    def kind(self, key):
        """정의 → 'client' · 'api' · 'other'.

        요청 클라이언트 호출(fetch · axios · --client 이름 · 판정이 client 인 정의를 `이름(` · `이름.메서드(`로 부름,
        사이에 타입 인자 `<…>` 가능) 중 첫 인자가 글자 문자열인 것이 하나라도 있으면 api.
        호출은 있는데 첫 인자가 모두 글자가 아니면 client(감싸기). 호출이 없으면 other.
        """
        if key in self.kind_cache:
            return self.kind_cache[key]
        self.kind_cache[key] = "other"
        real, name = key
        m = self.mods[real]
        a, b = m.defs[name]
        res = "other"
        for nm, pos, ns in occurrences(m.body(a, b), a, m.ns):
            if nm == name and ns is None:
                continue
            if ns is None and (nm == "fetch" or nm in self.clients):
                is_client = True
            else:
                t = self.target(real, nm, ns)
                is_client = bool(t) and t != key and self.kind(t) == "client"
            if not is_client:
                continue
            arg = call_arg(m, pos + len(nm), b)
            if arg is None:
                continue
            if arg and arg in "'\"`":
                res = "api"
                break
            res = "client"
        self.kind_cache[key] = res
        return res

    def page(self, real):
        m = self.load(real)
        t = m.t2
        for lm in LAYOUT_RE.finditer(t):
            m.excluded.append((lm.start(), stmt_end(t, lm.end())))
        apis = {}
        seen = set()

        def walk(mod_real, occ, in_api):
            # API 함수 본문도 따라가 그 안의 다른 API를 잡는다. API 함수 안에서는 감싸기(client)로 들어가지 않는다
            mod = self.mods[mod_real]
            for nm, pos, ns in occ:
                if nm in self.skip:
                    continue
                tg = self.target(mod_real, nm, ns)
                if not tg or tg in seen or tg[1] in self.skip:
                    continue
                k = self.kind(tg)
                if in_api and k == "client":
                    continue
                if k == "api" and tg not in apis:
                    apis[tg] = f"{mod.rel}:{mod.line(pos)}"
                seen.add(tg)
                _, sub = self.def_occ(tg)
                walk(tg[0], sub, in_api or k == "api")

        walk(real, occurrences(m.body(0, len(t)), 0, m.ns), False)
        return apis


def main(argv):
    args, skip, clients = [], [], []
    i = 0
    while i < len(argv):
        if argv[i] in ("--skip", "--client"):
            if i + 1 >= len(argv):
                print(f"{argv[i]} 뒤에 이름이 없다", file=sys.stderr)
                return 2
            (skip if argv[i] == "--skip" else clients).append(argv[i + 1])
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if len(args) < 2:
        print("사용법: page_api.py <레포 루트> <페이지 파일 …> [--skip 이름]… [--client 이름]…", file=sys.stderr)
        return 2
    if not os.path.isdir(args[0]):
        print("레포 루트가 폴더가 아니다", file=sys.stderr)
        return 2
    repo = Repo(os.path.realpath(args[0]), skip, clients)
    pages = []
    for p in args[1:]:
        full = os.path.realpath(p if os.path.isabs(p) else os.path.join(repo.root, p))
        if not repo.inside(full) or not os.path.isfile(full) or not full.endswith(EXTS):
            print(f"페이지 파일이 없거나 레포 밖이다: {p if not os.path.isabs(p) else os.path.basename(p)}",
                  file=sys.stderr)
            return 2
        if full not in pages:
            pages.append(full)

    found = {p: repo.page(p) for p in pages}
    count = {}
    for apis in found.values():
        for k in apis:
            count[k] = count.get(k, 0) + 1
    n = len(pages)
    common = {k for k, c in count.items() if c >= 2 and c * 10 >= n * 8}

    out_pages = []
    for p in pages:
        mine = {k: v for k, v in found[p].items() if k not in common}
        related = []
        for q in pages:
            if q == p:
                continue
            shared = [k for k in mine if k in found[q]]
            if shared:
                related.append((-len(shared), repo.rel(q), sorted(k[1] for k in shared)))
        related.sort()
        out_pages.append({
            "page": repo.rel(p),
            "apis": [{"name": k[1], "def": repo.rel(k[0]), "line": v} for k, v in mine.items()],
            "related": [{"page": r[1], "apis": r[2]} for r in related],
        })
    out = {
        "pages": out_pages,
        "common": [{"name": k[1], "def": repo.rel(k[0]), "pages": count[k]}
                   for k in sorted(common, key=lambda k: (-count[k], k[1], repo.rel(k[0])))],
        "unresolved": sorted(repo.unresolved),
    }
    sys.stdout.write(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
