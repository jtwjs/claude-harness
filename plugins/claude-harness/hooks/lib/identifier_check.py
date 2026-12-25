"""내보내기 전 식별자 검사 본체(ADR-061). identifier-check.sh 가 부른다.

입력: 표준 입력 훅 JSON {"tool_input": {"command": ...}, "cwd": ...}, argv = <목록 파일 경로> --hook on|off.
  on 은 이 세션에 pre-push 검사가 들어간 것, off(빠져도 off)는 안 들어간 것이다(ADR-079).
  on 이면 Bash 단계는 나가는 커밋을 보지 않는다. 건너뛰는 글자 · gh 쓰기 글 · 본문 파일 · 원문 낱말의 gh 안전망만 보고,
  나가는 커밋은 pre-push 하나가 본다(ADR-091). off 는 정해진 꼴의 push 만 통과시키고 그 커밋을 여기서 본다.
  남는 구멍(ADR-091): 세션이 받은 환경과 git이 아닌 것으로 도는 push는 push 직전 검사가 있는 세션에서 어느 검사도 안 볼 수 있다.
  꼴 셋이다: 다른 터미널 앱에 넣는 따옴표 안 push · 다른 git을 고른 push(앞에 `PATH=<다른 git 폴더>`를 붙이거나 git을 다른 경로로 부름) · `ssh`로 넘겨 도는 push.
보는 gh 쓰기(하네스 레포 ADR-123): `gh pr` · `gh issue`의 만들기 · 고치기 · 댓글, `gh api`로 PR · 이슈에 쓰는 것,
  글 옵션이 있을 때만 이슈 · PR 닫기와 다시 열기 · PR 머지 · PR 리뷰 · 릴리스와 레포의 만들기 · 고치기. 읽기는 지나간다.
  `gh api`의 주소와 본문 파일 경로는 나가는 글이 아니라서 지우고 본다. 못 보는 길은 열다섯이다(개수만 적는다).
  `$(…)`나 백틱으로 감싼 gh 쓰기에 본문 파일이 있으면 읽지 않고 막는다(사용자, 2026-12-25).
출력: 막으면 stderr 알림 · 종료 2 · stdout 까닭(걸린 개수 · 건너뛰는 글자면 skip · 정해진 꼴이 아니면 form · 오류면 없음).
  통과면 종료 0, 출력 없음.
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
import signal
import subprocess
import sys
import tempfile
import unicodedata
import warnings
from collections import namedtuple

MAX_SHOWN = 20
HOME_TAIL_OK = re.compile(r"[A-Za-z0-9._-]")  # 홈 경로 바로 뒤가 이 글자면 다른 경로다
ENV_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
PREFIX_WORDS = {"command", "exec", "time", "nohup"}
COMMIT_MARK = "\x01IDC "
MSG_END = "\x01IDCEND"
HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


class ListUnreadable(Exception):
    pass


class NotPlainPush(Exception):
    """pre-push 가 없는 세션에서 무엇이 나가는지 확실히 알 수 없는 push. why · todo 는 알림에 쓸 글이다."""

    def __init__(self, why, todo=None):
        super().__init__(why)
        self.why = why
        self.todo = todo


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
        self.raw_gh = False  # gh 쓰기 조각은 없는데 원문 낱말 안전망(raw_exits)으로 본 줄에서 걸렸나 — 알림에만 쓴다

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


def segment_spans(cmd):
    """&& · || · ; · | · & · 줄바꿈으로 나눈 (조각이 시작하는 자리, 원래 조각, 가린 조각) 목록. 따옴표 안에서는 나누지 않는다."""
    masked = mask_quotes(cmd)
    segs, start = [], 0
    for m in re.finditer(r"&&|\|\||[;|&\n]", masked):
        segs.append((start, cmd[start:m.start()], masked[start:m.start()]))
        start = m.end()
    segs.append((start, cmd[start:], masked[start:]))
    return [x for x in segs if x[2].strip()]


def segments(cmd):
    """segment_spans 에서 자리를 뺀 (원래 조각, 가린 조각) 목록."""
    return [(o, m) for _, o, m in segment_spans(cmd)]


def shlex_words(seg):
    """shlex 로 나눈 낱말. 못 나누면 None."""
    try:
        return shlex.split(seg, comments=False, posix=True)
    except ValueError:
        return None


def words_of(seg):
    words = shlex_words(seg)
    return [t.strip("'\"") for t in seg.split()] if words is None else words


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
GH_ALIASES = {"new": "create"}
# gh 옵션의 종류(ADR-123): 글 · 본문 파일 · 이름=값(값이 @파일이면 본문 파일) · JSON 본문 파일 · 방법 · 그 밖에 값을 받는 옵션.
# 값을 안 받는 옵션은 적지 않는다. 그 밖의 것은 그 값을 주소나 다른 옵션으로 잘못 읽지 않으려고 적는다
TEXT, BODY, FIELD, JSON_BODY, METHOD, OTHER = "text", "body", "field", "json", "method", "other"
API_OPTS = {
    "-f": TEXT, "--raw-field": TEXT, "-F": FIELD, "--field": FIELD, "--input": JSON_BODY, "-X": METHOD, "--method": METHOD,
    "-H": OTHER, "--header": OTHER, "-q": OTHER, "--jq": OTHER, "-t": OTHER, "--template": OTHER,
    "-p": OTHER, "--preview": OTHER, "--cache": OTHER, "--hostname": OTHER,
}
API_OBJECTS = {"pulls", "issues"}  # 주소의 칸
API_WRITES = {"PATCH", "POST", "PUT"}


def _others(names):
    return dict.fromkeys(names.split(), OTHER)


# 명령마다 읽을 옵션. GH_OBJECTS × GH_ACTIONS 는 늘 쓰기이고, 나머지는 글 옵션이 하나라도 있을 때만 쓰기다.
# GH_OBJECTS × GH_ACTIONS 의 본문 파일은 이 표로 읽은 것에 body_files 가 읽은 것을 더한다
_REPO = _others("-R --repo")
_BODY = {"-b": TEXT, "--body": TEXT, "-F": BODY, "--body-file": BODY, **_REPO}
_WRITE = {
    **_BODY, "-t": TEXT, "--title": TEXT,
    **_others("-a --assignee --attach -B --base --blocked-by --blocking -H --head -l --label -m --milestone --parent -p --project"
              " --recover -r --reviewer -T --template --type --add-assignee --add-blocked-by --add-blocking --add-label"
              " --add-project --add-reviewer --add-sub-issue --remove-assignee --remove-blocked-by --remove-blocking"
              " --remove-label --remove-project --remove-reviewer --remove-sub-issue"),
}
_COMMENT = {"-c": TEXT, "--comment": TEXT, **_REPO, **_others("-r --reason --duplicate-of")}
_RELEASE = {
    "-n": TEXT, "--notes": TEXT, "-t": TEXT, "--title": TEXT, "-F": BODY, "--notes-file": BODY, **_REPO,
    **_others("--discussion-category --notes-start-tag --tag --target"),
}
GH_OPTS = {
    **{(o, a): _WRITE for o in GH_OBJECTS for a in GH_ACTIONS},
    ("issue", "close"): _COMMENT, ("issue", "reopen"): _COMMENT, ("pr", "close"): _COMMENT, ("pr", "reopen"): _COMMENT,
    ("pr", "merge"): {**_BODY, "-t": TEXT, "--subject": TEXT, **_others("-A --author-email --match-head-commit")},
    ("pr", "review"): {**_BODY, **_others("--attach")},
    ("release", "create"): _RELEASE, ("release", "edit"): _RELEASE,
    ("repo", "create"): {"-d": TEXT, "--description": TEXT, **_others(
        "-g --gitignore --hash-algorithm -h --homepage -l --license -p --template -r --remote -s --source -t --team")},
    ("repo", "edit"): {"-d": TEXT, "--description": TEXT, **_others(
        "--add-topic --default-branch -h --homepage --remove-topic --squash-merge-commit-message --visibility")},
}
PROC_SUB = ("<(", ">(")  # 프로세스 치환 — 리다이렉트가 아니라 값이다
REDIRECT = re.compile(r"\d*[<>]+(?!\()")
# 가린 글의 낱말 하나. 프로세스 치환은 안의 공백까지 한 낱말로 읽어, 안쪽 명령의 옵션을 gh 옵션으로 읽지 않는다
SEG_WORD = re.compile(r"(?:[<>]\((?:[^()]|\([^()]*\))*\)?|\S)+")
# 값 글자를 지울 옵션: 경로 · 레포 이름은 내보내지 않는다. 앞은 줄 처음 · 공백 · 구분 기호, 값은 따옴표로 싼 것 포함
VALUE_OPT = re.compile(
    r"((?:^|(?<=[\s;&|(]))(?:--body-file|-F|-C|-R|--repo|cd)(?:=|[ \t]+))"
    r"('[^']*'|\"(?:[^\"\\]|\\.)*\"|[^\s;&|)]+)",
    re.M,
)


def run_git(repo, args, stdin=None, env=None):
    return subprocess.run(["git", "-C", repo] + args, input=stdin, env=env, capture_output=True)


# 사용자 설정이 git log 출력을 바꾸지 못하게 고정한다. 글로 바꿔 보여 주는 설정(textconv)과 바이너리 판정은 두었다(남는 구멍)
LOG_PINNED = [
    "-c", "core.quotePath=false", "-c", "log.showRoot=true", "log", "--stdin",
    "--encoding=UTF-8", "--no-show-signature", "--no-notes", "--no-color", "--diff-merges=off",
    "--no-renames", "--no-relative", "--no-ext-diff", "--submodule=short", "--ignore-submodules=none",
    "-O/dev/null", "--diff-algorithm=default", "--src-prefix=a/", "--dst-prefix=b/",
]
PATH_HEAD = re.compile(re.escape(COMMIT_MARK) + r"([0-9a-f]{40}(?:[0-9a-f]{24})?)")


# 원격 최신 트리에서 줄을 찾을 때도 사용자 설정(줄 번호 · 열 · 색 · 바꿔 보여 주기)에 흔들리지 않게 고정한다
GREP_PINNED = [
    "-c", "submodule.recurse=false", "-c", "grep.lineNumber=false", "-c", "grep.column=false", "-c", "grep.fullName=false",
    "-c", "grep.patternType=fixed", "-c", "core.quotePath=false",
    "grep", "--no-color", "--no-textconv", "--no-recurse-submodules", "-I", "-F", "-h", "-z", "-f", "-",
]


def lines_in_tree(repo, base, lines):
    """base 커밋 트리 전체(레포 맨 위 기준)에 줄 전체 · 고정 글자로 있는 lines → 집합. 조회가 실패하면 빈 집합(빼지 않는다).
    git grep 에는 줄 전체 맞춤이 없어 고정 글자로 맞은 줄을 받은 뒤 줄 전체가 같은지 여기서 견준다."""
    want = sorted({x for x in lines if x})
    if not want:
        return set()
    p = run_git(repo, GREP_PINNED + [base, "--", ":/"], "".join(f"{x}\n" for x in want).encode())
    if p.returncode not in (0, 1):
        return set()
    found = set()
    for rec in p.stdout.decode("utf-8", errors="replace").split("\n"):
        found.add(rec)  # -h 라 파일 이름 없이 맞은 줄 전체만 온다
    return found & set(want)


def check_commits(chk, repo, shas, exclude, base=None):
    """shas 에서 닿는 커밋 가운데 exclude 에서 닿지 않는 것의 메시지 · 더한 줄 · 새 경로를 본다.
    base(올리는 그 브랜치가 원격에서 지금 가리키는 커밋 하나)가 있으면, 걸린 더한 줄 가운데 그 커밋 트리에
    줄 전체로 이미 있는 줄은 뺀다 — 이미 공개된 줄을 옮긴 것이다. 메시지 · 경로 · 이름 · 태그 글 걸림은 빼지 않는다."""
    revs = "".join([f"{x}\n" for x in shas] + [f"^{x}\n" for x in exclude]).encode()

    def log(*args):
        p = run_git(repo, LOG_PINNED + list(args) + ["--"], revs)
        if p.returncode != 0:
            raise RuntimeError("git log 실패")
        return p.stdout.decode("utf-8", errors="replace")

    added = [] if base else None
    start = len(chk.hits)
    scan_log(chk, log("-p", f"--format={COMMIT_MARK}%H%n%B%n{MSG_END}"), paths=False, added=added)
    if added:  # 걸린 더한 줄이 있을 때만 트리를 읽는다
        public = lines_in_tree(repo, base, [body for _, _, body in added])
        drop = {i for lo, hi, body in added if body in public for i in range(start + lo, start + hi)}
        chk.hits = [h for i, h in enumerate(chk.hits) if i not in drop]
    # 빈 파일과 바이너리는 diff 글에 이름 줄이 없어 경로는 목록으로 따로 받는다. T(파일 종류 바뀜)도 새로 만드는 것이다
    sha = None
    first = False
    for item in log("-z", "--name-only", "--diff-filter=AT", f"--format={COMMIT_MARK}%H").split("\0"):
        m = PATH_HEAD.fullmatch(item)
        if m:
            sha, first = m.group(1)[:7], True
            continue
        path = item[1:] if first and item.startswith("\n") else item  # 머리와 첫 경로 사이에 줄바꿈 하나가 있다
        first = False
        if path:
            chk.check(f"{sha} {chk.redact(path)} (파일 경로)", path)


def unquote_path(s):
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s


def scan_log(chk, text, paths=True, added=None):
    """added 가 목록이면 더한 줄에서 걸린 것마다 (걸림 처음 자리, 끝 자리, 줄 원문)을 담는다. 자리는 이 호출이 시작할 때의 걸림 수 기준이다.
    줄 원문은 줄 빼기에만 쓰고 알림 · 훅 기록에 쓰지 않는다."""
    base_n = len(chk.hits)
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
                    before = len(chk.hits)
                    chk.check(f"{sha} {chk.redact(path)}:{lineno}", body)
                    if added is not None and len(chk.hits) > before:
                        added.append((before - base_n, len(chk.hits) - base_n, body))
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
                if new_file and paths:
                    chk.check(f"{sha} {chk.redact(path)} (파일 경로)", path)
        else:
            m = HUNK.match(line)
            if m:
                old_left = int(m.group(1)) if m.group(1) is not None else 1
                lineno = int(m.group(2))
                new_left = int(m.group(3)) if m.group(3) is not None else 1


# ── 본체 ──

def gh_verb(toks):
    """gh 토큰 → (대상, 행동). 별칭은 본래 이름으로 읽는다. gh 가 아니거나 짧으면 None."""
    if len(toks) < 3 or toks[0] != "gh":
        return None
    return toks[1], GH_ALIASES.get(toks[2], toks[2])


def is_gh_write(toks):
    verb = gh_verb(toks)
    return verb is not None and verb[0] in GH_OBJECTS and verb[1] in GH_ACTIONS


Word = namedtuple("Word", "start end masked text")  # 명령 글자 안 자리 · 가린 낱말 · 따옴표를 푼 낱말
# api: gh api 조각인가 · writes: 공개 글을 쓰나 · files: [(본문 파일 경로, JSON 인가)] · erase: 지울 (시작, 끝) 자리
# unsplit: 쓰기인데 따옴표를 못 풀어 본문 파일을 못 고르나(body_files 로도 읽는 여섯 명령은 늘 거짓)
GhCall = namedtuple("GhCall", "api writes files unsplit erase")


def seg_words(start, orig, masked):
    """조각 → Word 목록. 가린 글에서 나눠 본문 안 공백에 끊기지 않는다. 줄 이음 · 붙은 리다이렉트 · 하위 셸의 닫는 괄호는 뗀다."""
    out = []
    for m in SEG_WORD.finditer(masked):
        a, word = m.start(), m.group(0)
        cut = re.search(r"[<>](?!\()", word)
        if cut and not REDIRECT.match(word):
            word = word[:cut.start()]
        if "(" not in word:
            word = word.rstrip(")")
        text = orig[a:a + len(word)].replace("\\\n", "")
        if text:
            out.append(Word(start + a, start + a + len(word), word, " ".join(words_of(text))))
    return out


def read_options(words, kinds):
    """낱말 → ([(종류, 값, 값이 든 Word)], [옵션이 아닌 Word]). 네 꼴(-X 값 · -X값 · --이름 값 · --이름=값)을 같은 뜻으로 읽는다."""
    opts, args, i = [], [], 0
    while i < len(words):
        w = words[i]
        t = w.text
        i += 1
        if REDIRECT.match(w.masked):
            i += 1 if REDIRECT.fullmatch(w.masked) else 0  # 「> 파일」처럼 떨어져 있으면 파일까지 넘긴다
            continue
        if t == "--":
            args += words[i:]
            break
        if t.startswith("--"):
            name, eq, value = t.partition("=")
            glued = bool(eq)
        elif t.startswith("-") and len(t) > 1:  # 값 없는 짧은 옵션은 앞에 묶일 수 있다(-iX PATCH)
            k = next((k for k in range(1, len(t)) if "-" + t[k] in kinds), 0)
            name, value = "-" + t[k], t[k + 1:]
            glued = bool(value)
            value = value[1:] if value.startswith("=") else value
        else:
            args.append(w)
            continue
        if name not in kinds:
            continue
        if not glued:
            if i >= len(words):
                break
            w = words[i]
            value = w.text
            i += 1
        opts.append((kinds[name], value, w))
    return opts, args


def path_span(cmd, w, path):
    """Word 안에서 path 가 있는 자리. 따옴표가 중간에 끼어 못 찾으면 None — 지우지 않아 더 막는 쪽으로 틀린다."""
    if w.text == path:
        return w.start, w.end
    i = cmd.rfind(path, w.start, w.end)
    return (i, i + len(path)) if i >= 0 else None


def is_api_write(args, method, has_text):
    """gh api 가 PR · 이슈에 쓰나. 방법이 변수면 읽기인지 몰라 값 옵션이 있을 때 쓰기로 본다."""
    if not args or not API_OBJECTS & set(re.split(r"[?#]", args[0].text)[0].lower().split("/")):
        return False
    if method is None or "$" in method or "`" in method:
        return has_text
    return method.upper() in API_WRITES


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


def read_gh(cmd, start, orig, masked):
    """조각 → GhCall. 보는 gh 명령이 아니면 None. 검사와 is_outgoing 이 같이 쓰는 하나뿐인 판정이다(ADR-123)."""
    words = seg_words(start, orig, masked)
    head = strip_prefix([w.masked for w in words])
    words = words[len(words) - len(head):]
    api = head[:2] == ["gh", "api"]
    kinds = API_OPTS if api else GH_OPTS.get(gh_verb(head))
    if kinds is None:
        return None
    opts, args = read_options(words[2 if api else 3:], kinds)
    method, has_text, files, erase = None, False, [], []
    for kind, value, w in opts:
        if kind == METHOD:
            method = value  # 여러 번 주면 gh 는 마지막 것을 쓴다
        elif kind != OTHER:
            has_text = True
        if kind == FIELD:
            value = value.partition("=")[2]
            if not value.startswith("@"):
                continue
            value = value[1:]
        if kind in (FIELD, BODY, JSON_BODY) and value and value != "-":
            files.append((value, kind == JSON_BODY))
            erase.append(path_span(cmd, w, value))
    if api and args:
        erase.append((args[0].start, args[0].end))
    writes = is_api_write(args, method, has_text) if api else has_text or is_gh_write(head)
    # 두 읽기는 다르게 틀린다. 합치면 전에 막던 명령이 지나간다. 별칭(new)은 전부터 보던 여섯 명령이 아니다
    old = strip_prefix(masked.split())
    seen_before = is_gh_write(old) and old[2] in GH_ACTIONS
    if seen_before:
        for path in body_files(strip_prefix(words_of(orig))):
            if (path, False) not in files:
                files.append((path, False))
    # 새로 보는 명령은 따옴표를 못 풀면 본문 파일을 고르지 않는다. 글자가 있는지만 보고 막는다. $'…\'…' 는 shlex 가 나눠도 믿지 않는다
    unsplit = writes and not seen_before and (shlex_words(orig) is None or ("$'" in orig and "\\'" in orig)) and any(
        name in orig for name, kind in kinds.items() if kind in (BODY, FIELD, JSON_BODY))
    return GhCall(api, writes, files if writes else [], unsplit, [x for x in erase if x])


# 감싼 gh 가 시작하는 자리: $( 나 백틱 뒤에 공백 · 줄 이음 · 환경 변수 대입 · PREFIX_WORDS 만 끼고 gh 가 온다
WRAPPED_GH = re.compile(
    r"(?:\$\(|`)(?:\s|\\\n|[A-Za-z_]\w*=(?:'[^']*'|\"[^\"]*\"|[^\s'\"])*\s|(?:" + "|".join(sorted(PREFIX_WORDS)) + r")\s)*gh(?=\s|\\\n)")
WRAPPED_FILE = r"(?!['\"]?-(?:['\")`\s]|$))['\"]?[^\s)`=]"  # 옵션 값의 첫 글자. 「-」(표준 입력)는 뺀다
WRAPPED_METHOD = re.compile(r"(?<!\S)(?:-X(?:\s+|=)?|--method(?:\s+|=))(\S+)")
WRAPPED_QUOTED = re.compile(r"'[^']*'|\"[^\"$`\\]*\"")  # 안에서 아무것도 실행되지 않는 닫힌 따옴표 글
WRAPPED_API_PATH = re.compile(r"(?<![\w.-])(?:" + "|".join(sorted(API_OBJECTS)) + r")(?![\w.-])", re.I)


def has_body_option(text, kinds):
    """글에 본문 파일 옵션이 있나. 이름=값 옵션(FIELD)은 값이 @파일일 때만 센다."""
    for name, kind in kinds.items():
        if kind not in (BODY, FIELD, JSON_BODY):
            continue
        sep = r"(?:\s+|=)" if name.startswith("--") else r"(?:\s+|=)?"
        key = r"['\"]?[^\s=]+=['\"]?@" if kind == FIELD else ""
        if re.search(r"(?<!\S)" + re.escape(name) + sep + key + WRAPPED_FILE, text):
            return True
    return False


def wrapped_gh_write(orig, masked):
    """조각에 본문 파일이 든 감싼 gh 쓰기가 있나. 안쪽을 풀어 읽지 않고 글자로만 본다(ADR-123).
    시작 자리가 가려졌으면 글 속 예시로 보고 뺀다. 여는 큰따옴표 바로 뒤는 실행되는 꼴이라 본다.
    백틱 짝은 세지 않는다. 더 막는 쪽으로 틀린다."""
    starts = [m for m in WRAPPED_GH.finditer(orig)
              if masked[m.start()] == orig[m.start()] or masked[max(m.start() - 1, 0)] == '"']
    ends = [m.start() for m in starts[1:]] + [len(orig)]
    for m, end in zip(starts, ends):
        text = orig[m.end():end].replace("\\\n", "")
        verb = text.split()[:2]
        if verb[:1] == ["api"]:
            # 읽기: 방법이 모두 GET 이고, 닫힌 따옴표 글을 뺀 앞부분에 방법이 있다. 남은 따옴표 · 괄호 · 백틱 뒤는 글이나 바깥 명령일 수 있다.
            # 역슬래시에서 먼저 끊는다 — 막은 따옴표를 여는 따옴표로 읽으면 글 속 GET 이 밖으로 나온다
            methods = {x.strip("'\"`)").upper() for x in WRAPPED_METHOD.findall(text)}
            plain = WRAPPED_QUOTED.sub("Q", text.partition("\\")[0])
            plain = re.split(r"['\"()`]", plain, maxsplit=1)[0]
            if not WRAPPED_API_PATH.search(text) or (methods == {"GET"} and WRAPPED_METHOD.search(plain)):
                continue
            kinds = API_OPTS
        else:
            kinds = GH_OPTS.get(gh_verb(["gh"] + verb), {})
        if has_body_option(text, kinds):
            return True
    return False


def check_gh_text(chk, cmd):
    """명령 글자 전체를 줄마다 본다. 내보내지 않는 경로 값(--body-file · -F · cd · -C · -R · --repo)과
    read_gh 가 고른 자리(gh api 주소 · 본문 파일 경로)는 지운다. gh api 의 -F 값은 글일 수 있어 그 조각에는 VALUE_OPT 를 걸지 않는다.
    옵션은 따옴표 밖에서만 찾는다(본문 안 「cd 낱말」 같은 글자를 지우지 않게). 값은 같은 길이 공백으로 바꿔
    줄바꿈 · 명령 줄 번호를 그대로 둔다."""
    chars = list(cmd)
    erase, api_spans = [], []
    for start, orig, masked in segment_spans(cmd):
        call = read_gh(cmd, start, orig, masked)
        if call:
            erase += call.erase
            if call.api:
                api_spans.append((start, start + len(orig)))
    for m in VALUE_OPT.finditer(mask_quotes(cmd)):
        if not any(a <= m.start() < b for a, b in api_spans):
            erase.append(m.span(2))
    for a, b in erase:
        for i in range(a, b):
            if chars[i] != "\n":
                chars[i] = " "
    text = "".join(chars)
    for n, line in enumerate(text.split("\n"), 1):
        chk.check(f"명령 {n}째 줄", line)


def json_strings(value):
    """JSON 값 안의 글(키 포함)을 하나씩 낸다."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from json_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from json_strings(v)


