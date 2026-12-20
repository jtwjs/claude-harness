"""내보내기 전 식별자 검사 본체(ADR-061). identifier-check.sh 가 부른다.

입력: 표준 입력 훅 JSON {"tool_input": {"command": ...}, "cwd": ...}, argv[1] = 목록 파일 경로.
출력: 걸리면 stderr 알림 · stdout 걸린 개수 · 종료 2. 통과면 종료 0, 출력 없음.
argv[1] 이 --contract-unreadable 이면(경로 계약을 못 읽어 목록 자리를 모름) 내보내는 명령만 stderr 알림 · 종료 2,
아니면 종료 0(하네스 레포 ADR-071 결정 8).
argv[1] 이 --pre-push 이면(identifier-pre-push.sh 가 부른다, 하네스 레포 ADR-079) 명령 글자가 아니라 git 이 표준 입력으로 준 줄을 본다:
  --pre-push --list <목록> --home <홈> <원격 이름> <원격 URL>. stdout 걸린 개수는 걸렸을 때만 쓴다(오류로 막으면 없다).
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


class RedirectInPush(Exception):
    """push 인자에 리다이렉트가 남아 검사를 못 끝냈다. 막는 것은 다른 오류와 같고 알림만 다르다."""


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
    """목록 파일 → [(실제 줄 번호, 컴파일한 정규식)]. 한 줄에 정규식 하나. 목록 자리는 ~/.config/claude-harness/company-patterns(플러그인 paths.json local.*).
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


def _mask(cmd, no_arith):
    """mask_quotes 한 번 읽기 → (가린 글, 닫히지 않은 가장 앞 산술 칸의 연 자리 또는 None)."""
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
            for delim, dash, in_sub in pending:
                found = False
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
                        j = stop
                        found = True
                        break
                    if e < n:
                        out[e] = "Q"
                    j = e + 1
                if not found:
                    break
            pending = []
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


def segments(cmd):
    """&& · || · ; · | · & · 줄바꿈으로 나눈 (원래 조각, 가린 조각) 목록. 따옴표 안에서는 나누지 않는다."""
    masked = mask_quotes(cmd)
    segs, start = [], 0
    for m in re.finditer(r"&&|\|\||[;|&\n]", masked):
        segs.append((cmd[start:m.start()], masked[start:m.start()]))
        start = m.end()
    segs.append((cmd[start:], masked[start:]))
    return [(o, m) for o, m in segs if m.strip()]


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
    check_commits(chk, repo, targets + ["--not", "--remotes"])


def check_commits(chk, repo, revs):
    p = run_git(repo, [
        "-c", "core.quotePath=false", "log", "--no-renames", "--no-color", "--no-ext-diff",
        "--src-prefix=a/", "--dst-prefix=b/", "-p",
        f"--format={COMMIT_MARK}%H%n%B%n{MSG_END}",
    ] + revs + ["--"])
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


def raw_exits(cmd):
    """안전망: 원문 낱말로 본 출구 → (git push 낱말이 있나, gh PR/이슈 쓰기 낱말이 있나). 검사와 is_outgoing 이 같이 쓴다."""
    raw = set(RAW_SPLIT.split(cmd))
    return {"git", "push"} <= raw, bool("gh" in raw and raw & GH_OBJECTS and raw & GH_ACTIONS)


def scan_command(chk, cmd, cwd):
    """명령을 조각으로 나눠 고른 출구를 검사한다. 가림이 어떤 꼴에서 틀려 출구를 못 골라도
    원문 낱말로 안전망 검사를 한다(ADR-061 결정 11). 안전망은 「나눠 부른다」 멈춤에는 쓰지 않는다."""
    picked_push, gh_write = scan_segments(chk, cmd, cwd)
    raw_push, raw_gh = raw_exits(cmd)
    if not picked_push and raw_push:
        check_push(chk, cwd, ["HEAD"])
    if gh_write:
        check_gh_text(chk, cmd)
    elif raw_gh:
        for n, line in enumerate(cmd.split("\n"), 1):  # 값 지우기 없이 원문 그대로
            chk.check(f"명령 {n}째 줄", line)


def is_outgoing(cmd):
    """명령이 내보내는 명령(git push · gh PR/이슈 쓰기)인가. scan_command 가 출구를 고르는 판정 그대로(안전망 포함)."""
    for _, masked in segments(cmd):
        mtoks = strip_prefix(masked.split())
        if not mtoks:
            continue
        if is_gh_write(mtoks):
            return True
        g = git_sub(mtoks)
        if g is not None and g[1] < len(mtoks) and mtoks[g[1]] == "push":
            return True
    return any(raw_exits(cmd))


