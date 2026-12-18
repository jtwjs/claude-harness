"""내보내기 전 식별자 검사 본체(ADR-061). identifier-check.sh 가 부른다.

입력: 표준 입력 훅 JSON {"tool_input": {"command": ...}, "cwd": ...}, argv[1] = 목록 파일 경로.
출력: 걸리면 stderr 알림 · stdout 걸린 개수 · 종료 2. 통과면 종료 0, 출력 없음.
목록 파일은 한 줄에 정규식 하나다. 알림에는 낱말 원문을 쓰지 않는다(자리와 「목록 N째 줄」 · 「홈 경로」만). 표준 라이브러리만 쓴다.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import unicodedata
import warnings

MAX_SHOWN = 20
HOME_TAIL_OK = re.compile(r"[A-Za-z0-9._-]")  # 홈 경로 바로 뒤가 이 글자면 다른 경로다
ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PREFIX_WORDS = {"command", "exec", "time", "nohup"}
COMMIT_MARK = "\x01IDC "
MSG_END = "\x01IDCEND"
HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


class ListUnreadable(Exception):
    pass


class BadPattern(Exception):
    def __init__(self, lineno):
        super().__init__(lineno)
        self.lineno = lineno


# grep -E(ERE)에만 있는 꼴 → Python re. 옮기지 않으면 오류 없이 다른 뜻이 되어 조용히 놓친다(fac 리뷰 1~3회차).
# 괄호 식은 통째로 읽는다: 글자 바꾸기로는 괄호 안팎을 몰라 뜻이 바뀐다. 못 옮기는 괄호 식은 re.error 로 멈춘다
ERE_CLASSES = {  # 괄호 식에 클래스 하나만 있을 때 → (Python 괄호 식, 부정 Python 괄호 식)
    "alpha": (r"[^\W\d_]", r"[\W\d_]"), "alnum": (r"[^\W_]", r"[\W_]"), "digit": (r"[0-9]", r"[^0-9]"),
    "space": (r"[\s]", r"[^\s]"), "upper": (r"[A-Z]", r"[^A-Z]"), "lower": (r"[a-z]", r"[^a-z]"),
    "xdigit": (r"[0-9A-Fa-f]", r"[^0-9A-Fa-f]"), "punct": (r"[!-/:-@\[-`{-~]", r"[^!-/:-@\[-`{-~]"),
}
ERE_SINGLE = re.compile(r"\[(\^?)\[:([a-z]+):\]\]")


def _ere_bracket(pat, i):
    """pat[i] == "[" → (Python 괄호 식, 다음 위치). POSIX 꼴이 클래스 하나뿐이 아니면 re.error."""
    m = ERE_SINGLE.match(pat, i)
    if m:
        if m.group(2) not in ERE_CLASSES:
            raise re.error("unknown POSIX class")
        return ERE_CLASSES[m.group(2)][1 if m.group(1) else 0], m.end()
    j = i + 1
    neg = j < len(pat) and pat[j] == "^"
    if neg:
        j += 1
    body = []
    first = True
    while j < len(pat):
        c = pat[j]
        if c == "]" and not first:
            return "[" + ("^" if neg else "") + "".join(body) + "]", j + 1
        if c == "[" and j + 1 < len(pat) and pat[j + 1] in ":=.":
            raise re.error("POSIX bracket mixed with other items")
        body.append("\\" + c if c in "\\[]" else c)  # ERE 괄호 안 역슬래시 · [ · 첫 ] 는 글자다
        first = False
        j += 1
    raise re.error("unclosed bracket")


def ere_to_py(pat):
    out, i, n = [], 0, len(pat)
    while i < n:
        c = pat[i]
        if c == "\\" and i + 1 < n:
            out.append(r"\b" if pat[i + 1] in "<>" else pat[i:i + 2])
            i += 2
        elif c == "[":
            py, i = _ere_bracket(pat, i)
            out.append(py)
        else:
            out.append(c)
            i += 1
    return "".join(out)


def read_words(path):
    """목록 파일 → [(실제 줄 번호, 컴파일한 정규식)]. 한 줄에 정규식 하나(dotfiles sync 의 company-patterns 와 같은 꼴).
    빈 줄 · # 줄은 뺀다. 대소문자는 가리지 않는다(덜 막는 쪽보다 더 막는 쪽으로 틀린다). 문법이 틀린 줄은 BadPattern."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise ListUnreadable() from e
    words = []
    for i, line in enumerate(text.splitlines(), 1):
        w = line.strip()
        if w and not w.startswith("#"):
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("error")  # 남은 「[[:」 등은 FutureWarning 뿐이고 뜻이 달라진다 — 멈춘다
                    words.append((i, re.compile(ere_to_py(unicodedata.normalize("NFC", w)), re.IGNORECASE)))
            except (re.error, FutureWarning) as e:
                raise BadPattern(i) from e
    return words


