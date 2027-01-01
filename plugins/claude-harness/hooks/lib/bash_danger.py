"""위험한 명령 막기의 본체. block-dangerous-bash.sh 가 훅 입력 JSON 을 표준 입력으로 넘긴다.

표준 출력 첫 줄: danger<탭><결과><탭><상세><탭><정한 레포>. 결과는 pass · blocked · ask · noinput · noyaml 이다.
  ask 면 둘째 줄부터 확인 JSON 이다. 막는 알림은 표준 오류에 쓴다. 종료 코드는 막음이면 2, 나머지는 0 이다.
  첫 줄이 이 꼴이 아니면 껍데기는 본체가 죽은 것으로 본다.
확인 차례: 금지 패턴 → pkill → 지휘 자리 → gh 계정 → 리뷰 스크립트 → PR 머지 → 검사 상한 → 운영 DB.
금지 패턴은 글 속이든 주석이든 걸리면 막는다. 리뷰 스크립트는 지금 규칙에 걸린 뒤에만 조각으로 갈라 글인지 명령인지 본다.
안 걸리던 꼴을 새로 막지 않는다.
틀리는 방향: 더 막기. 나누지 못했거나 모르는 낱말이면 막는다. pkill 만 덜 막기다. 모르는 꼴이면 지나간다.
머지(pr_merge_ok.py)와 운영 DB(prod_db.py) 판정기는 따로 띄운다. 그 둘이 죽으면 지나가지 않는다.
"""
import json
import os
import re
import subprocess
import sys

LIB = os.path.dirname(os.path.abspath(__file__))
if LIB not in sys.path:
    sys.path.insert(0, LIB)  # 껍데기가 -I 로 부른다. 작업 폴더의 같은 이름 파일은 불러오지 않는다
YAML = os.path.join(os.path.dirname(LIB), "deny-patterns.yaml")

# 글자가 글 속에만 있을 때 같은 명령에 있어도 되는 낱말. 모르는 낱말이 하나라도 있으면 막는다.
# 늘리는 기준: 지난 명령에서 본문 쓰기와 같이 나온 낱말만 지휘가 보고 더한다. 파일을 읽어 돌릴 수 있는 도구는 넣지 않는다.
# git commit 과 push 는 git 훅을 돌려서, sed 는 명령을 돌리는 판이 있어서 뺐다
SAFE_WORDS = {"cat", "tee", "printf", "echo", "cd", "ls", "grep", "head", "tail", "cut", "wc", "mkdir", "mktemp", "date", "read", "[", "set", "exit", "wait", "ps",
              "for", "done", "fi", "esac", "}"}
