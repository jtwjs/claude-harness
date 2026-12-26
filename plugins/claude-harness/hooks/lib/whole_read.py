#!/usr/bin/env python3
"""[whole-read] 판정 본체. whole-read.sh 가 부른다(하네스 레포 ADR-090).

입력: 표준 입력 훅 JSON(PreToolUse, tool_name Read · Grep · Bash).
설정(.claude/harness.json 의 hooks.wholeRead): 키 없음 · 빈 목록은 프로젝트 자리를 기본 패턴으로, 목록은 그 목록만 본다.
  false 는 끈 것이다(skip, 상세 off). 설치된 플러그인 글은 false 가 아니면 늘 본다.
출력: stdout 한 줄 `<결과>\t<상세>\t<git 최상위>`(기록용). 결과는 pass · skip · blocked. 빈 칸은 `-` 로 낸다
  (껍데기가 탭으로 나눌 때 이어진 탭이 하나로 합쳐져 칸이 밀리지 않게).
  막으면 stderr 에 알림을 쓰고 종료 2. 그 밖은 종료 0.
  막을 때 상세는 읽기 도구 `partial:<파일 바이트 수>` · 검색 도구 `grep:<파일 바이트 수>` ·
  셸 `bash:<읽는 명령>:<파일 바이트 수. 변수 경로면 ->` 다.
문제가 생기면(설정이 JSON 이 아님 · 키의 꼴이 다름 · 예외) 지나간다(skip, 상세 error). 표준 라이브러리만 쓴다.
"""
import functools
import json
import os
import re
import sys

PROJECT_DEFAULT = (".claude/references/**/*.md",)   # 프로젝트 자리의 기본 패턴(git 최상위 기준)
# 설치된 이 플러그인의 글: 실제 경로가 INSTALLED 꼴이고, 버전 폴더 아래 상대 경로가 INSTALLED_DOCS 가운데 하나다
INSTALLED = re.compile(r".*/plugins/cache/[^/]+/claude-harness/[^/]+/(.+)", re.S)
INSTALLED_DOCS = ("skills/**/*.md", "agents/*.md", "docs/**/*.md")
CONFIG = os.path.join(".claude", "harness.json")

# 셸: 글을 읽는 명령. whole-read.sh 의 빠른 길이 같은 낱말을 적으니 바꾸면 거기도 바꾼다
READERS = {"cat", "head", "tail", "less", "more", "bat", "nl", "sed", "awk", "grep", "egrep", "fgrep", "rg"}
FINDERS = {"grep", "egrep", "fgrep", "rg"}
# 지나가는 옵션: 고쳐 쓰기 · 자리나 수만 내기
SED_PASS = {"i", "--in-place"}
FIND_PASS = {"l", "L", "c", "q", "--files-with-matches", "--files-without-match", "--count", "--quiet"}
PATTERN_OPTS = {"e", "f", "--regexp", "--file"}   # 있으면 찾을 낱말이 옵션으로 왔다
# 값을 받는 옵션. 값이 떨어져 있으면 다음 낱말이 값이라 경로로 세지 않는다
SHORT_VALUE = {"sed": "ef", "rg": "efmABCgtTrMjEd", "grep": "efmABCdD", "egrep": "efmABCdD", "fgrep": "efmABCdD"}
LONG_VALUE = {"--regexp", "--file", "--after-context", "--before-context", "--context", "--max-count", "--include",
              "--exclude", "--exclude-dir", "--glob", "--iglob", "--type", "--type-not", "--replace"}
# 변수를 바꿀 수 있는 글자. 하나라도 있으면 변수로 시작하는 경로는 판정하지 않는다. 자리가 읽기 앞인지 뒤인지도 안 본다
VAR_CHANGE = re.compile(
    r"(?<![\w./=-])(?:for|while|until|if|case|select|function|eval|source|read|unset|local|declare|typeset|export|"
    r"readonly|let|mapfile|readarray|getopts|trap|alias|printf\s+-v\w*)(?![\w./=-])"
    r"|(?:^|[;&|\n])\s*\.\s|(?<!\$)\{|\(|\w\+=|\w\[.*?\]=")