class Checker:
    def __init__(self, words, home):
        self.words = words
        home = unicodedata.normalize("NFC", home or "").rstrip("/")
        self.home = home  # 비었으면(원래 비었거나 "/") 홈 경로는 보지 않는다
        self.hits = []  # (자리 글, 종류 글)
        self.commit_then_push = False  # 한 명령 안에서 커밋을 만든 뒤 push 한다(ADR-061 결정 10)

    def check(self, place, text):
        text_n = unicodedata.normalize("NFC", text)
        for n, w in self.words:
            if w.search(text_n):
                self.hits.append((place, f"목록 {n}째 줄"))
        if self.home and self.has_home(unicodedata.normalize("NFC", text)):
            self.hits.append((place, "홈 경로"))

    def redact(self, text):
        """알림에 쓸 자리 글(파일 경로)에서 목록 낱말 · 홈 경로 구간을 「…」로 가린다(리뷰 반영, ADR-061 결정 7)."""
        text = unicodedata.normalize("NFC", text)
        if self.home:
            text = text.replace(self.home, "…")
        cover = [False] * len(text)
        for _, w in self.words:
            for m in w.finditer(text):
                for k in range(m.start(), m.end()):
                    cover[k] = True
        out, prev = [], False
        for ch, hid in zip(text, cover):
            if hid:
                if not prev:
                    out.append("…")
            else:
                out.append(ch)
            prev = hid
        return "".join(out)

    def has_home(self, text):
        start = 0
        while True:
            i = text.find(self.home, start)
            if i < 0:
                return False
            j = i + len(self.home)
            if j >= len(text) or not HOME_TAIL_OK.match(text[j]):
                return True
            start = i + 1


# ── 명령 고르기 ──

HEREDOC_WORD = re.compile(r"[^\s;&|<>()]+")


def _heredoc_delim(cmd, i):
    """cmd[i:] 가 「<<」 뒤일 때 → (끝 표시 낱말, 탭 떼기 여부, 다음 위치). 아니면 None."""
    n = len(cmd)
    if i < n and cmd[i] == "<":  # <<< 는 here-string
        return None
    dash = i < n and cmd[i] == "-"
    if dash:
        i += 1
    while i < n and cmd[i] in " \t":
        i += 1
    if i < n and cmd[i] in ("'", '"'):
        q = cmd[i]
        e = cmd.find(q, i + 1)
        if e < 0:
            return None
        return cmd[i + 1:e], dash, e + 1
    m = HEREDOC_WORD.match(cmd, i)
    if not m:
        return None
    return m.group(0).replace("\\", ""), dash, m.end()


def mask_quotes(cmd):
    """따옴표 · $(…) · heredoc 본문 안 글자와 역슬래시로 막은 글자를 Q 로 바꾼 같은 길이 글.
    가장 바깥 따옴표 · $( · ) 글자 자체는 둔다. "$(cat <<'EOF' … EOF)" 안의 따옴표를 바깥 따옴표가
    닫힌 것으로 읽지 않게 겹침을 쌓아 센다(리뷰 반영, ADR-061 결정 5).
    닫는 「))」를 끝까지 못 찾은 산술 칸은 그 자리를 산술로 보지 않고 처음부터 다시 읽는다 —
    가림은 덜 가리는 쪽으로 틀린다(리뷰 반영 3회차, ADR-061 결정 11)."""
    no_arith = set()
    while True:
        out, unclosed = _mask(cmd, no_arith)
        if unclosed is None:
            return out
        no_arith.add(unclosed)