SAFE_SUBCOMMANDS = {"git": {"status", "diff", "log", "show", "add", "rev-parse", "ls-remote"}, "gh": {"pr", "issue", "api"}}
# 변수로 받은 스크립트를 돌리는 낱말
RUNS_INPUT = {"sh", "bash", "zsh", "dash", "ksh", "ash", "fish", "ssh", "eval", "source", ".", "su", "xargs"}
STATUS_FILE = "review_status.py"
STATUS_CALL = re.compile(r"python[0-9.]*\s.*review_status\.py|^\s*\S*review_status\.py(?:\s|$)")
PYTHON = re.compile(r"python[0-9.]*")
B = r"[ \t\r\f\v]"  # grep 은 줄마다 본다. 줄바꿈을 빈칸으로 세지 않는다
GH_WRITE = re.compile(rf"gh{B}+((issue|pr|release){B}+(create|comment|edit|close|reopen|review|delete|merge|ready)|label{B}+(create|edit|delete|clone))\b")
GH_REPO = re.compile(rf"(^|{B})(-R|--repo)([ \t\r\f\v=]|$)", re.M)
GH_ACCOUNT_WRITE = re.compile(rf"gh{B}+(issue|pr|release){B}+(create|comment|edit|close|reopen|review|delete|merge)\b")
GH_OWNER = re.compile(r"(?:-R|--repo)[ \t\r\f\v=]+([^\s/]+)/")
GH_MERGE = re.compile(rf"gh{B}+pr{B}+merge\b")
CD_HEAD = re.compile(rf"{B}*cd{B}+([^;&\s]+){B}*(?:&&|;)")
GIT_C_HEAD = re.compile(rf"{B}*git{B}+-C{B}+([^;&\s]+)")
# pkill [-신호] [옵션 …] 이름 <글자 더>. 글을 가린 명령에서 본다. 옵션 글자는 macOS pkill 설명 글의 것이고, 모르는 옵션이 있으면 안 걸린다
# 홀로 선 } 는 글자로 세지 않는다. zsh 는 앞에 ; 가 없어도 묶음을 닫는다. 이름=( 는 배열이라 명령 자리가 아니다(한 줄 배열만. 여러 줄 배열은 줄 머리로 걸린다)
ARG = r"(?:\$\(Q*\)|[^\s;&|<>()`])+"
PKILL_EXTRA = re.compile(rf"(?:^|[;&|{{]|(?<!=)\(){B}*(?:(?:sudo|then|do|else){B}+)*(pkill(?:{B}+-(?:\d+|(?:SIG)?[A-Z][A-Z0-9]{{2,}}))?"
                         rf"(?:{B}+-(?:[ILafilnovx]+|[ILafilnovx]*[FGPUgtu]{B}*{ARG}))*{B}+(?!-){ARG}(?:{B}+(?!\d*[<>]|\}}(?:[\s;&|)<>]|$)){ARG})+)", re.M)


class Done(Exception):
    """판정이 끝났다."""

    def __init__(self, result, detail="", notice="", body=""):
        super().__init__(result)
        self.result, self.detail, self.notice, self.body = result, detail, notice, body


def run(args, **kw):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kw)


# ── 금지 패턴 ──


def grep(patterns, text, *options):
    """정규식은 grep -E 로만 읽는다. 파이썬 정규식으로 옮기면 몇 초씩 걸리는 명령이 있다."""
    args = ["grep", *options, "-E"]
    for p in patterns:
        args += ["-e", p]
    return run(args, input=text.encode("utf-8"))


def read_patterns(text):
    out = []
    for entry in re.split(r"(?m)^\s*-\s+id:\s*", text)[1:]:
        def field(name):
            m = re.search(rf"(?m)^\s*{name}:\s*(.+?)\s*$", entry)
            return m.group(1).strip().strip('"').strip("'") if m else ""

        if not field("pattern"):
            continue
        block = re.search(r"(?ms)^\s*match_all:\s*\n((?:\s+-\s+.+\n?)+)", entry)
        extras = re.findall(r"^\s+-\s+(.+?)\s*$", block.group(1), re.M) if block else []
        out.append({
            "id": entry.splitlines()[0].strip().strip('"').strip("'"),
            "pattern": field("pattern"), "exclude": field("exclude"),
            "extras": [p.strip().strip('"').strip("'") for p in extras],
            "unquote": field("ignore_quoted").lower() == "true",
            "title": field("title"), "reason": field("reason"),
        })
    return out


def unquoted(text):
    """따옴표 안을 지운 글. shell_parse.mask_quotes 를 쓰지 않는다 — 그 파일이 깨져도 금지 패턴 · gh 쓰기 · 머지 판정은 살아야 하고,
    같은 길이로 가리지 않고 지워야 옛 판정과 답이 같다. 아래 without_quotes 도 같은 까닭이다."""
    return re.sub(r"'[^']*'|\"[^\"]*\"", "''", text)


def hits(p, cmd):
    """패턴 하나가 명령에 걸리나."""
    text = (unquoted(cmd) if p["unquote"] else cmd) + "\n"

    def found(pattern):
        return grep([pattern], text, "-q").returncode == 0

    return found(p["pattern"]) and not (p["exclude"] and found(p["exclude"])) and all(map(found, p["extras"]))


def first_words():
    """조각 → 명령 자리부터의 낱말. 같은 글은 한 번만 읽는다."""
    from shell_parse import head_words
    memo = {}

    def words(text):
        if text not in memo:
            memo[text] = head_words(text)
        return memo[text]
    return words