VAR_MAX = 5000   # 이보다 긴 명령(글자 수)도 변수를 풀지 않는다. 위 식은 길이의 제곱으로 느려질 수 있다
COMMENT = re.compile(r"(?:^|[\s;&|()])#")   # 가림 함수는 주석을 몰라, 주석의 아포스트로피 사이를 따옴표로 가린다. 원문에서 본다
# 변수가 아니라 글자인 $. 따옴표를 벗기면 변수와 같아 보인다: \$p · '$'p · $'p' (작은따옴표 안의 $p 는 commands 가 본다)
PLAIN_DOLLAR = re.compile(r"\\\$|\$\\|\$['\"]+[\w{]")
ANY_ASSIGN = re.compile(r"(?:^|[\s;&|])([A-Za-z_]\w*)=")
# 조각 나누는 공통 함수는 앞의 대입을 떼어 버린다. 대입만 있는 조각을 가린 글에서 찾아 앞에 표시를 붙인다
ASSIGN = "__assign__"
ASSIGN_AT = re.compile(r"(?:^|[;\n]|&&|\|\|)[ \t]*(?=[A-Za-z_]\w*=[^\s;&|<>]*"
                       r"(?:[ \t]+[A-Za-z_]\w*=[^\s;&|<>]*)*[ \t]*(?:$|[;\n]|&&|\|\|))")
ASSIGN_WORD = re.compile(r"([A-Za-z_]\w*)=(.*)", re.S)
VAR_HEAD = re.compile(r"\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})(.*)", re.S)
SUB_HEAD = re.compile(r"\$\{SUB(\d+)\}")
ROOT_SUB = re.compile(r"\$\(\s*claude-harness root\s*(?:2>\s*/dev/null\s*)?\)")
COMMAND_SUB = re.compile(r"\$\([^()\n]*\)")
# 다 보이는 cat: 셸 출력 한도 안이면 cat 으로 읽어도 뒤가 안 빠진다
SHOWN_ONLY = {"cat", "cd", "echo"}   # 이 셋만 있는 명령이어야 한다. 다른 명령은 얼마나 낼지 모른다
LIMIT_KEY = "bashOutputMaxChars"
LIMIT_ENV = "BASH_MAX_OUTPUT_LENGTH"
LIMIT_DEFAULT = 30000
LIMIT_MIN, LIMIT_MAX = 4000, 128000
MANAGED = "/Library/Application Support/ClaudeCode/managed-settings.json"
WHY = "이 글은 통째로 읽는 프롬프트 글이다. 일부만 보면 나머지에 있는 조건을 놓친다."   # 세 알림의 첫 줄에 붙는 까닭


class Skip(Exception):
    """판정하지 않고 지나간다. 글자는 기록의 상세(off · error)다."""


def done(result, detail="", top="", code=0):
    print(f"{result}\t{detail or '-'}\t{top or '-'}")
    sys.exit(code)


def number(v):
    if isinstance(v, bool):
        return None
    return v if isinstance(v, (int, float)) else None   # 숫자가 아니면(글자 "50" 포함) 없는 것으로 본다


def git_top(start):
    """`.git`(폴더 또는 worktree 의 파일)이 있는 가장 가까운 위 폴더. 없으면 None. git 을 부르지 않는다."""
    p = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(p, ".git")):
            return p
        parent = os.path.dirname(p)
        if parent == p:
            return None
        p = parent