def scan_segments(chk, cmd, cwd):
    """조각마다 고른 출구를 검사한다 → (push 조각을 골랐나, gh 쓰기 조각을 골랐나)."""
    cur = cwd
    picked_push = False
    gh_write = False
    made_commit = False  # 앞 조각에 커밋을 만드는 git 명령이 있었나
    for orig, masked in segments(cmd):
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
        tg = git_sub(toks)
        if tg is None:
            continue
        cdir, sub = tg
        repo = resolve(cur, cdir) if cdir else cur
        try:
            check_push(chk, repo, push_targets(toks[sub + 1:]))
        except RuntimeError:
            # 앞 조각에서 이미 걸린 것이 있으면 「식별자가 걸려서 막은 것이 아니다」가 거짓이라 원래 알림을 쓴다
            if not chk.hits and any(c in t for t in mtoks[msub + 1:] for c in "<>"):
                raise RedirectInPush() from None
            raise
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


def _command():
    raw = sys.stdin.read()
    data = json.loads(raw) if raw.strip() else {}
    return (data.get("tool_input") or {}).get("command") or "", data


def main_contract_unreadable():
    cmd, _ = _command()
    if not cmd.strip() or not is_outgoing(cmd):
        return 0
    sys.stderr.write(
        "🚫 차단됨: 경로 계약 파일을 못 읽어 비공개 목록 자리를 모른다 — 내보낼 글을 검사하지 못한 채 내보내지 않는다\n"
        "플러그인을 다시 깔거나 CLAUDE_HARNESS_PATHS 를 고친 뒤 다시 부른다. 내보내지 않는 명령은 그대로 된다\n"
    )
    return 2


# ── pre-push(ADR-079) ── git 이 나가는 것을 알려 준다. 모르는 것은 모두 예외로 올려 막는다

SHA = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
PUSH_TAG = "🚫 [identifier-pre-push] 차단됨:"
FALSE_HIT = "오탐으로 보이면 우회하지 말고 사람에게 알린다 — 사람이 목록 파일을 고치거나 Claude 밖에서 새로 연 터미널에서 직접 push한다"


def git_out(args):
    """git 이 훅을 부른 자리와 환경(GIT_DIR 등)을 그대로 쓴다. 실패하면 예외."""
    p = run_git(".", args)
    if p.returncode != 0:
        raise RuntimeError(f"git {args[0]} 실패")
    return p.stdout.decode("utf-8", errors="replace")


def read_push_lines(raw):
    """git 이 준 줄 → [(로컬 sha, 원격 ref, 원격 sha)]. 로컬 ref 에는 공백이 들 수 있어 오른쪽부터 나눈다."""
    out = []
    for line in raw.decode("utf-8", errors="replace").split("\n"):
        if not line:
            continue
        parts = line.rsplit(" ", 3)
        if len(parts) != 4 or not SHA.fullmatch(parts[1]) or not parts[2].startswith("refs/") or not SHA.fullmatch(parts[3]):
            raise ValueError("pre-push 줄을 못 읽음")
        out.append(tuple(parts[1:]))
    return out


def tracking_exclude(name, url):
    """그 원격의 추적 브랜치를 빼는 인자. 추적 브랜치가 push 하는 곳의 것인지 확실하지 않으면 [] (더 많이 본다)."""
    p = run_git(".", ["remote", "get-url", "--", name])
    if p.returncode != 0 or p.stdout.decode("utf-8", errors="replace").rstrip("\n") != url:
        return []
    others = git_out(["remote"]).split("\n")
    # --remotes= 는 glob 이고 「/」도 넘는다 — 이름이 겹치는 다른 원격의 커밋까지 빼지 않는다
    if re.search(r"[*?\[\\]", name) or any(o.startswith(name + "/") for o in others):
        return []
    return [f"--remotes={name}"]


def check_tag_text(chk, sha, ref):
    """주석 달린 태그면 태그 글과 태그 안 이름을 보고 가리키는 것을 끝까지 따라간다 → 커밋 sha. 커밋이 아니면 예외(내용을 못 본다)."""
    kind = git_out(["cat-file", "-t", sha]).strip()
    while kind == "tag":
        head, _, body = git_out(["cat-file", "tag", sha]).partition("\n\n")
        for n, line in enumerate(body.split("\n"), 1):
            chk.check(f"{chk.redact(ref)} 태그 글 {n}째 줄", line)
        fields = dict(h.split(" ", 1) for h in head.split("\n")[:3])
        chk.check(f"{chk.redact(ref)} 태그 안 이름", fields.get("tag", ""))  # 다른 이름으로 내보내도 이 이름이 같이 나간다
        sha, kind = fields["object"], fields["type"]
    if kind != "commit":
        raise ValueError("커밋이 아닌 것을 내보낸다")
    return sha