def heredoc_spans(cmd):
    """heredoc 본문 구간 [시작, 끝) 목록(ADR-069 결정 4). 끝 표시 줄은 넣지 않는다.
    읽기 규칙은 mask_quotes 와 같다 — 끝 표시를 끝까지 못 찾은 heredoc 은 구간을 내지 않는다."""
    no_arith = set()
    while True:
        spans = []
        _, unclosed = _mask(cmd, no_arith, spans)
        if unclosed is None:
            return spans
        no_arith.add(unclosed)


def _mask(cmd, no_arith, spans=None):
    """mask_quotes 한 번 읽기 → (가린 글, 닫히지 않은 가장 앞 산술 칸의 연 자리 또는 None).
    spans 목록을 넘기면 끝 표시를 찾은 heredoc 본문 구간을 더한다(가린 글은 바뀌지 않는다)."""
    n = len(cmd)
    out = list(cmd)
    stack = []  # "sq" · "dq" · "sub" · "arith" · "apar"
    arith_starts = []  # 쌓인 산술 칸의 연 자리
    pending = []  # 이 줄이 끝나면 읽을 heredoc 끝 표시
    i = 0

    while i < n:
        c = cmd[i]
        top = stack[-1] if stack else None
        if top == "sq":
            if c == "'":
                stack.pop()
                if stack:
                    out[i] = "Q"
            else:
                out[i] = "Q"
            i += 1
            continue
        if top in ("arith", "apar"):  # ((…)) · $((…)) 산술 안 — 「<<」는 shift 라 heredoc 으로 읽지 않는다
            if c == "(":
                out[i] = "Q"
                stack.append("apar")
                i += 1
            elif c == ")" and top == "apar":
                stack.pop()
                out[i] = "Q"
                i += 1
            elif c == ")" and i + 1 < n and cmd[i + 1] == ")":
                stack.pop()
                arith_starts.pop()
                if stack:
                    out[i] = out[i + 1] = "Q"
                i += 2
            else:
                out[i] = "Q"
                i += 1
            continue
        if c == "\\" and i + 1 < n:
            out[i] = "Q"
            out[i + 1] = "Q"  # 줄 이음 줄바꿈도 가려 조각을 나누지 않는다
            i += 2
            continue
        if top == "dq":
            if c == '"':
                stack.pop()
                if stack:
                    out[i] = "Q"
            elif cmd.startswith("$((", i) and i not in no_arith:
                out[i] = out[i + 1] = out[i + 2] = "Q"
                stack.append("arith")
                arith_starts.append(i)
                i += 3
                continue
            elif c == "$" and i + 1 < n and cmd[i + 1] == "(":
                out[i] = out[i + 1] = "Q"
                stack.append("sub")
                i += 2
                continue
            else:
                out[i] = "Q"
            i += 1
            continue
        # 따옴표 밖(맨 위 또는 $(…) 안)
        inside = bool(stack)
        if c == "\n" and pending:
            # 가림은 덜 가리는 쪽으로 틀린다(ADR-061 결정 3) — 끝 표시를 끝까지 못 찾으면 본문을 가리지 않는다
            saved = out[:]
            if inside:
                out[i] = "Q"
            j = i + 1
            found = True
            batch = []
            for delim, dash, in_sub in pending:
                found = False
                body_start = j
                while j < n:
                    e = cmd.find("\n", j)
                    if e < 0:
                        e = n
                    line = cmd[j:e]
                    body = line.lstrip("\t") if dash else line
                    lead = len(line) - len(body)
                    if body == delim:
                        stop = e
                    elif in_sub and body.startswith(delim + ")"):  # $(…) 안에서는 「EOF)」도 끝(bash 동작)
                        stop = j + lead + len(delim)
                    else:
                        stop = None
                    for k in range(j, e if stop is None else stop):
                        out[k] = "Q"
                    if stop is not None:
                        batch.append((body_start, j))
                        j = stop
                        found = True
                        break
                    if e < n:
                        out[e] = "Q"
                    j = e + 1
                if not found:
                    break
            pending = []
            if found and spans is not None:
                spans.extend(batch)
            if not found:
                out = saved
                if inside:
                    out[i] = "Q"
                i += 1
                continue
            i = j
            continue
        if c == "<" and i + 1 < n and cmd[i + 1] == "<":
            d = _heredoc_delim(cmd, i + 2)
            if d is not None:
                delim, dash, end = d
                pending.append((delim, dash, top == "sub"))
                if inside:
                    for k in range(i, end):
                        out[k] = "Q"
                i = end
                continue
        if (cmd.startswith("$((", i) or cmd.startswith("((", i)) and i not in no_arith:
            w = 3 if c == "$" else 2
            if inside:
                for k in range(i, i + w):
                    out[k] = "Q"
            stack.append("arith")
            arith_starts.append(i)
            i += w
            continue
        if c == "$" and i + 1 < n and cmd[i + 1] == "(":
            if inside:
                out[i] = out[i + 1] = "Q"
            stack.append("sub")
            i += 2
            continue
        if inside and c == "(":
            out[i] = "Q"
            stack.append("sub")
            i += 1
            continue
        if inside and c == ")":
            stack.pop()
            if stack:
                out[i] = "Q"
            i += 1
            continue
        if c in ("'", '"'):
            if inside:
                out[i] = "Q"
            stack.append("sq" if c == "'" else "dq")
            i += 1
            continue
        if inside:
            out[i] = "Q"
        i += 1
    return "".join(out), (arith_starts[0] if arith_starts else None)