def only_safe(pieces, words):
    """같은 명령의 모든 조각이 아는 안전한 낱말인가. 경로로 부른 것 · 명령이 없는 것 · 못 읽은 것은 모르는 낱말이다."""
    from shell_parse import program
    for text in {p.text for p in pieces}:
        name = program(text)
        if name in SAFE_SUBCOMMANDS:
            args = words(text)[1:]
            while name == "git" and args[:1] == ["-C"]:
                args = args[2:]
            if args[:1] and args[0] in SAFE_SUBCOMMANDS[name]:
                continue
        elif name == "" or name in SAFE_WORDS or (name and PYTHON.fullmatch(name)):  # 빈 글은 변수 대입뿐인 조각이다
            continue
        return False
    return True


def check_patterns(cmd):
    try:
        with open(YAML, encoding="utf-8") as f:
            patterns = read_patterns(f.read())
    except FileNotFoundError:
        raise Done("noyaml")
    # 거의 모든 명령은 여기서 끝난다. grep 이 오류를 내면(1 보다 큰 종료) 패턴마다 다시 본다
    if not patterns or grep([p["pattern"] for p in patterns], cmd + "\n" + unquoted(cmd) + "\n", "-q").returncode == 1:
        return
    for p in patterns:
        if not hits(p, cmd):
            continue
        # 머리에 규칙 이름(id)을 붙인다 — 어느 규칙이 막았는지 알림에서 가른다(하네스 레포 docs/hook-authoring.md 기준 2)
        raise Done("blocked", "deny:" + p["id"], "🚫 [%s] 차단됨: %s\n   사유: %s\n" % (p["id"], p["title"], p["reason"]))


def check_pkill(cmd):
    """pkill 에서 끌 이름 뒤에 글자가 더 있으면 막는다.

    배경 사고: 이름 뒤에 둔 `-u <사용자 번호>` 도 이름으로 읽혀, 명령줄에 그 글자가 든 상관없는 앱과 다른 세션까지 꺼졌다.
    killall 은 온 이름이 같은 것만 꺼서 막지 않는다.
    따옴표 · 여러 줄 본문 · 주석 속 글자는 가리고 본다. 파일과 커밋 메시지에 적는 명령은 지나간다.
    놓치는 꼴: 7개"""
    if "pkill" not in cmd:
        return
    from shell_parse import commands_only, mask_quotes
    text = commands_only(cmd)
    m = PKILL_EXTRA.search(mask_quotes(text))
    if m:
        raise Done("blocked", "pkill-extra",
                   "🚫 [pkill-extra] 차단됨: pkill 의 이름 뒤에 글자가 더 있다 — %s\n"
                   "   사유: macOS 의 pkill 은 이름 뒤에 온 것을 옵션까지 모두 끌 이름으로 읽는다. 상관없는 프로그램까지 꺼진다\n"
                   "   대신: 옵션을 이름 앞에 두고 이름은 하나만 준다(pkill -u <사용자> -f '<이름>'). 먼저 같은 인자의 pgrep -fl 로 무엇이 걸리는지 본다. "
                   "띄운 번호(PID)를 알면 kill <번호> 로 끈다\n"
                   "   여전히 되는 것: 이름이 맨 뒤에 하나인 pkill · 이름 없이 -P <번호> 로 끄기\n" % text[m.start(1):m.end(1)])


# ── gh 쓰기 ──


def without_quotes(cmd):
    """줄마다 따옴표 안을 지운 글. shell_parse 를 쓰지 않는 까닭은 unquoted 에 있다."""
    return re.sub(r'"[^"\n]*"', "", re.sub(r"'[^'\n]*'", "", cmd))