def short_ref(ref):
    for prefix in ("refs/heads/", "refs/tags/", "refs/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def check_pre_push(names, chk, lines, remote, url):
    """names 에는 새 이름에 걸린 것, chk 에는 커밋 · 태그 글에 걸린 것을 담는다."""
    commits, known = [], []
    for local_sha, ref, remote_sha in lines:
        if not local_sha.strip("0"):
            continue  # 지우는 줄 — 나가는 것이 없다
        if not remote_sha.strip("0"):
            names.check(f"새 이름 {names.redact(short_ref(ref))}", short_ref(ref))
        elif run_git(".", ["cat-file", "-e", remote_sha + "^{commit}"]).returncode == 0:
            known.append(remote_sha)
        commits.append(check_tag_text(chk, local_sha, short_ref(ref)))
    if commits:
        check_commits(chk, ".", commits + ["--not"] + known + tracking_exclude(remote, url))


def report_pre_push(names, chk, list_path):
    out = []
    for hits, why, todo in (
        (names.hits, "원격에 새로 생기는 이름에 개인 식별자가 있다", "이름을 바꿔 다시 push한다"),
        (chk.hits, "내보낼 커밋이나 태그 글에 개인 식별자가 있다", "걸린 줄을 고치고 그 커밋이나 태그를 다시 만든 뒤 push한다"),
    ):
        if not hits:
            continue
        out.append(f"{PUSH_TAG} {why}(목록: {list_path})")
        out += [f"- {place} — {kind}" for place, kind in hits[:MAX_SHOWN]]
        if len(hits) > MAX_SHOWN:
            out.append(f"… 외 {len(hits) - MAX_SHOWN}개")
        out.append(f"{todo}. {FALSE_HIT}")
    sys.stderr.write("\n".join(out) + "\n")
    print(len(names.hits) + len(chk.hits))


def main_pre_push(args):
    if len(args) != 6 or args[0] != "--list" or args[2] != "--home" or not args[1] or not args[3]:
        raise ValueError("인자를 못 읽음")
    _, list_path, _, home, remote, url = args
    if not os.path.exists(list_path):
        sys.stderr.write(
            f"{PUSH_TAG} 세션을 열 때 있던 목록 파일이 없어져 식별자 검사를 못 한다({list_path})\n"
            "사람에게 세션을 다시 열어 달라고 한다. push 말고 다른 명령은 그대로 된다\n"
        )
        return 2
    try:
        words = read_words(list_path)
    except BadPattern as e:
        sys.stderr.write(
            f"{PUSH_TAG} 목록 {e.lineno}째 줄 정규식 문법이 틀려 식별자 검사를 못 한다({list_path})\n"
            "사람에게 그 줄을 고쳐 달라고 한다. push 말고 다른 명령은 그대로 된다\n"
        )
        return 2
    # 나가는 것은 원래 객체다 — 바꿔 보여 주는 객체(git replace)를 보지 않는다
    os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"
    names, chk = Checker(words, home), Checker(words, home)
    check_pre_push(names, chk, read_push_lines(sys.stdin.buffer.read()), remote, url)
    if not names.hits and not chk.hits:
        return 0
    report_pre_push(names, chk, list_path)
    return 2


def run_pre_push(args):
    try:
        return main_pre_push(args)
    except Exception as e:  # 메시지 원문은 낱말을 담을 수 있어 종류만 쓴다
        sys.stderr.write(
            f"{PUSH_TAG} 식별자 검사가 오류로 끝났다({type(e).__name__}). 식별자가 있는지는 아직 모른다\n"
            "한 번 다시 부른다. 또 나면 우회하지 말고 오류 종류와 함께 사람에게 알린다\n"
        )
        return 2


def main():
    list_path = sys.argv[1]
    if list_path == "--contract-unreadable":
        return main_contract_unreadable()
    if list_path == "--pre-push":
        return run_pre_push(sys.argv[2:])
    try:
        words = read_words(list_path)
    except ListUnreadable:
        sys.stderr.write(f"🚫 차단됨: 목록 파일을 읽지 못했다({list_path})\n")
        return 2
    except BadPattern as e:  # 그 줄만 빼고 돌면 그 식별자는 조용히 안 걸린다 — 멈춘다. 줄 원문은 쓰지 않는다
        sys.stderr.write(f"🚫 차단됨: 목록 {e.lineno}째 줄 정규식 문법이 틀렸다({list_path})\n")
        return 2
    cmd, data = _command()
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
    except RedirectInPush:
        sys.stderr.write(
            "🚫 차단됨: push 명령에 리다이렉트가 붙어 있어 식별자 검사를 끝내지 못했다. 식별자가 걸려서 막은 것이 아니다(있는지는 아직 모른다)\n"
            "push 명령만 따로, 리다이렉트와 파이프 없이 다시 부른다. 다른 폴더면 git -C 뒤에 경로를 글자로 쓴다(변수는 쓰지 않는다)\n"
            "이렇게 다시 부르는 것은 검사를 우회하는 것이 아니라서 사람에게 묻지 않아도 된다\n"
            "다시 불러도 오류가 나면 그때 사람에게 알린다\n"
        )
        sys.exit(2)
    except Exception as e:  # 사용자가 켠 검사라 조용히 통과시키지 않는다. 메시지 원문은 낱말을 담을 수 있어 종류만 쓴다
        sys.stderr.write(f"🚫 차단됨: identifier-check 오류({type(e).__name__}) — 오류면 우회하지 말고 사람에게 알린다\n")
        sys.exit(2)