# 리다이렉트 안의 「&」(2>&1 · <&3 · &> · &>>)는 구분자가 아니다(ADR-069 결정 1)
SEG_SPLIT = re.compile(r"&&|\|\||[;|\n]|(?<![<>])&(?!>)")


def segments(cmd):
    """&& · || · ; · | · & · 줄바꿈으로 나눈 (원래 조각, 가린 조각) 목록. 따옴표 안에서는 나누지 않는다."""
    masked = mask_quotes(cmd)
    segs, start = [], 0
    for m in SEG_SPLIT.finditer(masked):
        segs.append((cmd[start:m.start()], masked[start:m.start()]))
        start = m.end()
    segs.append((cmd[start:], masked[start:]))
    return [(o, m) for o, m in segs if m.strip()]


REDIR_OP = re.compile(r"&>>|&>|>>|>\||<>|>&|<&|>|<")
REDIR_DUP = re.compile(r"\d+|-")


def strip_redirects(orig, masked):
    """같은 길이 (원래 조각, 가린 조각) → 리다이렉트 구간을 같은 길이 공백으로 바꾼 원래 조각.
    리다이렉트는 가린 조각에서 찾는다(따옴표 안 「>」는 Q 라 찾지 않는다). 「<<」 · 「<<<」는 리다이렉트가 아니다.
    앞 숫자(2>)는 낱말 처음일 때만 리다이렉트 숫자다(ADR-069 결정 1)."""
    out = list(orig)
    n = len(masked)
    i = 0
    while i < n:
        if masked.startswith("<<", i):
            while i < n and masked[i] == "<":
                i += 1
            continue
        m = REDIR_OP.match(masked, i)
        if not m:
            i += 1
            continue
        s, e = m.start(), m.end()
        k = s
        while k > 0 and masked[k - 1].isdigit():
            k -= 1
        if k < s and (k == 0 or masked[k - 1].isspace()):
            s = k
        d = REDIR_DUP.match(masked, e) if m.group(0) in (">&", "<&") else None
        if d:
            e = d.end()
        else:
            while e < n and masked[e] in " \t":
                e += 1
            w = HEREDOC_WORD.match(masked, e)
            if w:
                e = w.end()
        for j in range(s, e):
            if out[j] != "\n":
                out[j] = " "
        i = e
    return "".join(out)


def words_of(seg):
    try:
        return shlex.split(seg, comments=False, posix=True)
    except ValueError:
        return [t.strip("'\"") for t in seg.split()]


def strip_prefix(toks):
    i = 0
    while i < len(toks) and (ENV_ASSIGN.match(toks[i]) or toks[i] in PREFIX_WORDS):
        i += 1
    toks = toks[i:]
    if toks and toks[0].startswith(("(", "{")):
        toks = [toks[0].lstrip("({")] + toks[1:]
        if not toks[0]:
            toks = toks[1:]
    return toks