def check_seat(bare):
    """지휘 자리(~/.claude/conductor.json seat)에서는 gh 쓰기에 -R/--repo 필수 (ADR-003, 2026-10-31).

    없으면 cwd(vault) 레포가 owner 가 되어 지휘가 다른 레포에 쓸 이슈 · 댓글이 vault 레포에 생긴다. 지휘 설정이 없으면 아무것도 안 한다.
    조각마다 본다(줄 이음을 먼저 붙인 뒤 && · || · ; · | 로 나눈 각 명령) — 앞 조각의 -R 이 뒤 조각을 덮지 않게."""
    parts = re.split(r"&&|\|\||;|\||\n", re.sub(r"\\\n", " ", bare))
    if not any(GH_WRITE.search(s) and not GH_REPO.search(s) for s in parts):
        return
    try:
        import conductor
        seat = conductor.is_seat(os.getcwd())
    except Exception:
        seat = False
    if seat:
        raise Done("blocked", "seat", "🚫 차단됨: 지휘 자리에서는 -R <owner>/<repo> 로 대상 레포를 적는다\n"
                   "   사유: -R 이 없으면 지금 폴더의 레포에 이슈·댓글이 생긴다 (conductor ADR-003)\n")


def check_account(bare):
    """GitHub 쓰기 계정 — ~/.claude/gh-accounts.txt 에 「owner 계정」 줄이 있으면, 그 owner 레포에 쓰는 명령은 활성 gh 계정이 그 계정일 때만 통과(2026-10-15).

    다른 계정이면 에러 없이 그 계정 이름으로 올라간다. 같은 명령 안에 gh auth switch -u <계정> 이 있으면 통과. 목록 파일이 없으면 아무것도 안 한다."""
    path = os.environ.get("CLAUDE_GH_ACCOUNTS") or os.path.expanduser("~/.claude/gh-accounts.txt")
    if not GH_ACCOUNT_WRITE.search(bare) or not os.path.isfile(path):
        return
    m = GH_OWNER.search(bare)
    if m:
        owner = m.group(1)
    else:
        url = run(["git", "remote", "get-url", "origin"]).stdout.decode("utf-8", "replace").strip()
        owner = re.sub(r"^(https://[^/]+/|git@[^:]+:)", "", url).split("/", 1)[0]
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            rows = [ln.split() for ln in f]
    except OSError:
        return
    need = next((r[1] if len(r) > 1 else "" for r in rows if r and r[0] == owner), "") if owner else ""
    if not need or re.search(rf"gh{B}+auth{B}+switch{B}.*-u{B}+{re.escape(need)}\b", bare):
        return
    active = os.environ.get("CLAUDE_GH_ACTIVE")
    if not active:
        try:
            active = run(["gh", "config", "get", "-h", "github.com", "user"]).stdout.decode("utf-8", "replace").strip()
        except OSError:
            active = ""
    if active != need:
        raise Done("blocked", "gh-account",
                   "🚫 차단됨: %s 레포는 %s 계정으로 쓴다\n   사유: 지금 gh 활성 계정은 %s — 그대로 두면 그 이름으로 올라간다. "
                   "gh auth switch -u %s 로 바꾸고(같은 명령 앞에 붙여도 된다) 끝나면 원래 계정으로 되돌린다 (%s)\n"
                   % (owner, need, active or "알 수 없음", need, path))


# ── 리뷰 상태 스크립트 ──


def calls_status(text):
    return any(STATUS_CALL.search(s) for s in re.split(r"&&|\|\||;|\||\n", text))


def python_runs_status(args, text):
    """파이썬이 돌리는 스크립트가 리뷰 상태 스크립트인가. 돌리는 것을 모르면 그렇다고 본다."""
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("--"):
            i += 1
        elif a.startswith("-") and len(a) > 1:
            letter = next((c for c in a[1:] if c in "cmWXQ"), "")
            if letter == "c":
                return False  # 넘긴 글이다
            if letter == "m":
                return True  # 모듈이 인자로 받은 파일을 돌릴 수 있다
            i += 2 if letter and a.endswith(letter) else 1
        elif a == "-":
            return True
        else:
            return STATUS_FILE in a
    return STATUS_FILE in text