def check_json_text(chk, body, seen):
    """JSON 이면 \\u 와 \\n 을 푼 글을 줄마다 본다. 글자 그대로 볼 때 이미 걸린 종류(seen)는 다시 알리지 않는다."""
    try:
        value = json.loads(body)
    except ValueError:
        return
    found = Checker(chk.words, chk.home)
    for text in json_strings(value):
        for line in text.splitlines():
            found.check("본문 파일의 JSON 값", line)
    chk.hits += [h for h in dict.fromkeys(found.hits) if h[1] not in seen]


def check_body_file(chk, path, is_json=False):
    try:
        with open(path, encoding="utf-8-sig") as f:
            body = f.read()
    except (OSError, UnicodeDecodeError):
        chk.hits.append((BODY_UNREAD_PLACE, None))  # 내보낼 글을 못 본 채 통과시키지 않는다
        return
    before = len(chk.hits)
    for n, line in enumerate(body.split("\n"), 1):
        chk.check(f"본문 파일 {n}째 줄", line)
    if is_json:
        check_json_text(chk, body, {kind for _, kind in chk.hits[before:]})


# 원문 낱말 나누기: 공백 · 셸 구분 글자로만 나눈다. 따옴표에 붙은 글자(「"git」)는 따로 선 낱말이 아니다
RAW_SPLIT = re.compile(r"[\s;&|()<>`]+")