def git_sub(toks):
    """git 토큰 → (-C 폴더 또는 None, 하위 명령 위치). git 이 아니면 None."""
    if not toks or toks[0] != "git":
        return None
    i, cdir = 1, None
    while i < len(toks) and toks[i].startswith("-"):
        if toks[i] in ("-C", "-c") and i + 1 < len(toks):
            if toks[i] == "-C":
                cdir = toks[i + 1] if cdir is None else os.path.join(cdir, toks[i + 1])
            i += 2
        else:
            i += 1
    return cdir, i


def resolve(base, d):
    d = os.path.expanduser(d)
    return os.path.normpath(os.path.join(base, d))


# ── push ──

GH_OBJECTS = {"pr", "issue"}
GH_ACTIONS = {"create", "edit", "comment"}
COMMIT_SUBS = {"commit", "merge", "cherry-pick", "revert", "am", "rebase", "pull"}  # 새 커밋을 만드는 git 하위 명령
# 값 글자를 지울 옵션: 경로 · 레포 이름은 내보내지 않는다. 앞은 줄 처음 · 공백 · 구분 기호, 값은 따옴표로 싼 것 포함
VALUE_OPT = re.compile(
    r"((?:^|(?<=[\s;&|(]))(?:--body-file|-F|-C|-R|--repo|cd)(?:=|[ \t]+))"
    r"('[^']*'|\"(?:[^\"\\]|\\.)*\"|[^\s;&|)]+)",
    re.M,
)

PUSH_VALUE_OPTS ={"-o", "--push-option", "--repo", "--receive-pack", "--exec"}


def push_targets(args):
    """push 인자 → rev-list 대상 목록. 검사할 것이 없으면 [].
    --tags 가 있으면 대상에 --tags 를 더한다 — 태그가 가리키는 안 올라간 커밋도 나간다(리뷰 반영, ADR-061 결정 4)."""
    pos, all_br, tags = [], False, False
    i = 0
    while i < len(args):
        a = args[i]
        if a in PUSH_VALUE_OPTS:
            i += 2
            continue
        if a in ("--all", "--mirror", "--branches"):
            all_br = True
        elif a == "--tags":
            tags = True
        elif not a.startswith("-"):
            pos.append(a)
        i += 1
    extra = ["--tags"] if tags else []
    if all_br:
        return ["--branches"] + extra
    refspecs = pos[1:]
    if not refspecs:
        return extra if tags else ["HEAD"]
    out = []
    for r in refspecs:
        src = r.lstrip("+").split(":", 1)[0]
        if src:
            out.append(src)
    return out + extra


def run_git(repo, args):
    return subprocess.run(["git", "-C", repo] + args, capture_output=True)


def check_push(chk, repo, targets):
    if not targets:
        return
    if run_git(repo, ["rev-parse", "--git-dir"]).returncode != 0:
        return  # 레포가 아니면 push 도 실패한다 — 내보낼 것이 없다
    p = run_git(repo, [
        "-c", "core.quotePath=false", "log", "--no-renames", "--no-color", "--no-ext-diff",
        "--src-prefix=a/", "--dst-prefix=b/", "-p",
        f"--format={COMMIT_MARK}%H%n%B%n{MSG_END}",
    ] + targets + ["--not", "--remotes", "--"])
    if p.returncode != 0:
        raise RuntimeError("git log 실패")
    scan_log(chk, p.stdout.decode("utf-8", errors="replace"))


def unquote_path(s):
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s