def variable_is_run(names, pieces, words):
    """스크립트 경로를 담은 변수를 어느 조각이 명령 자리에서 쓰거나 파이썬 · 셸 · source · eval 에 넘기나."""
    while True:
        use = re.compile(r"\$\{?(?:" + "|".join(map(re.escape, names)) + r")(?![A-Za-z0-9_])")
        more = set()
        for p in pieces:
            if not use.search(p.text):
                continue
            head = words(p.text)
            if not head:  # 다른 변수에 옮겨 담는다
                more |= assigned(p.text) - names
            elif use.search(head[0]) or ((PYTHON.fullmatch(head[0]) or head[0] in RUNS_INPUT) and any(use.search(w) for w in head[1:])):
                return True
        if not more:
            return False
        names = names | more


def assigned(text):
    return set(re.findall(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_]*)\+?=", text))


def runs_status(text, pieces, words):
    """걸린 조각이 리뷰 상태 스크립트를 돌리나. 파이썬의 인자와 돌리지 않는 변수만 아니라고 본다."""
    head = words(text)
    if not head and assigned(text):
        return variable_is_run(assigned(text), pieces, words)
    return not (head and PYTHON.fullmatch(head[0])) or python_runs_status(head[1:], text)


def check_status_script(cmd):
    """리뷰 상태 스크립트 직접 부르기 — 이 스크립트는 리뷰가 끝날 때 끝 훅만 부른다. 체크를 올리고 리뷰 장부를 쓰기 때문이다.

    메인 세션 · 서브에이전트 모두 막는다(ADR-044). 리뷰 체크를 손으로 올리는 명령은 여기서 막지 않는다.
    손으로 올린 체크는 머지 가드가 리뷰 기록으로 거른다(하네스 레포 ADR-112)."""
    if STATUS_FILE not in cmd or not calls_status(cmd):
        return
    from shell_parse import runnable
    pieces = runnable(cmd)
    if pieces is not None:
        words = first_words()
        called = [p.text.strip() for p in pieces if calls_status(p.text)]
        if not any(runs_status(text, pieces, words) for text in called):
            # 파이썬의 인자이거나 돌리지 않는 변수로 설명되는 자리의 수. 명령 치환 안의 조각은 바깥 조각의 글에도 들어 있어서 한 번만 센다
            explained = sum(t.count(STATUS_FILE) for t in called if not any(t != o and t in o for o in called))
            # 새로 놓치는 꼴: 8개
            if cmd.count(STATUS_FILE) <= explained or only_safe(pieces, words):
                return
    raise Done("blocked", "review-status-direct",
               "🚫 차단됨: [review-status-direct] 리뷰 상태 스크립트는 리뷰가 끝날 때 훅이 부른다 — 직접 부르지 않는다 (ADR-044)\n"
               "   리뷰 결과가 필요하면 PR 머리 커밋에서 새 맥락 리뷰어를 부른다: 코드는 code-reviewer, 글은 design-reviewer\n"
               "   이 파일을 읽으려던 것이면 Read 도구로 읽는다\n")


# ── PR 머지 ──