def raw_exits(cmd):
    """안전망: 원문 낱말로 본 출구 → (git push 낱말이 있나, gh PR/이슈 쓰기 낱말이 있나). 검사와 is_outgoing 이 같이 쓴다."""
    raw = set(RAW_SPLIT.split(cmd))
    return {"git", "push"} <= raw, bool("gh" in raw and raw & GH_OBJECTS and raw & GH_ACTIONS)


def scan_command(chk, cmd, cwd):
    """명령을 조각으로 나눠 gh 쓰기 조각의 글 · 본문 파일을 검사한다. 가림이 어떤 꼴에서 틀려 gh 쓰기를 못 골라도
    원문 낱말로 안전망 검사를 한다(ADR-061 결정 11).
    push 로 나가는 커밋은 여기서 보지 않는다 — 이 길은 pre-push 검사가 있는 세션에서만 오고, 나가는 커밋은 pre-push 하나가 본다(ADR-091)."""
    gh_write = scan_segments(chk, cmd, cwd)
    _, raw_gh = raw_exits(cmd)
    if gh_write:
        check_gh_text(chk, cmd)
    elif raw_gh:
        before = len(chk.hits)
        for n, line in enumerate(cmd.split("\n"), 1):  # 값 지우기 없이 원문 그대로
            chk.check(f"명령 {n}째 줄", line)
        chk.raw_gh = chk.raw_gh or len(chk.hits) > before