def scan_log(chk, text):
    sha = None
    in_msg = False
    new_file = False
    path = None
    old_left = new_left = 0
    lineno = 0
    for line in text.split("\n"):
        if line.startswith(COMMIT_MARK):
            sha = line[len(COMMIT_MARK):].strip()[:7]
            in_msg, path, old_left, new_left = True, None, 0, 0
            continue
        if in_msg:
            if line == MSG_END:
                in_msg = False
            else:
                chk.check(f"{sha} 커밋 메시지", line)
            continue
        if old_left > 0 or new_left > 0:  # hunk 안 — 줄 수로 세서 「+++」로 시작하는 더한 줄도 놓치지 않는다
            if line.startswith("\\"):
                continue
            tag, body = line[:1], line[1:]
            if tag == "+":
                if path is not None:
                    chk.check(f"{sha} {chk.redact(path)}:{lineno}", body)
                lineno += 1
                new_left -= 1
            elif tag == "-":
                old_left -= 1
            else:
                lineno += 1
                old_left -= 1
                new_left -= 1
            continue
        if line.startswith("diff --git "):
            new_file, path = False, None
        elif line.startswith("--- "):
            new_file = line == "--- /dev/null"
        elif line.startswith("+++ "):
            rest = unquote_path(line[4:])
            if rest == "/dev/null":
                path = None
            else:
                path = rest[2:] if rest.startswith("b/") else rest
                if new_file:
                    chk.check(f"{sha} {chk.redact(path)} (파일 경로)", path)
        else:
            m = HUNK.match(line)
            if m:
                old_left = int(m.group(1)) if m.group(1) is not None else 1
                lineno = int(m.group(2))
                new_left = int(m.group(3)) if m.group(3) is not None else 1


# ── 본체 ──

def is_gh_write(toks):
    return len(toks) >= 3 and toks[0] == "gh" and toks[1] in GH_OBJECTS and toks[2] in GH_ACTIONS


def body_files(toks):
    """gh 쓰기 토큰 → --body-file · -F 값 목록(「-」 표준 입력은 뺀다)."""
    out = []
    for i, t in enumerate(toks):
        if t in ("--body-file", "-F") and i + 1 < len(toks):
            v = toks[i + 1]
        elif t.startswith("--body-file="):
            v = t.split("=", 1)[1]
        else:
            continue
        if v and v != "-":
            out.append(v)
    return out


def check_gh_text(chk, cmd):
    """명령 글자 전체를 줄마다 본다. 내보내지 않는 경로 값(--body-file · -F · cd · -C · -R · --repo)은 지운다.
    옵션은 따옴표 밖에서만 찾는다(본문 안 「cd 낱말」 같은 글자를 지우지 않게). 값은 같은 길이 공백으로 바꿔
    줄바꿈 · 명령 줄 번호를 그대로 둔다."""
    chars = list(cmd)
    for m in VALUE_OPT.finditer(mask_quotes(cmd)):
        for i in range(m.start(2), m.end(2)):
            if chars[i] != "\n":
                chars[i] = " "
    text = "".join(chars)
    for n, line in enumerate(text.split("\n"), 1):
        chk.check(f"명령 {n}째 줄", line)


def check_body_file(chk, path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            body = f.read()
    except (OSError, UnicodeDecodeError):
        chk.hits.append(("본문 파일을 읽지 못했다", None))  # 내보낼 글을 못 본 채 통과시키지 않는다
        return
    for n, line in enumerate(body.split("\n"), 1):
        chk.check(f"본문 파일 {n}째 줄", line)


# 원문 낱말 나누기: 공백 · 셸 구분 글자로만 나눈다. 따옴표에 붙은 글자(「"git」)는 따로 선 낱말이 아니다
RAW_SPLIT = re.compile(r"[\s;&|()<>`]+")


def scan_command(chk, cmd, cwd):
    """명령을 조각으로 나눠 고른 출구를 검사한다. 가림이 어떤 꼴에서 틀려 출구를 못 골라도
    원문 낱말로 안전망 검사를 한다(ADR-061 결정 11). 안전망은 「나눠 부른다」 멈춤에는 쓰지 않는다."""
    picked_push, gh_write = scan_segments(chk, cmd, cwd)
    raw = set(RAW_SPLIT.split(cmd))
    if not picked_push and {"git", "push"} <= raw:
        check_push(chk, cwd, ["HEAD"])
    if gh_write:
        check_gh_text(chk, cmd)
    elif "gh" in raw and raw & GH_OBJECTS and raw & GH_ACTIONS:
        for n, line in enumerate(cmd.split("\n"), 1):  # 값 지우기 없이 원문 그대로
            chk.check(f"명령 {n}째 줄", line)


VAR_REF = re.compile(r"\$(?:\{([A-Za-z_][A-Za-z0-9_]*)\}|([A-Za-z_][A-Za-z0-9_]*))")
NAME_WORD = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)(?:=.*)?$")
# 뒤에 오는 이름에 값을 넣는 셸 낱말 — 글자 대입 말고도 값이 바뀌므로 그 이름은 풀지 않는다
NAME_SETTERS = re.compile(
    r"(?:^|(?<=[\s;&|(]))(?:for|select|read|local|declare|typeset|readonly|mapfile|readarray|getopts|let|unset)"
    r"(?=\s)([^;&|\n]*)"
)
PRINTF_V = re.compile(r"(?:^|(?<=[\s;&|(]))printf\s+-v\s*([A-Za-z_][A-Za-z0-9_]*)")  # 붙은 -vNAME 도(리뷰 e1b39f4-4)