def check_merge(cmd, bare):
    """머지 판정. 통과면 훅 기록에 남길 상세를 돌려준다. 조건과 예외를 적은 주석은 block-dangerous-bash.sh 에 있다."""
    if not GH_MERGE.search(bare):
        return ""
    # 통과해도 여기서 끝내지 않는다 — 뒤의 검사(검사 상한 · 운영 DB)를 끝까지 돌린다. 판정기는 단순한 머지 명령 하나만 통과시킨다
    r = run(["python3", os.path.join(LIB, "pr_merge_ok.py"), cmd])
    if r.returncode == 0:
        return "pr-merge-ok"
    lines = r.stdout.split(b"\n") + [b"", b"", b""]
    kind = lines[0].decode("utf-8", "replace")
    # 지우는 글자와 자르는 길이는 pr_merge_ok.py 와 같이 고친다
    why = re.sub(rb'[\x00-\x1f"\\]', b"", lines[1])[:600].decode("utf-8", "ignore") or "판정 실패"
    fixcmd = re.sub(rb"[\x00-\x1f]", b"", lines[2])[:300].decode("utf-8", "ignore")
    # 리뷰 기록이 모자라 멈춘 머지를 훅 기록에서 따로 센다(ADR-112). 이유 글의 글자로 세지 않고, 판정기가 report 의 셋째 줄에 쓴 표시로 센다(ADR-113).
    # 셋째 줄은 fix 일 때만 다시 부를 명령으로 쓴다 — report 의 표시가 명령으로 나가는 길은 없다
    record = "-record" if kind == "report" and fixcmd == "record" else ""
    try:
        import conductor
        track = conductor.seat() is not None and not conductor.is_seat(os.getcwd())
    except Exception:
        track = False
    if track:
        if kind == "text":
            raise Done("blocked", "pr-merge-text", "🚫 차단됨: 머지 명령이 아닌 글에 머지 글자가 있다\n   긴 글은 파일(Write · -F/--body-file)로 넘긴다\n")
        if kind == "fix" and fixcmd:
            raise Done("blocked", "pr-merge-fix",
                       "🚫 차단됨: 머지 명령 꼴이 다르다 — %s\n   이 명령을 혼자 한 번의 Bash 호출로 다시 부른다: %s\n" % (why, fixcmd))
        raise Done("blocked", "pr-merge-report" + record,
                   "🚫 차단됨: 자동 머지 조건 미충족 — %s\n   머지하지 않고 판정 재료를 지휘에 보고한다 (ADR-042)\n" % why)
    raise Done("ask", "pr-merge" + record, body='{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask",'
               '"permissionDecisionReason":"PR 머지는 사람 확인 — 자동 머지 조건 미충족: %s (ADR-026 D5)"}}' % why)


# ── 검사 상한 · 운영 DB ──


def toplevel(path=None):
    r = run(["git"] + (["-C", path] if path else []) + ["rev-parse", "--show-toplevel"])
    return r.stdout.decode("utf-8", "surrogateescape").rstrip("\n") if r.returncode == 0 else ""


def named_repo(cmd):
    """명령이 `cd <경로> &&|;` 또는 `git -C <경로>` 로 시작하면 그 경로의 레포 (ADR-004, 2026-10-31).

    지휘 자리(하네스 없는 폴더)에서 다른 레포를 건드리는 명령이 가드를 지나가지 않게. 경로가 없거나 git 이 아니면 빈 값."""
    for line in cmd.split("\n"):
        m = CD_HEAD.match(line) or GIT_C_HEAD.match(line)
        if m:
            path = m.group(1)
            path = os.environ.get("HOME", "") + path[1:] if path.startswith("~") else path
            return toplevel(path) if os.path.isdir(path) else ""
    return ""


def check_busy(cmd, root):
    """검사 상한 (ADR-007, 2026-10-31): 직접 친 검사 명령은 이 머신에서 도는 검사가 상한(CLAUDE_VERIFY_MAX, 기본 2) 이상이면 막는다.

    명령은 바꾸지 않는다 — 바꿔 넣기(updatedInput)는 자동 승인이나 승인 창과 짝이라 쓰지 않는다. 세션이 하나면 닿지 않는다."""
    try:
        import verify_busy
        n = verify_busy.is_verify(root, cmd) and verify_busy.busy(root)
    except Exception:
        n = 0
    if n:
        raise Done("blocked", "verify-busy", "🚫 차단됨: 다른 세션 검사 %s개 중 — 30초 뒤 다시 실행\n"
                   "   사유: 검사 동시 실행 상한(CLAUDE_VERIFY_MAX, 기본 2). 여러 세션이 전체 검사를 동시에 돌리면 머신이 멈춘다 (ADR-007)\n" % n)


def has_prod_guard(config):
    """guard.prodDb 가 있거나, 설정을 읽지 못했거나, guard 가 객체가 아닌가. 못 읽은 설정의 답은 판정기가 정한다."""
    try:
        with open(config, encoding="utf-8") as f:
            guard = json.load(f)["guard"]
        return not isinstance(guard, dict) or "prodDb" in guard
    except KeyError:
        return False
    except Exception:
        return True