def is_outgoing(cmd):
    """명령이 내보내는 명령(git push · gh 쓰기)인가. scan_command 가 출구를 고르는 판정 그대로(안전망 포함)."""
    for start, orig, masked in segment_spans(cmd):
        if wrapped_gh_write(orig, masked):
            return True
        mtoks = strip_prefix(masked.split())
        if not mtoks:
            continue
        call = read_gh(cmd, start, orig, masked)
        if call and call.writes:
            return True
        g = git_sub(mtoks)
        if g is not None and g[1] < len(mtoks) and mtoks[g[1]] == "push":
            return True
    return any(raw_exits(cmd))


def scan_segments(chk, cmd, cwd):
    """조각마다 gh 쓰기 조각의 본문 파일을 검사한다 → gh 쓰기 조각을 골랐나."""
    cur = cwd
    gh_write = wrapped = False
    for start, orig, masked in segment_spans(cmd):
        if not wrapped and wrapped_gh_write(orig, masked):
            wrapped = True
            chk.hits.append((BODY_WRAPPED_PLACE, None))
        mtoks = strip_prefix(masked.split())
        if not mtoks:
            continue
        if mtoks[0] == "cd":
            toks = strip_prefix(words_of(orig))
            if len(toks) >= 2 and "$" not in toks[1] and "`" not in toks[1]:  # 풀 수 없는 값이면 폴더를 바꾸지 않는다(결정 4)
                cur = resolve(cur, toks[1])
            continue
        call = read_gh(cmd, start, orig, masked)
        if call and call.writes:
            gh_write = True
            if call.unsplit:
                chk.hits.append((BODY_UNSPLIT_PLACE, None))
            for p, is_json in call.files:
                if "$" in p or "`" in p:  # 풀 수 없는 경로 — 판정은 못 읽은 것과 같다. 알림만 까닭을 가른다
                    chk.hits.append((BODY_VAR_PLACE, None))
                    continue
                if p.startswith(PROC_SUB):  # 명령의 출력이라 미리 볼 수 없다
                    chk.hits.append((BODY_UNREAD_PLACE, None))
                    continue
                check_body_file(chk, resolve(cur, p), is_json)
    return gh_write