def pattern_re(pat):
    """레포 기준 패턴 → 정규식. `**` 는 깊이를 가리지 않고, `*` · `?` 는 한 칸 안에서만 맞는다."""
    out, i = [], 0
    while i < len(pat):
        if pat.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif pat[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    return re.compile("".join(out))


def matches(rel, pats):
    return any(pattern_re(p).fullmatch(rel) for p in pats)


@functools.lru_cache(maxsize=None)
def project_rules(cwd):
    """지금 폴더의 (git 최상위, 프로젝트 자리 패턴). 설정이 없거나 git 밖이면 패턴이 빈다. 껐거나 못 읽으면 Skip."""
    top = git_top(cwd)
    if not top or not os.path.isfile(os.path.join(top, CONFIG)):
        return top, ()
    try:
        with open(os.path.join(top, CONFIG), encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        raise Skip("error")
    hooks = cfg.get("hooks", {}) if isinstance(cfg, dict) else None
    if not isinstance(hooks, dict):
        raise Skip("error")
    pats = hooks.get("wholeRead", [])
    if pats is False:
        raise Skip("off")
    if not isinstance(pats, list) or not all(isinstance(p, str) for p in pats):
        raise Skip("error")
    return top, tuple(pats) or PROJECT_DEFAULT


def whole_doc(path, cwd):
    """이 경로가 통째로 읽을 글인가 → (걸리는가, 보여 줄 경로, 파일 바이트 수). path 는 절대 경로다. 껐거나 설정을 못 읽으면 Skip."""
    top, pats = project_rules(cwd)
    real = os.path.realpath(path)   # 링크는 실제 경로로 푼다
    if not os.path.isfile(real):
        return False, path, 0
    if top and real.startswith(top + os.sep):
        rel = os.path.relpath(real, top).replace(os.sep, "/")
        if matches(rel, pats):
            return True, rel, os.path.getsize(real)
    m = INSTALLED.fullmatch(real.replace(os.sep, "/"))
    if m and matches(m.group(1), INSTALLED_DOCS):
        return True, path, os.path.getsize(real)
    return False, path, 0


def count_lines(path):
    with open(path, "rb") as f:
        body = f.read()
    return body.count(b"\n") + (1 if body and not body.endswith(b"\n") else 0)


def judge_read(ti, cwd, top):
    offset, limit = number(ti.get("offset")), number(ti.get("limit"))
    fp = ti.get("file_path")
    if limit is None or not isinstance(fp, str) or not fp:
        done("pass", "", top)   # limit 이 없으면 끝까지 읽는다(offset 만 준 이어 읽기 포함)
    path = os.path.join(cwd, fp)   # fp 가 절대 경로면 그대로다
    hit, shown, size = whole_doc(path, cwd)
    if not hit:
        done("pass", "", top)
    if (offset is None or offset <= 1) and limit >= count_lines(path):
        done("pass", "", top)   # 정한 범위가 파일 전체를 덮는다
    sys.stderr.write(
        f"[whole-read] 막음: {shown} 를 offset={'없음' if offset is None else offset} · limit={limit} 으로 잘라 읽으려 했다. "
        f"{WHY}\n"
        f"대신 할 일: 읽기 도구로 같은 경로를 limit 없이 읽는다. 한 번에 다 안 나오면 offset만 주고 이어 읽는다. "
        f"줄 번호는 통째로 읽은 결과에 이미 있다.\n"
        f"여전히 되는 것: 이 글의 이름 · 있는지 · 줄 수를 보는 것, 고치는 것, 패턴 밖 파일을 잘라 읽는 것. "
        f"끄는 것은 사람이 정한다(프로젝트 설정의 hooks.wholeRead 를 false 로).\n")
    done("blocked", f"partial:{size}", top, 2)


def judge_grep(ti, cwd, top):
    path = ti.get("path")
    if ti.get("output_mode") != "content" or not isinstance(path, str) or not path:
        done("pass", "", top)   # 파일 이름 · 개수만 내거나 대상이 글 하나가 아니다
    hit, shown, size = whole_doc(os.path.join(cwd, path), cwd)
    if not hit:
        done("pass", "", top)   # 폴더도 여기로 온다
    sys.stderr.write(
        f"[whole-read] 막음: {shown} 의 내용을 검색 도구로 잘라 내려 했다. {WHY}\n"
        f"대신 할 일: 읽기 도구로 이 경로를 limit 없이 읽는다. 줄 번호는 통째로 읽은 결과에 이미 있다.\n"
        f"여전히 되는 것: 파일 이름만 찾기(output_mode files_with_matches) · 개수 세기(count) · 폴더를 대상으로 한 검색.\n")
    done("blocked", f"grep:{size}", top, 2)


def split_args(name, args):
    """인자 → (옵션 글자와 긴 이름의 집합, 옵션이 아닌 인자들). 묶은 짧은 옵션은 글자마다 센다. `--` 뒤는 옵션이 아니다."""
    takes_value = SHORT_VALUE.get(name, "")
    opts, rest, it = set(), [], iter(args)
    for a in it:
        if a == "--":
            rest.extend(it)
        elif a.startswith("--"):
            long_name, eq, _ = a.partition("=")
            opts.add(long_name)
            if not eq and long_name in LONG_VALUE:
                next(it, None)
        elif a.startswith("-") and a != "-":
            for k, c in enumerate(a[1:], 2):
                opts.add(c)
                if c in takes_value:
                    if k == len(a):
                        next(it, None)
                    break
        else:
            rest.append(a)
    return opts, rest


def doc_args(name, args):
    """글 경로로 판정할 인자. 자리나 수만 내는 명령 · 고쳐 쓰는 명령이면 비운다. 별표가 든 인자는 뺀다."""
    opts, rest = split_args(name, args)
    if name == "sed" and opts & SED_PASS:
        return []
    if name in FINDERS:
        if not opts & PATTERN_OPTS:
            rest = rest[1:]   # 첫 인자는 찾을 낱말이다
        if opts & FIND_PASS or len(rest) != 1:
            return []   # 여러 곳을 보면 자리를 찾는 일이다. 검색 도구도 파일 하나일 때만 막는다
    return [a for a in rest if not re.search(r"[*?\[]", a)]


def commands(cmd, cwd):
    """명령 → [(낱말들, 뒤 구분자, 그 앞의 대입 {이름: 값})]와 명령 치환 원문들. 변수가 바뀔 수 있으면 대입은 늘 빈다."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from shell_parse import mask_quotes   # 셸일 때만 쓴다. 따옴표 · heredoc 가림과 조각 나누기는 공통 함수가 한다
    from worktree_session import pieces
    # 명령 치환은 변수 하나처럼 다룬다. 따옴표 없이 쓰면 안의 공백에서 낱말이 갈리기 때문이다
    subs = []
    flat = COMMAND_SUB.sub(lambda m: subs.append(m.group(0)) or "${SUB%d}" % (len(subs) - 1), cmd.replace("\\\n", ""))
    masked = mask_quotes(flat)
    names = ANY_ASSIGN.findall(masked)
    single = "".join(flat[m.start():m.end()] for m in re.finditer(r"'[^']*'", masked))   # 가린 글에는 바깥 따옴표만 남는다
    if (len(cmd) <= VAR_MAX and not COMMENT.search(cmd) and not PLAIN_DOLLAR.search(flat)
            and not VAR_CHANGE.search(masked) and len(names) == len(set(names))
            and not set(names) & set(re.findall(r"\$\{?(\w+)", single))):
        for m in reversed(list(ASSIGN_AT.finditer(masked))):
            flat = f"{flat[:m.end()]}{ASSIGN} {flat[m.end():]}"
    out, known = [], {}
    for part in pieces(flat, cwd) or []:
        out.append((part.words, part.sep, dict(known)))
        if part.words and part.words[0] == ASSIGN:
            known.update(m.groups() for m in map(ASSIGN_WORD.fullmatch, part.words[1:]) if m)
    return out, subs


def fill_var(arg, known, subs):
    """$ 로 시작하는 인자 → (플러그인 폴더 아래인가, 이어 붙인 경로). 못 풀면 (False, "").
    앞의 대입에 적힌 글자를 옮겨 넣을 뿐 실행하지 않는다. 명령 치환은 `claude-harness root` 만 안다."""
    m = VAR_HEAD.fullmatch(arg)
    name = m and (m.group(1) or m.group(2))
    if name in known:
        arg = known[name] + m.group(3)
    sub = SUB_HEAD.match(arg)
    if sub and ROOT_SUB.fullmatch(subs[int(sub.group(1))]):
        arg = arg[sub.end():]
    else:
        sub = None
    return (False, "") if re.search(r"[$`*?\[]", arg) else (bool(sub), arg)


def output_limit(project):
    """셸 출력 한도(글자 수). 처음 나온 값을 쓴다. 설정 파일이 깨졌거나 값이 범위 밖이면 None 이고, 부르는 쪽이 막는다."""
    user = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    files = [MANAGED]
    if project:
        files += [os.path.join(project, ".claude", n) for n in ("settings.local.json", "settings.json")]
    value = None
    for path in files + [os.path.join(user, "settings.json")]:
        try:
            with open(path, encoding="utf-8") as f:
                cfg = json.load(f)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except (OSError, ValueError):
            return None
        if not isinstance(cfg, dict):
            return None
        if LIMIT_KEY in cfg:
            value = cfg[LIMIT_KEY]
            break
    else:
        text = os.environ.get(LIMIT_ENV)
        if text is None:
            return LIMIT_DEFAULT
        value = int(text) if re.fullmatch(r"[0-9]{1,9}", text) else None
    return value if type(value) is int and LIMIT_MIN <= value <= LIMIT_MAX else None


def width(text):
    """글자 수. 두 칸으로 세는 도구가 있어 이모지처럼 큰 글자는 둘로 센다(더 막는 쪽)."""
    return len(text) + sum(c > "\uffff" for c in text)


def shown_chars(cmd, cwd, limit):
    """cat · cd · echo 뿐인 명령이 낼 글자 수. 다른 것이 섞였거나 실패할 명령이면 None."""
    from shell_parse import mask_quotes, shlex_words
    cmd = cmd.replace("\\\n", "")
    masked = mask_quotes(cmd)
    # 주석의 아포스트로피는 뒤의 명령을 가린다. 따옴표 안의 ~ 는 셸이 펼치지 않는다
    if (re.search(r"[$`]|['\"\\]~", cmd) or COMMENT.search(cmd)
            or re.search(r"[<>|&(){}*?\[]", masked.replace("&&", "\n"))):
        return None
    total, base, start = 0, cwd, 0
    for m in re.finditer(r"&&|[;\n]|$", masked):
        words = shlex_words(cmd[start:m.start()])
        start = m.end()
        if words == []:
            continue
        if not words or words[0] not in SHOWN_ONLY:
            return None
        name, args = words[0], words[1:]
        if name == "echo":
            if any(a.startswith("~") for a in args):
                return None
            total += width(" ".join(args)) + 1
            continue
        if not args or any(a.startswith("-") or re.search(r"[*?\[]", a) for a in args):
            return None
        args = [os.path.expanduser(a) for a in args]
        if name == "cd":
            base = os.path.normpath(os.path.join(base, args[0]))   # 셸은 링크를 풀지 않은 경로로 .. 을 따라간다
            if len(args) != 1 or not os.path.isdir(base):
                return None
            continue
        for a in args:
            path = os.path.join(os.path.realpath(base), a)
            if not os.path.isfile(path) or os.path.getsize(path) > limit * 4:   # 한 글자는 많아야 4바이트다
                return None
            with open(path, encoding="utf-8", newline="") as f:
                total += width(f.read())
    return total


def all_shown(cmd, cwd):
    """명령 전체가 다 보이는 cat 인가. 확인하지 못하면 아니다 — 여기서 난 오류로 막을 것이 지나가지 않게 한다."""
    try:
        limit = output_limit(os.environ.get("CLAUDE_PROJECT_DIR") or git_top(cwd))
        chars = limit and shown_chars(cmd, cwd, limit)
        return bool(limit) and chars is not None and chars <= limit
    except Exception:
        return False


def judge_bash(ti, cwd, top):
    cmd = ti.get("command")
    if not isinstance(cmd, str) or not any(w in cmd for w in READERS):
        done("pass", "", top)
    project_rules(cwd)   # 껐거나 설정을 못 읽으면 여기서 Skip
    parts, subs = commands(cmd, cwd)
    moved = False   # cd 뒤에는 지금 폴더를 모르는 것으로 두고 절대 경로만 본다
    for i, (words, sep, known) in enumerate(parts):
        name = os.path.basename(words[0]) if words else ""
        moved = moved or name in ("cd", "pushd", "popd")
        if name not in READERS:
            continue
        after = parts[i + 1][0] if sep in ("|", "|&") and i + 1 < len(parts) else []
        if after and os.path.basename(after[0]) == "wc":
            continue
        for a in doc_args(name, words[1:]):
            path = a
            if a.startswith("$"):
                in_plugin, path = fill_var(a, known, subs)
                if in_plugin and matches(path.lstrip("/"), INSTALLED_DOCS):   # $ 가 있어 다 보이는 cat 이 아니다
                    block_bash(name, SUB_HEAD.sub(lambda n: subs[int(n.group(1))], a), None, "-", top)
                if in_plugin or not path:
                    continue
            if path.startswith("~/"):
                path = os.path.expanduser(path)
            if moved and not os.path.isabs(path):
                continue
            path = os.path.normpath(os.path.join(cwd, path))
            hit, shown, size = whole_doc(path, cwd)
            if hit:
                if all_shown(cmd, cwd):
                    done("pass", "", top)
                block_bash(name, shown, path, size, top)
    done("pass", "", top)


def block_bash(name, shown, path, size, top):
    """막고 끝낸다. path 가 None 이면 변수 경로라 풀 수 없는 것이다."""
    if path:
        todo = f"읽기 도구로 {path} 를 limit 없이 통째로 읽는다."
    else:
        # 셸 변수는 다음 셸 호출에 남지 않아 echo 만 치면 빈 값이 나온다
        also = "" if shown.startswith("$(") else "(변수를 정한 대입도 같이 친다)"
        todo = f'echo "{shown}" 로 경로를 본 뒤{also}, 나온 경로를 읽기 도구로 limit 없이 통째로 읽는다.'
    sys.stderr.write(
        f"[whole-read] 막음: {name} 으로 {shown} 를 셸에서 읽으려 했다. {WHY} "
        f"셸 출력은 길면 앞부분만 보여서 한도를 넘으면 cat 으로 읽어도 뒤가 빠진다.\n"
        f"대신 할 일: {todo} 줄 번호는 읽은 결과에 이미 있다.\n"
        f"여전히 되는 것: 파일 이름만 찾기(grep -l) · 수 세기(grep -c · wc) · 견주기(diff) · 옛 글 꺼내기(git show) · "
        f"고치기(sed -i) · 패턴 밖 파일 읽기 · "
        f"cat만으로 다 보이게 읽기(cd · echo는 같이 있어도 된다. 글자 수의 합이 출력 한도 안일 때).\n")
    done("blocked", f"bash:{name}:{size}", top, 2)


JUDGES = {"Read": judge_read, "Grep": judge_grep, "Bash": judge_bash}


def judge(data):
    judge_tool = JUDGES.get(data.get("tool_name"))
    if not judge_tool or not isinstance(data.get("tool_input"), dict):
        done("pass")
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isdir(cwd):
        cwd = os.getcwd()
    top = git_top(cwd) or ""
    try:
        judge_tool(data["tool_input"], cwd, top)
    except Skip as e:
        done("skip", str(e), top)


if __name__ == "__main__":
    try:
        data = json.loads(sys.stdin.read())
        if not isinstance(data, dict):
            done("pass")
        judge(data)
    except SystemExit:
        raise
    except Exception:  # 훅은 문제가 생기면 지나간다
        print("skip\terror\t-")
        sys.exit(0)
