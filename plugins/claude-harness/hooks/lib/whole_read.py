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
PLUGIN_HINTS = ("claude-harness root", "CLAUDE_PLUGIN_ROOT", "plugins/cache")   # 변수가 플러그인 폴더라는 글자
# 조각 나누는 공통 함수는 앞의 대입을 떼고 for · select 조각을 빈 낱말로 준다. 가린 글에서 그 자리를 찾아 앞에 표시를 붙인다
ASSIGN, LOOP = "__assign__", "__loop__"
MARK_AT = re.compile(r"(?:^|[;&|(\n])\s*(?:(?:then|do|else)\s+)?(?=(?:[A-Za-z_]\w*=|(for|select)\s))")
# 변수를 바꾸는 명령: 인자에 이름이 보이는 것은 그 이름만, 무엇을 바꾸는지 안 보이는 것은 기억한 대입을 모두 잊는다
CHANGERS = {"read", "unset", "declare", "typeset", "local", "readonly", "let", "mapfile", "readarray", "getopts", LOOP}
HIDDEN_CHANGERS = {"eval", "source", "."}
NAME_HEAD = re.compile(r"[A-Za-z_]\w*")
ASSIGN_WORD = re.compile(r"([A-Za-z_]\w*)=(.*)", re.S)
VAR_HEAD = re.compile(r"\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})(.*)", re.S)
SUB_HEAD = re.compile(r"\$\{SUB(\d+)\}")
ROOT_SUB = re.compile(r"\$\(\s*claude-harness root\s*(?:2>\s*/dev/null\s*)?\)")
COMMAND_SUB = re.compile(r"\$\([^()\n]*\)")
VAR_DOC = re.compile(r"\$[^/]*/(?:.*plugins/cache/[^/]+/claude-harness/[^/]+/)?((?:skills|agents|docs)/.+)", re.S)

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
    """명령 → [(낱말들, 뒤 구분자, 그 앞까지의 대입 {이름: 값})]와 명령 치환 원문들. 대입만 있는 조각과 export 만 센다."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import identifier_check as ic   # 셸일 때만 쓴다. 따옴표 · heredoc 가림과 조각 나누기는 공통 함수가 한다
    from worktree_session import UNRESOLVED, pieces
    # 명령 치환은 변수 하나처럼 다룬다. 따옴표 없이 쓰면 안의 공백에서 낱말이 갈리기 때문이다
    subs = []
    flat = COMMAND_SUB.sub(lambda m: subs.append(m.group(0)) or "${SUB%d}" % (len(subs) - 1), cmd.replace("\\\n", ""))
    for m in reversed(list(MARK_AT.finditer(ic.mask_quotes(flat)))):
        flat = f"{flat[:m.end()]}{LOOP if m.group(1) else ASSIGN} {flat[m.end():]}"
    out, known = [], {}
    for part in pieces(flat, cwd) or []:
        words, sets, changed = part.words, [], []
        unclear = False   # 무엇이 바뀌었는지 못 읽었다
        if words and words[0] == ASSIGN:
            k = 1
            while k < len(words) and ASSIGN_WORD.fullmatch(words[k]):
                k += 1
            unclear = UNRESOLVED in words[k:k + 1]
            sets, words = words[1:k], ic.strip_prefix(words[k:])
            if words:
                sets, changed = [], sets   # 명령 앞에 붙은 대입은 그 명령에만 걸린다. 배열 대입(이름=(…))도 이 꼴로 온다
        elif words and words[0] == "export":
            sets = words[1:]
        elif not words:
            unclear = True   # case · if 안의 대입처럼 공통 함수가 떼어 낸 것
        head = words[0] if words else ""
        if head in CHANGERS or (head == "printf" and "-v" in words):
            changed = changed + words[1:]
            unclear = unclear or UNRESOLVED in words
        elif head in HIDDEN_CHANGERS:
            unclear = True
        changed = changed + [w for w in words[:1] + sets if re.match(r"\w+\+=", w)]   # 이름+=값
        out.append((words, part.sep, dict(known)))
        # 앞의 값을 이어 쓰지 않는다. 잊은 이름은 대입이 없는 것으로 판정한다
        if unclear:
            known = {}
        for m in map(NAME_HEAD.match, changed):
            if m:
                known.pop(m.group(0), None)
        known.update(m.groups() for m in map(ASSIGN_WORD.fullmatch, sets) if m)
    return out, subs


def fill_var(arg, known, subs):
    """변수로 시작하는 인자를 앞의 대입으로 채운다 → ("path", 경로) · ("root", 플러그인 폴더 아래 경로) · ("unknown", "").
    글자를 옮겨 넣을 뿐 실행하지 않는다. 값에 다른 변수 · 그 밖의 명령 치환 · 별표가 있으면 모르는 것이다."""
    m = VAR_HEAD.fullmatch(arg)
    value = known.get(m.group(1) or m.group(2)) if m else None
    if value is None:
        return "unknown", ""
    sub = SUB_HEAD.match(value)
    literal = value[sub.end():] if sub else value
    if re.search(r"[$`*?\[]", literal) or (sub and not ROOT_SUB.fullmatch(subs[int(sub.group(1))])):
        return "unknown", ""
    return ("root" if sub else "path"), literal + m.group(3)


def judge_bash(ti, cwd, top):
    cmd = ti.get("command")
    if not isinstance(cmd, str) or not any(w in cmd for w in READERS):
        done("pass", "", top)
    project_rules(cwd)   # 껐거나 설정을 못 읽으면 여기서 Skip
    parts, subs = commands(cmd, cwd)
    from_plugin = any(h in cmd for h in PLUGIN_HINTS)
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
                kind, path = fill_var(a, known, subs)
                if kind == "root":
                    inside = path.lstrip("/")
                elif kind == "unknown":
                    m = VAR_DOC.fullmatch(a)
                    inside = m.group(1) if from_plugin and m else ""
                if kind != "path":   # 경로를 풀 수 없으니 뒤의 글자 꼴로만 본다
                    if matches(inside, INSTALLED_DOCS):
                        block_bash(name, SUB_HEAD.sub(lambda n: subs[int(n.group(1))], a), None, "-", top)
                    continue
            if path.startswith("~/"):
                path = os.path.expanduser(path)
            if moved and not os.path.isabs(path):
                continue
            path = os.path.normpath(os.path.join(cwd, path))
            hit, shown, size = whole_doc(path, cwd)
            if hit:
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
        f"셸 출력은 길면 앞부분만 보여서 cat 으로 읽어도 뒤가 빠진다.\n"
        f"대신 할 일: {todo} 줄 번호는 읽은 결과에 이미 있다.\n"
        f"여전히 되는 것: 파일 이름만 찾기(grep -l) · 수 세기(grep -c · wc) · 견주기(diff) · 옛 글 꺼내기(git show) · "
        f"고치기(sed -i) · 패턴 밖 파일 읽기.\n")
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