# ── push 명령 가르기(ADR-079) ──

CHECK_TAG = "🚫 [identifier-check] 차단됨:"
NOT_HIT = "식별자가 걸려서 막은 것이 아니다"
AS_FILE = "글은 쓰기 도구로 파일에 쓰고 gh는 --body-file, 커밋은 -F로 넘긴다(검색은 Grep 도구로 한다). 제목이나 경로처럼 파일로 못 넘기는 글자면 낱말을 바꾼다"
NO_ASK = "이렇게 다시 부르는 것은 검사를 우회하는 것이 아니라서 사람에게 묻지 않아도 된다"
# pre-push 를 안 불리게 만드는 글자(종류 이름, 정규식). 명령을 해석하지 않고 글자 전체에서 찾는다 — 더 막는 쪽으로 틀린다
SKIP_WORDS = (
    ("훅을 끄는 옵션", re.compile(r"--no-veri(?:fy?)?(?![\w-])")),
    ("git 설정 환경 변수", re.compile(r"GIT_CONFIG_(?:COUNT|KEY_|VALUE_|PARAMETERS)")),
    ("환경 비우기", re.compile(
        r"(?<![\w.-])env(?:\s+(?:-[uPCS]\s+[^\s-]\S*|-\S+|\w+=\S*))*\s+(?:-|-[A-Za-z0-9]*i\S*|--i\S*)(?=\s|$)"
        r"|--ignore-environment|(?<![\w-])unset(?![\w-])[^;&|\n]*(?:[$`]|GIT_)|(?<![\w.-])sudo(?![\w-])"
        r"|(?<![A-Za-z0-9_])GIT_?(?![A-Za-z0-9_])"  # 이름 무늬로 지우는 것(앞 글자만 적음)
        r"|(?<![\w-])exec\s+(?:-\w+\s+)*-\w*c\w*\s"
        r"|(?<![\w.$-])env\s*=\s*\{(?!\s*\*\*)")),  # 이어받지 않는 환경을 통째로 넘김. env= 전체는 push 가 아닌 명령을 많이 막는다
    ("훅 설정", re.compile(r"(?<!\w)hook\.[^\n=;&|]+\.(?:enabled|command|event)(?!\w)", re.I)),
    ("설정 파일 불러오기", re.compile(r"(?<!\w)include(?:if\.[^\n=;&|]+)?\.path(?!\w)", re.I)),
    ("다른 터미널에 넣기", re.compile(
        r"(?<![\w.-])(?:tmux(?![\w.-])[^\n]*(?:send|new|split|respawn|run)|screen(?![\w.-])[^\n]*\s-X)")),
    ("낮은 단계 전송 명령", re.compile(r"(?<![\w-])(?:git-)?(?:send-pack|http-push)(?![\w-])")),
)


# 앞뒤에 괄호 · 리다이렉트 · 쉼표 · 따옴표가 붙어도 찾는다. pre-push · push-check · .git 같은 이름은 세지 않는다
GIT_WORD = re.compile(r"(?<![\w.-])git(?![\w.])", re.I)  # macOS 는 GIT 도 git 을 돌린다
PUSH_WORD = re.compile(r"(?<![\w-])(?:git-)?(?:push|send-pack|http-push)(?![\w-])")
GH_PUSH = re.compile(r"(?<![\w-])repo\s+create(?![\w-])[^\n;|&]*\s--push(?![\w-])")  # 새 레포를 만들며 바로 올림


def joined(cmd):
    """따옴표 · 역슬래시 · 줄 이음으로 쪼갠 글자를 붙인 글."""
    return re.sub(r"['\"\\]", "", cmd.replace("\\\n", ""))


def readings(cmd):
    """글자를 찾을 글들. 글자로 적은 줄바꿈 · 탭(printf · $'…')은 낱말을 가르므로 공백으로 바꾼 글도 본다."""
    spaced = re.sub(r"\\[ntr]", " ", cmd)
    return {cmd, spaced, joined(cmd), joined(spaced)}