def check_prod(cmd, root):
    """운영 DB — 레포의 .claude/harness.json guard.prodDb 가 있을 때만 (2026-10-13). 판별은 prod_db.py:

    harness.json 에 적힌 위치(spring:<프로필> · env:<파일>:<키>)에서 호스트를 디스크로 읽는다. 값은 어디에도 옮기지 않는다.
      ① 운영 DB 를 가리키는 명령(호스트·그 값을 담은 변수 이름)에 쓰기 SQL·SQL 파일 실행 → 차단. 조회(SELECT)는 허용
      ② 운영을 가리키는 Spring 프로필(같은 호스트면 자동) · switches(Node) 로 실행 → 차단"""
    if not has_prod_guard(os.path.join(root, ".claude", "harness.json")):
        return
    r = run(["python3", os.path.join(LIB, "prod_db.py"), "check", root, cmd])
    said = r.stdout.decode("utf-8", "replace").rstrip("\n")
    title, bar, reason = said.partition("|")
    notice = "🚫 차단됨: %s\n   사유: %s\n" % (title, reason if bar else said)
    if r.returncode == 3 and said:  # 켠 레포의 설정이 깨졌다
        raise Done("blocked", "prodDb-config", notice)
    # 판별이 죽으면 막는다(fail-closed). 10-13 리뷰: 조용히 통과했다
    if r.returncode != 0:
        code = r.returncode if r.returncode > 0 else 128 - r.returncode
        raise Done("blocked", "prodDb-error", "🚫 차단됨: 운영 DB 가드 오류\n   사유: lib/prod_db.py 가 종료 코드 %s 로 죽었다 — 판별 못 한 명령은 통과시키지 않는다. "
                   "harness.json guard.prodDb 와 설정 파일을 확인한다\n" % code)
    if said:
        raise Done("blocked", "prodDb", notice)


# ── 차례 ──


def read_command(raw):
    """훅 입력에서 명령을 꺼낸다. 못 꺼내면 빈 글."""
    try:
        cmd = str(json.loads(raw.decode("utf-8-sig", "replace"), strict=False).get("tool_input", {}).get("command", ""))
    except (ValueError, AttributeError):
        return ""
    return re.sub("[\ud800-\udfff]", "\ufffd", cmd).replace("\0", "").rstrip("\n")


def judge(raw, place):
    """차례대로 본다. 막음 · 물음은 Done 으로 나온다. place[0] 에 훅 기록이 쓸 레포를 둔다."""
    cmd = read_command(raw)
    if not cmd:
        raise Done("noinput")
    check_patterns(cmd)
    check_pkill(cmd)
    bare = without_quotes(cmd)
    check_seat(bare)
    check_account(bare)
    check_status_script(cmd)
    detail = check_merge(cmd, bare)
    place[0] = named_repo(cmd)
    here = "" if place[0] else toplevel()
    try:
        folder = place[0] or here or os.getcwd()
    except OSError:  # 지금 폴더가 지워졌다. 여기서 죽으면 아래 판정까지 못 한다
        folder = ""
    check_busy(cmd, folder)
    # 머리 레포에 하네스가 없으면 cwd 레포로 다시 본다 — `git -C ../docs pull && ./gradlew bootRun …` 이 cwd 가드를 지나가지 않게(REVIEW 1회차)
    if not place[0] or not os.path.isfile(os.path.join(place[0], ".claude", "harness.json")):
        place[0] = here or toplevel()
    if place[0] and os.path.isfile(os.path.join(place[0], ".claude", "harness.json")):
        check_prod(cmd, place[0])
    raise Done("pass", detail)


def main():
    place = [""]
    try:
        judge(sys.stdin.buffer.read(), place)
    except Done as d:
        done = d
    if done.notice:
        sys.stderr.buffer.write(done.notice.encode("utf-8", "replace"))
        sys.stderr.flush()
    root = "" if re.search(r"[\t\n]", place[0]) else place[0]
    first = "\t".join(("danger", done.result, done.detail, root)) + "\n"
    sys.stdout.buffer.write((first + (done.body + "\n" if done.body else "")).encode("utf-8", "surrogateescape"))
    sys.stdout.flush()
    return 2 if done.result == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())