VALUE_RUNNERS = {"eval", "source", "."}
# 원문 어디든 source · . 가 명령으로 쓰일 수 있는 꼴(then · builtin · 역슬래시 · 따옴표 뒤 포함, 리뷰 e1b39f4-4). 더 막는 쪽으로 틀린다
SOURCE_LIKE = re.compile(r"(?m)(?:^|(?<=[\s;&|(){}`\"'\\]))(?:source|\.)(?=[\s\"'])")


def unresolvable_names(cmd):
    """명령 원문 전체에서 글자 대입만으로 값을 정할 수 없는 이름 모음(ADR-069 결정 2)."""
    names = set()
    counts = {}
    for m in re.finditer(r"(?<![A-Za-z0-9_$])([A-Za-z_][A-Za-z0-9_]*)(?:\[[^\]]*\])?\+?=", cmd):  # += · 배열 원소도 센다(리뷰 76404f8-3)
        counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    names.update(n for n, k in counts.items() if k >= 2)
    for m in NAME_SETTERS.finditer(cmd):
        for w in m.group(1).split():
            if w.startswith("-"):
                continue
            nm = NAME_WORD.match(w)
            if nm:
                names.add(nm.group(1))
    names.update(m.group(1) for m in PRINTF_V.finditer(cmd))
    return names


def assign_segment(orig):
    """대입만 있는 조각(맨 앞 export 하나는 허용) → [(이름, 값)]. 아니면 None."""
    words = words_of(orig)
    if words and words[0] == "export":
        words = words[1:]
    if not words or not all(ENV_ASSIGN.match(w) for w in words):
        return None
    return [tuple(w.split("=", 1)) for w in words]


def expand_vars(value, table, bad):
    """값 안 $NAME · ${NAME} 을 표의 글자 값으로 바꾼다. 못 풀면 None."""
    miss = []

    def sub(m):
        name = m.group(1) or m.group(2)
        if name in bad or name not in table:
            miss.append(name)
            return ""
        return table[name]

    out = VAR_REF.sub(sub, value)
    if miss or "$" in out or "`" in out:
        return None
    return out