def names_push(cmd):
    """git 과 push 글자가 둘 다 있나. 셸 글을 풀어 읽지 않는다 — 읽기의 빈틈마다 push 가 샜다(ADR-079).
    커밋 메시지 · 검색어 · gh 본문의 글자도 센다. 그것을 위한 예외를 두지 않는다 — 예외가 막던 것을 연다."""
    return any(GH_PUSH.search(t) or (GIT_WORD.search(t) and PUSH_WORD.search(t)) for t in readings(cmd))


def skip_word(cmd):
    """건너뛰는 글자의 종류 이름. 없으면 None."""
    texts = readings(cmd)
    return next((kind for kind, pat in SKIP_WORDS if any(pat.search(t) for t in texts)), None)


# ── pre-push 가 없는 세션의 push(ADR-079 D4) ──

PLAIN_PUSH = re.compile(
    r"git(?:[ \t]+-C[ \t]+(?P<dir>/[\w./@+,:=-]*|'/[^'\n]*'|\"/[^\"$`\\\n]*\"))?[ \t]+push"
    r"(?:[ \t]+(?:-u|--set-upstream|-q|--quiet|-f|--force|--force-with-lease))*"
    r"[ \t]+(?P<remote>\w[\w./-]*)[ \t]+(?P<src>\w[\w./@+#-]*)(?::(?P<dst>\w[\w./@+#-]*))?(?:[ \t]+2>&1)?"
)
PLAIN_FORM = "git -C <절대 경로> push <원격> <브랜치>[:<원격 브랜치>]"
ASK_HUMAN = "사람에게 세션을 다시 열거나, Claude 밖에서 새로 연 터미널에서 직접 push해 달라고 한다"

TAG_OR_DELETE = re.compile(r"--delete|-d|--tags|--follow-tags|tag|\+?:.+|\+?refs/tags/.+")
TAG_WHY = "태그를 올리거나 원격의 이름을 지우는 push는 이 세션에서 검사할 수 없다"


def pushes_tag_or_deletes(cmd):
    """push 조각의 인자가 태그를 올리거나 지우는 꼴인가. 알림을 고를 때만 쓴다."""
    for orig, _ in segments(cmd):
        toks = words_of(orig)
        if "git" in toks and "push" in toks and any(TAG_OR_DELETE.fullmatch(t) for t in toks[toks.index("push") + 1:]):
            return True
    return False


def git_config(repo, key, *kind):
    """git 설정값(소문자). 없으면 빈 글자. 못 읽으면 예외."""
    p = run_git(repo, ["config", *kind, "--get", key])
    if p.returncode not in (0, 1):
        raise RuntimeError("git config 실패")
    return p.stdout.decode("utf-8", errors="replace").strip().lower()


def check_plain_push(names, chk, cmd, cwd):
    """명령 전체가 정해진 꼴이고 나가는 것이 브랜치 하나뿐일 때만 검사한다 → 알림에 더할 글. 아니면 NotPlainPush."""
    m = PLAIN_PUSH.fullmatch(cmd.strip(" \t\n"))  # 셸이 공백으로 안 보는 글자는 남긴다
    if not m:
        if pushes_tag_or_deletes(cmd):
            raise NotPlainPush(TAG_WHY, ASK_HUMAN)
        raise NotPlainPush("git과 push 글자가 있는데 정해진 꼴이 아니다")
    remote, src, dst = m.group("remote", "src", "dst")
    repo = m.group("dir") or cwd
    if m.group("dir") and repo[0] in "'\"":
        repo = repo[1:-1]
    if run_git(repo, ["rev-parse", "--git-dir"]).returncode != 0:
        raise NotPlainPush("그 폴더가 git 레포가 아니다")
    urls = run_git(repo, ["remote", "get-url", "--push", "--all", "--", remote])
    if urls.returncode != 0:
        raise NotPlainPush("그 이름의 원격이 없다")

    ref = f"refs/heads/{src}"
    if src == "HEAD":
        p = run_git(repo, ["symbolic-ref", "-q", "HEAD"])
        ref = p.stdout.decode("utf-8", errors="replace").strip()
        if p.returncode != 0 or not ref.startswith("refs/heads/"):
            raise NotPlainPush("HEAD가 브랜치를 가리키지 않는다")
    tag = run_git(repo, ["show-ref", "--verify", "--quiet", f"refs/tags/{src}"]).returncode == 0
    if run_git(repo, ["show-ref", "--verify", "--quiet", ref]).returncode != 0:
        raise NotPlainPush(TAG_WHY, ASK_HUMAN) if tag else NotPlainPush("그 이름의 로컬 브랜치가 없다")
    if tag:
        raise NotPlainPush("브랜치와 이름이 같은 태그가 있다", "브랜치 이름을 바꾼 뒤 그 이름으로 다시 push한다")
    sha = git_out(["rev-parse", "--verify", ref + "^{commit}"], repo).strip()
    if git_out(["rev-parse", "--verify", src + "^{commit}"], repo).strip() != sha:
        raise NotPlainPush("그 이름이 브랜치가 아닌 다른 것도 가리킨다", "브랜치 이름을 바꾼 뒤 그 이름으로 다시 push한다")

    if (
        git_config(repo, "push.followTags", "--type=bool") == "true"
        or git_config(repo, "submodule.recurse", "--type=bool") == "true"
        or git_config(repo, "push.recurseSubmodules") not in ("", "no", "false", "check")
    ):
        raise NotPlainPush("git 설정이 태그나 서브모듈을 같이 내보내게 한다", ASK_HUMAN)
    if dst is None and (git_config(repo, f"remote.{remote}.push") or git_config(repo, "push.default") in ("upstream", "tracking")):
        raise NotPlainPush("git 설정이 원격 브랜치 이름을 바꿀 수 있다", f"원격 브랜치까지 적어 push만 따로 부른다: {PLAIN_FORM}")

    urls = urls.stdout.decode("utf-8", errors="replace").splitlines()
    remote_refs = ask_remote(repo, urls[0]) if len(urls) == 1 else None  # 주소가 여럿이면 곳마다 달라 빼지 않고 모두 본다
    name = dst or ref
    full = name if name.startswith("refs/") else f"refs/heads/{name}"
    if remote_refs is None or full not in remote_refs.names:
        names.check(f"새 이름 {names.redact(short_ref(full))}", short_ref(full))
    # 견줄 커밋: 그 주소에서 올리는 원격 브랜치가 지금 가리키는 커밋(로컬에 있을 때만). 새 브랜치면 없다
    base = remote_refs.heads.get(full) if remote_refs else None
    check_commits(chk, repo, [sha], remote_refs.commits if remote_refs else [], base)
    return fetch_hint(chk, remote_refs)


# ── 알림 ──

BODY_UNREAD_PLACE = "본문 파일을 읽지 못했다"
BODY_VAR_PLACE = "본문 파일 경로에 변수가 있어 읽지 못했다"
BODY_VAR_TODO = "본문 파일 경로를 글자로 적어 다시 부른다(예: --body-file /tmp/pr-body.md). 변수 · 명령 치환으로 적은 경로는 내보낼 글을 미리 볼 수 없다"
BODY_UNSPLIT_PLACE = "따옴표를 풀 수 없어 본문 파일을 고르지 못했다"
BODY_UNSPLIT_TODO = "제목 · 본문은 큰따옴표로 싸서 다시 부른다(예: --title \"it's done\"). $'…' 안에 \\' 를 쓴 꼴은 풀 수 없다. 줄 끝 주석에 따옴표가 있으면 주석을 뺀다"
BODY_WRAPPED_PLACE = "gh 글쓰기를 $(…)나 백틱으로 감싸서 본문 파일을 보지 못했다"
BODY_WRAPPED_TODO = ("감싸지 말고 gh 명령만 따로 부른다(예: gh pr create --title \"…\" --body-file /tmp/pr-body.md). "
                     "주소가 필요하면 그 출력에서 읽는다. 본문 파일이 없는데 막혔으면 뒤 명령의 -F 를 본문 파일로 센 것이다. "
                     "이것도 따로 부르면 지나간다")
# 식별자가 걸린 것이 아니라 내보낼 글을 못 본 자리 → 할 일
UNSEEN_TODOS = {BODY_VAR_PLACE: BODY_VAR_TODO, BODY_UNSPLIT_PLACE: BODY_UNSPLIT_TODO, BODY_WRAPPED_PLACE: BODY_WRAPPED_TODO}
RAW_GH_TODO = ("gh 쓰기 명령을 따로 찾지 못했지만 글 안의 gh 낱말 때문에 내보내는 명령으로 봤다. "
               "진짜 gh 쓰기면 걸린 글자를 고치고, 검색이면 검색 도구로 하고 경로는 상대 경로로 적어 다시 부른다")


def report(chk, list_path, hint=None):
    places = {place for place, _ in chk.hits}
    unseen = [(place, todo) for place, todo in UNSEEN_TODOS.items() if place in places]
    hits = [h for h in chk.hits if h[0] not in UNSEEN_TODOS]
    if not hits:  # 식별자가 걸린 것이 아니다 — 「개인 식별자가 있다」로 말하지 않는다
        for place, todo in unseen:
            sys.stderr.write(f"🚫 차단됨: {place} — 내보낼 글을 못 본 채 내보내지 않는다\n{todo}\n")
        print(len(chk.hits))
        return
    lines = [f"🚫 차단됨: 내보낼 글에 개인 식별자가 있다(목록: {list_path})"]
    for place, kind in hits[:MAX_SHOWN]:
        lines.append(f"- {place} — {kind}" if kind else f"- {place}")
    if len(hits) > MAX_SHOWN:
        lines.append(f"… 외 {len(hits) - MAX_SHOWN}개")
    lines.append("걸린 줄을 고친 뒤 다시 부른다. 오탐이면 우회하지 말고 사람에게 알린다 — 사람이 목록 파일을 고치거나 직접 push한다")
    lines += [f"또: {place}. {todo}" for place, todo in unseen]
    if chk.raw_gh:
        lines.append(RAW_GH_TODO)
    if hint:
        lines.append(hint)
    sys.stderr.write("\n".join(lines) + "\n")
    print(len(chk.hits))


def report_skip(kind):
    sys.stderr.write(
        f"{CHECK_TAG} git과 push 글자가 있는 명령에 push 검사를 건너뛰게 하는 글자가 있다({kind}). {NOT_HIT}\n"
        f"push에 붙은 글자면 빼고 git push로 다시 부른다. push하는 명령이 아니면 {AS_FILE}. {NO_ASK}\n"
    )
    print("skip")


def report_not_plain(e):
    todo = e.todo or (
        f"push면 push만 따로 이 꼴로 부른다: {PLAIN_FORM} (-u · -q · -f · --force-with-lease와 끝의 2>&1은 붙여도 된다). "
        f"push하는 명령이 아니면 {AS_FILE}. {NO_ASK}\n"
        "세션을 새로 열면 대개 이 제한이 풀린다. 그래도 같으면 git을 최신 판으로 올린다"
    )
    sys.stderr.write(f"{CHECK_TAG} 이 세션에는 push 직전 검사가 없어 나가는 것을 알 수 없다({e.why}). {NOT_HIT}\n{todo}\n")
    print("form")


def report_error(tag, e):
    """메시지 원문은 낱말을 담을 수 있어 종류만 쓴다."""
    sys.stderr.write(
        f"{tag} 식별자 검사가 오류로 끝났다({type(e).__name__}). 식별자가 있는지는 아직 모른다\n"
        "한 번 다시 부른다. 또 나면 우회하지 말고 오류 종류와 함께 사람에게 알린다\n"
    )


def _command():
    raw = sys.stdin.read()
    data = json.loads(raw) if raw.strip() else {}
    return (data.get("tool_input") or {}).get("command") or "", data


def main_contract_unreadable():
    cmd, _ = _command()
    if not cmd.strip() or not (is_outgoing(cmd) or names_push(cmd)):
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


def git_out(args, repo="."):
    """실패하면 예외. pre-push 는 git 이 훅을 부른 자리와 환경(GIT_DIR 등)을 그대로 쓴다."""
    p = run_git(repo, args)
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


ASK_SECONDS = 10
ASK_HINT = "원격에 묻지 못해 이미 나간 커밋인지 모른다. 한 번 다시 부르고 또 나면 사람에게 알린다"
FETCH_HINT = "이미 나간 옛 커밋이면 git fetch를 한 뒤 다시 push한다"


class RemoteRefs:
    """push 하는 곳에 물어 받은 것. names 원격의 ref 이름 · commits 로컬에도 있는 커밋 · behind 로컬에 없는 브랜치 커밋이 있나 ·
    heads ref 이름 → 그 ref 가 가리키는 커밋(로컬에 있는 것만). 줄 빼기의 견줄 커밋을 고를 때 쓴다."""

    def __init__(self, names, commits, behind, heads=None):
        self.names = names
        self.commits = commits
        self.behind = behind
        self.heads = heads or {}


def local_commits(repo, shas):
    """shas → {sha: 커밋 sha 또는 None(로컬에 없거나 커밋이 아님)}. 태그는 가리키는 커밋으로 푼다."""
    shas = list(dict.fromkeys(shas))
    if not shas:
        return {}
    # 일부만 받은 클론이 없는 객체를 원격에서 받아 오지 않게 한다 — 로컬에 있는지를 묻는 것이다
    p = run_git(
        repo, ["cat-file", "--batch-check=%(objectname)"], "".join(f"{x}^{{commit}}\n" for x in shas).encode(),
        dict(os.environ, GIT_NO_LAZY_FETCH="1"),
    )
    lines = p.stdout.decode("utf-8", errors="replace").splitlines()
    if p.returncode != 0 or len(lines) != len(shas):
        raise RuntimeError("git cat-file 실패")
    return {x: line if SHA.fullmatch(line) else None for x, line in zip(shas, lines)}