def scan_segments(chk, cmd, cwd):
    """조각마다 고른 출구를 검사한다 → (push 조각을 골랐나, gh 쓰기 조각을 골랐나)."""
    cur = cwd
    picked_push = False
    gh_write = False
    made_commit = False  # 앞 조각에 커밋을 만드는 git 명령이 있었나
    table = {}  # 같은 명령 앞 조각에서 글자 값으로 넣은 변수(ADR-069 결정 2). 훅 환경 변수로는 풀지 않는다
    bad = unresolvable_names(cmd)
    # eval · source · . 는 어떤 이름의 값이든 바꿀 수 있다 — 명령 자리에 있으면 표 전체를 풀지 않는다(리뷰 76404f8-3)
    no_table = (any((strip_prefix(m.split()) or [""])[0] in VALUE_RUNNERS for _, m in segments(cmd))
                or bool(SOURCE_LIKE.search(cmd)))
    for orig, masked in segments(cmd):
        pairs = assign_segment(orig)
        if pairs is not None:
            if "$" in orig or "`" in orig:
                bad.update(name for name, _ in pairs)
            else:
                table.update(pairs)
            continue
        mtoks = strip_prefix(masked.split())
        if not mtoks:
            continue
        toks = strip_prefix(words_of(orig))
        if mtoks[0] == "cd":
            if len(toks) >= 2 and "$" not in toks[1] and "`" not in toks[1]:  # 풀 수 없는 값이면 폴더를 바꾸지 않는다(결정 4)
                cur = resolve(cur, toks[1])
            continue
        if is_gh_write(mtoks):
            gh_write = True
            for p in body_files(toks):
                if "$" in p or "`" in p:
                    p = None if no_table else expand_vars(p, table, bad)
                    if p is None:  # 못 본 글을 내보내지 않는다. 알림에 이름 · 값 · 경로를 쓰지 않는다
                        chk.hits.append(("본문 파일 경로를 풀 수 없다 — 경로를 글자로 넘긴다", None))
                        continue
                check_body_file(chk, resolve(cur, p))
            continue
        g = git_sub(mtoks)
        if g is None:
            continue
        _, msub = g
        if msub >= len(mtoks):
            continue
        if mtoks[msub] in COMMIT_SUBS:
            made_commit = True
            continue
        if mtoks[msub] != "push":
            continue
        picked_push = True
        if made_commit:
            chk.commit_then_push = True  # 그 새 커밋은 명령이 돌기 전이라 아직 없다 — 아래 검사는 이미 있는 커밋만 본다
        ptoks = strip_prefix(words_of(strip_redirects(orig, masked)))  # 리다이렉트는 push 대상이 아니다(ADR-069 결정 1)
        tg = git_sub(ptoks)
        if tg is None:
            continue
        cdir, sub = tg
        repo = resolve(cur, cdir) if cdir else cur
        check_push(chk, repo, push_targets(ptoks[sub + 1:]))
    return picked_push, gh_write


def report(chk, list_path):
    hits = chk.hits
    if hits:
        lines = [f"🚫 차단됨: 내보낼 글에 개인 식별자가 있다(목록: {list_path})"]
    else:
        lines = ["🚫 차단됨: 한 명령 안에서 커밋을 만든 뒤 push한다"]
    if chk.commit_then_push:
        lines.append("- 같은 명령 안에서 push 앞에 만드는 커밋은 훅이 명령이 돌기 전에 불려 볼 수 없다. 커밋과 push를 나눠 부른다 — 나눠 부르면 push 때 그 커밋을 검사한다")
    for place, kind in hits[:MAX_SHOWN]:
        lines.append(f"- {place} — {kind}" if kind else f"- {place}")
    if len(hits) > MAX_SHOWN:
        lines.append(f"… 외 {len(hits) - MAX_SHOWN}개")
    if hits:
        lines.append("걸린 줄을 고친 뒤 다시 부른다. 오탐이면 우회하지 말고 사람에게 알린다 — 사람이 목록 파일을 고치거나 직접 push한다")
    sys.stderr.write("\n".join(lines) + "\n")
    print(f"{len(hits)}+split" if chk.commit_then_push else len(hits))


def main():
    list_path = sys.argv[1]
    try:
        words = read_words(list_path)
    except ListUnreadable:
        sys.stderr.write(f"🚫 차단됨: 목록 파일을 읽지 못했다({list_path})\n")
        return 2
    except BadPattern as e:  # 그 줄만 빼고 돌면 그 식별자는 조용히 안 걸린다 — 멈춘다. 줄 원문은 쓰지 않는다
        sys.stderr.write(f"🚫 차단됨: 목록 {e.lineno}째 줄 정규식 문법이 틀렸다({list_path})\n")
        return 2
    raw = sys.stdin.read()
    data = json.loads(raw) if raw.strip() else {}
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if not cmd.strip():
        return 0
    cwd = data.get("cwd") or ""
    if not os.path.isdir(cwd):
        cwd = os.getcwd()
    chk = Checker(words, os.environ.get("HOME", ""))
    scan_command(chk, cmd, cwd)
    if not chk.hits and not chk.commit_then_push:
        return 0
    report(chk, list_path)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:  # 사용자가 켠 검사라 조용히 통과시키지 않는다. 메시지 원문은 낱말을 담을 수 있어 종류만 쓴다
        sys.stderr.write(f"🚫 차단됨: identifier-check 오류({type(e).__name__}) — 오류면 우회하지 말고 사람에게 알린다\n")
        sys.exit(2)