def ls_remote(repo, url):
    """push 하는 주소의 ref 목록 글. 못 물으면 None. 저장된 인증은 그대로 쓰고 사람에게 묻는 창만 막는다."""
    p = run_git(repo, ["ls-remote", "--get-url", "--", url])
    if p.returncode != 0 or p.stdout.decode("utf-8", errors="replace").rstrip("\n") != url:
        return None  # 주소를 바꾸는 설정이 또 걸려 다른 곳에 묻게 된다
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="", SSH_ASKPASS_REQUIRE="never", GCM_INTERACTIVE="never")
    env.pop("SSH_ASKPASS", None)
    with tempfile.TemporaryFile() as out:  # 파이프로 받으면 남은 손자 프로세스가 쥐고 있을 때 한도를 넘겨 기다린다
        # 새 세션이라 터미널이 없다 — ssh 도 터미널에 묻지 못한다. 한도를 넘으면 묶음째 끝낸다
        proc = subprocess.Popen(
            ["git", "-C", repo, "-c", "credential.interactive=false", "ls-remote", "--", url],
            env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.DEVNULL, start_new_session=True,
        )
        try:
            code = proc.wait(timeout=ASK_SECONDS)
        except BaseException as e:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                pass
            proc.wait()
            if isinstance(e, subprocess.TimeoutExpired):
                return None
            raise
        out.seek(0)
        return out.read().decode("utf-8", errors="replace") if code == 0 else None


def ask_remote(repo, url):
    """push 하는 곳에 무엇이 있는지 직접 묻는다 → RemoteRefs. 못 물으면 None. 추적 브랜치는 사본이라 주소가 바뀌면 틀린다."""
    text = ls_remote(repo, url)
    if text is None:
        return None
    refs = {}
    for line in text.splitlines():
        sha, _, name = line.partition("\t")
        if SHA.fullmatch(sha) and name:
            refs[name] = sha
    local = local_commits(repo, refs.values())
    behind = any(local[x] is None for name, x in refs.items() if name.startswith("refs/heads/"))
    heads = {name: local[x] for name, x in refs.items() if local[x]}
    return RemoteRefs(set(refs), sorted({x for x in local.values() if x}), behind, heads)


def fetch_hint(chk, remote_refs):
    """원격을 다 알지 못한 채 커밋에 걸렸으면 알림에 더할 글."""
    if not chk.hits:
        return None
    if remote_refs is None:
        return ASK_HINT
    return FETCH_HINT if remote_refs.behind else None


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


def check_pre_push(names, chk, lines, url):
    """names 에는 새 이름에 걸린 것, chk 에는 커밋 · 태그 글에 걸린 것을 담는다 → 알림에 더할 글."""
    commits, known, new, outgoing = [], [], False, []
    for local_sha, ref, remote_sha in lines:
        if not local_sha.strip("0"):
            continue  # 지우는 줄 — 나가는 것이 없다
        outgoing.append(remote_sha)
        if not remote_sha.strip("0"):
            new = True
            names.check(f"새 이름 {names.redact(short_ref(ref))}", short_ref(ref))
        else:
            known.append(remote_sha)
        commits.append(check_tag_text(chk, local_sha, short_ref(ref)))
    if not commits:
        return None
    local = local_commits(".", known)
    known = [x for x in local.values() if x]
    # 견줄 커밋: 나가는 줄이 하나이고 원격에 이미 있는 브랜치일 때만, 그 원격 sha(로컬에 있을 때). 아니면 줄을 빼지 않는다
    base = local.get(outgoing[0]) if len(outgoing) == 1 and outgoing[0].strip("0") else None
    remote_refs = ask_remote(".", url) if new else None
    found = Checker(chk.words, chk.home)
    check_commits(found, ".", commits, known + (remote_refs.commits if remote_refs else []), base)
    if found.hits and not new:  # 걸렸을 때만 묻는다 — 다른 이름으로 이미 나간 커밋일 수 있다
        remote_refs = ask_remote(".", url)
        if remote_refs:
            found.hits = []
            check_commits(found, ".", commits, known + remote_refs.commits, base)
    chk.hits += found.hits
    return fetch_hint(found, remote_refs)


def report_push(names, chk, list_path, tag, hint):
    out = []
    for hits, why, todo in (
        (names.hits, "원격에 새로 생기는 이름에 개인 식별자가 있다", "이름을 바꿔 다시 push한다"),
        (chk.hits, "내보낼 커밋이나 태그 글에 개인 식별자가 있다", "걸린 줄을 고치고 그 커밋이나 태그를 다시 만든 뒤 push한다"),
    ):
        if not hits:
            continue
        out.append(f"{tag} {why}(목록: {list_path})")
        out += [f"- {place} — {kind}" for place, kind in hits[:MAX_SHOWN]]
        if len(hits) > MAX_SHOWN:
            out.append(f"… 외 {len(hits) - MAX_SHOWN}개")
        out.append(f"{todo}. {FALSE_HIT}")
    if hint:
        out.append(hint)
    sys.stderr.write("\n".join(out) + "\n")
    print(len(names.hits) + len(chk.hits))


def main_pre_push(args):
    if len(args) != 6 or args[0] != "--list" or args[2] != "--home" or not args[1] or not args[3]:
        raise ValueError("인자를 못 읽음")
    _, list_path, _, home, _, url = args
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
    hint = check_pre_push(names, chk, read_push_lines(sys.stdin.buffer.read()), url)
    if not names.hits and not chk.hits:
        return 0
    report_push(names, chk, list_path, PUSH_TAG, hint)
    return 2


def run_pre_push(args):
    try:
        return main_pre_push(args)
    except Exception as e:
        report_error(PUSH_TAG, e)
        return 2


def check_push_command(cmd, cwd, words, home, list_path, plain_only):
    """git 과 push 글자가 있는 명령 검사 → 종료 코드. 건너뛰는 글자는 main 이 먼저 봤다."""
    names, chk, hint = Checker(words, home), Checker(words, home), None
    try:
        if plain_only:
            os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"
            hint = check_plain_push(names, chk, cmd, cwd)
        else:
            scan_command(chk, cmd, cwd)
    except NotPlainPush as e:
        report_not_plain(e)
        return 2
    except Exception as e:
        report_error(CHECK_TAG, e)
        return 2
    if plain_only and (names.hits or chk.hits):
        report_push(names, chk, list_path, CHECK_TAG, hint)
    elif chk.hits:
        report(chk, list_path)
    else:
        return 0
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
    home = os.environ.get("HOME", "")
    if names_push(cmd):
        kind = skip_word(cmd)
        if kind:
            report_skip(kind)
            return 2
        return check_push_command(cmd, cwd, words, home, list_path, sys.argv[2:] != ["--hook", "on"])
    chk = Checker(words, home)
    scan_command(chk, cmd, cwd)
    if not chk.hits:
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
