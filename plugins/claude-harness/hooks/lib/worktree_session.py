"""워크트리 세션 판별 · 안 폴더 · 워크트리 종류 · 경로 풀기 · 명령 조각 · 변수 풀기(ADR-064 · ADR-117).
worktree_guard.py · commit_sweep.py · whole_read.py 가 쓴다. 변수 풀기는 pieces(expand=True) 로 부를 때만 한다.

표준 라이브러리만 쓴다. git 이 실패하면 None · 빈 목록을 돌려주고, 부르는 쪽이 통과시킨다(결정 9).
"""
import os
import re
import shlex
import subprocess
import sys
from collections import namedtuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import identifier_check as ic  # noqa: E402  mask_quotes · _heredoc_delim · strip_prefix 를 가져다 쓴다(고치지 않는다)

# 명령 조각: 기준 폴더(풀 수 없는 cd 뒤면 None) · 낱말(앞말 뗌) · 리다이렉트 쓰기 대상 · 뒤 구분자 · 리다이렉트마다의 기준 폴더
Piece = namedtuple("Piece", "base words redirects sep redirect_bases")
UNRESOLVED = "$?"  # 따옴표를 못 푼 낱말 자리. resolve 가 None 을 돌려준다
PHASE_SEP = "--"  # phase 브랜치는 <부모 브랜치>--<phase> 다. 「-」 하나는 같은 역할의 다른 PR 브랜치다
SHARED_NAME = re.compile(r"(?:^|-)shared$|-shared-tmp-.+$")


def _git(args, cwd):
    try:
        r = subprocess.run(["git", "-C", cwd] + args, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return r.stdout


def _base(data):
    base = os.environ.get("CLAUDE_PROJECT_DIR") or ""
    if not base and isinstance(data, dict):
        cwd = data.get("cwd")
        base = cwd if isinstance(cwd, str) else ""
    return base or os.getcwd()


def session_root(data):
    """기준 폴더가 링크된 워크트리면 그 워크트리 꼭대기 실제 경로, 아니면 None."""
    out = _git(["rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir", "--show-toplevel"],
               _base(data))
    if out is None:
        return None
    lines = out.splitlines()
    if len(lines) < 3 or not lines[2]:
        return None
    if os.path.realpath(lines[0]) == os.path.realpath(lines[1]):
        return None
    return os.path.realpath(lines[2])


def worktrees(root):
    """같은 레포의 워크트리 [(실제 경로, 브랜치 또는 None)]. 첫 항목이 본 클론이다. git 이 실패하면 빈 목록."""
    out = _git(["worktree", "list", "--porcelain"], root)
    wts = []
    for line in (out or "").splitlines():
        if line.startswith("worktree "):
            wts.append((os.path.realpath(line[len("worktree "):]), None))
        elif line.startswith("branch refs/heads/") and wts:
            wts[-1] = (wts[-1][0], line[len("branch refs/heads/"):])
    return wts


def _is_phase_of(branch, parent):
    return bool(branch and parent) and branch.startswith(parent + PHASE_SEP)


def inside_roots(root):
    """세션 워크트리 + 그 phase 워크트리(본 클론은 뺀다). 모두 실제 경로.
    세션 워크트리에 브랜치가 없으면 세션 워크트리만이다(ADR-117)."""
    root = os.path.realpath(root)
    wts = worktrees(root)
    mine = dict(wts).get(root)
    return [root] + [p for p, b in wts[1:] if p != root and _is_phase_of(b, mine)]


def worktree_kind(path, wts):
    """워크트리 종류: main · phase · temp · role. 어느 것도 아니면 None. wts 는 worktrees() 의 결과다.
    phase 는 브랜치만, temp 와 role 은 폴더 이름만 본다."""
    path = os.path.realpath(path)
    if not wts or path not in dict(wts):
        return None
    if path == wts[0][0]:
        return "main"
    branch = dict(wts)[path]
    if any(_is_phase_of(branch, b) for p, b in wts if p != path):
        return "phase"
    head = os.path.basename(wts[0][0]) + "-"
    name = os.path.basename(path)
    if not name.startswith(head) or name == head:
        return None
    return "temp" if re.search(r".-tmp-.", name[len(head):]) else "role"


def is_shared(path, wts):
    """shared 워크트리 · 그 임시 워크트리 · 그 둘의 phase 워크트리면 True. wts 는 worktrees() 의 결과다."""
    path = os.path.realpath(path)
    shared = [(p, b) for p, b in wts[1:] if SHARED_NAME.search(os.path.basename(p))]
    branch = dict(wts[1:]).get(path)
    return any(p == path or _is_phase_of(branch, b) for p, b in shared)


def in_job_tmp(path):
    """실제 경로 path 가 홈의 .claude/jobs/<작업>/tmp 이거나 그 아래면 True. .claude 의 다른 자리는 아니다."""
    home = os.environ.get("HOME") or ""
    if not home:
        return False
    jobs = os.path.realpath(os.path.join(home, ".claude", "jobs"))
    if not path.startswith(jobs + os.sep):
        return False
    parts = path[len(jobs) + 1:].split(os.sep)
    return len(parts) >= 2 and parts[1] == "tmp"


def resolve(path, base):
    """~ 펼침 → base 기준 이음 → 정규화 → 실제 경로. $ · 백틱이 든 낱말은 풀 수 없어 None.
    base 가 None(기준 폴더 모름)이면 상대 경로도 None 이다."""
    if not isinstance(path, str) or not path or "$" in path or "`" in path:
        return None
    if path == "~" or path.startswith("~/"):
        home = os.environ.get("HOME") or ""
        if not home:
            return None
        path = home + path[1:]
    elif path.startswith("~"):
        return None
    if not os.path.isabs(path):
        if base is None:
            return None
        path = os.path.join(base, path)
    return os.path.realpath(os.path.normpath(path))


def under(path, roots):
    """실제 경로 path 가 roots 중 하나와 같거나 그 아래면 True."""
    for r in roots:
        if not r:
            continue
        if path == r or path.startswith(r.rstrip(os.sep) + os.sep):
            return True
    return False


def _unquote(w):
    """원문 낱말 하나 → 따옴표를 푼 글. 낱말이 둘로 갈리거나 못 풀면 UNRESOLVED."""
    try:
        t = shlex.split(w, comments=False, posix=True)
    except ValueError:
        return UNRESOLVED
    if len(t) == 1:
        return t[0]
    return "" if not t else UNRESOLVED


def _expand(w, known, assign=False):
    """원문 낱말의 $이름 · ${이름} · 맨 앞 ~ 를 known(이름 → 값, 모름은 None)으로 푼 글. 못 풀면 None.
    작은따옴표 안과 역슬래시 뒤의 $ 는 글자로 남는다(resolve 가 판정하지 않는다). assign 은 대입의 값이라 낱말이 갈리지 않는다."""
    out, i, n, dq, used = [], 0, len(w), False, False
    if w == "~" or w.startswith("~/"):
        home = known["HOME"] if "HOME" in known else os.environ.get("HOME")
        if not home:
            return None
        out.append(home)
        i = 1
    while i < n:
        c = w[i]
        if c == "'" and not dq:
            e = w.find("'", i + 1)
            if e < 0:
                return None
            out.append(w[i + 1:e])
            i = e + 1
        elif c == '"':
            dq = not dq
            i += 1
        elif c == "\\" and i + 1 < n:
            if w[i + 1] != "\n":
                out.append(w[i + 1] if not dq or w[i + 1] in '$`"\\' else w[i:i + 2])
            i += 2
        elif c == "`":
            return None
        elif c == "$":
            mt = VAR_USE.match(w, i)
            value = known.get(mt.group(1) or mt.group(2)) if mt else None
            if value is None or (not dq and not assign and re.search(r"[\s*?\[]", value)):
                return None
            out.append(value)
            used = True
            i = mt.end()
        else:
            out.append(c)
            i += 1
    text = "".join(out)
    # 따옴표 안이나 변수 값에서 온 ~ 는 셸이 펼치지 않는다. resolve 가 홈으로 읽지 않게 못 푼 것으로 둔다
    if dq or (text.startswith("~") and not assign and (used or "HOME" in known)):
        return None
    return text


def _word(w, known):
    """원문 낱말 → 따옴표와 변수를 푼 글. known 이 None 이면 변수를 풀지 않는다. 풀 변수가 없는 낱말은 _unquote 그대로다."""
    if known is None or not ("$" in w or ("HOME" in known and "~" in w)):
        return _unquote(w)
    text = _expand(w, known)
    if text is not None:
        return text
    text = _unquote(w)
    return text if "$" in text or "`" in text else UNRESOLVED


VAR_USE = re.compile(r"\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})", re.A)
NAME = re.compile(r"[A-Za-z_]\w*", re.A)
PLAIN_ASSIGN = re.compile(r"([A-Za-z_]\w*)=", re.A)
ANY_ASSIGN = re.compile(r"([A-Za-z_]\w*)(?:\[[^\]]*\])?\+?=", re.A)
DEFAULT_ASSIGN = re.compile(r"\$\{([A-Za-z_]\w*):?=", re.A)  # ${이름:=값}
NAME_SETTERS = {"read", "mapfile", "readarray", "getopts", "printf", "unset", "local", "declare", "typeset", "let"}
SHELL_OWNED = {"PWD", "OLDPWD"}  # cd 가 바꾼다
BLOCK_OPEN = {"if", "while", "until", "for", "select", "case", "{"}
BLOCK_CLOSE = {"fi", "done", "esac", "}"}


class _Vars:
    """명령 안의 대입을 글 순서대로 따른다(ADR-117). known: 이름 → 값 또는 None(호출 끝까지 모름).
    대입으로 보는 것은 조각 하나가 통째로 「이름=값」인 것뿐이다. 실제로 대입됐는지 모르는 자리는 모름으로 둔다(덜 막기)."""

    def __init__(self):
        self.known, self.depth, self.opaque = {}, 0, False

    def follow(self, raw, text, plain, nested, before, after):
        """raw: 원문 낱말 · text: 조각 원문 · plain: 앞말을 뗀 명령 낱말 · nested: 서브셸 안이거나 괄호 짝을 모름
        before · after: 앞뒤 구분자."""
        heads = [_unquote(w) for w in raw]
        while heads and heads[0] in BLOCK_CLOSE:
            self.depth = max(0, self.depth - 1)
            heads = heads[1:]
        # 「이름() {」 은 괄호가 지워져 「이름 {」 로 온다
        self.depth += sum(1 for i, w in enumerate(heads) if w in BLOCK_OPEN
                          and (w == "{" or all(h in KEYWORDS for h in heads[:i])))
        whole = PLAIN_ASSIGN.match(raw[0]) if len(raw) == 1 and text.strip() == raw[0] else None
        if whole:
            name = whole.group(1)
            sure = not (nested or self.depth or self.opaque or name in SHELL_OWNED
                        or before in ("||", "|", "|&") or after in ("|", "|&", "&")
                        or (before == "&&" and name in self.known))
            if name in self.known and self.known[name] is None:
                sure = False
            self.known[name] = _expand(raw[0][whole.end():], self.known, assign=True) if sure else None
        else:
            for w in raw:
                mt = ANY_ASSIGN.match(w)
                if mt:
                    self.known[mt.group(1)] = None
        for mt in DEFAULT_ASSIGN.finditer(text):
            self.known[mt.group(1)] = None
        names = []
        if "((" in text:
            names += NAME.findall(text)
        if "for" in heads or "select" in heads:
            k = next(i for i, w in enumerate(heads) if w in ("for", "select"))
            names += heads[k + 1:k + 2]
        if plain and plain[0] in NAME_SETTERS:
            names += plain[1:]
        for w in names:
            if NAME.fullmatch(w):
                self.known[w] = None
        if plain and plain[0] in ("eval", "source", "."):
            self.opaque = True
            self.known = dict.fromkeys(self.known)


def _split(m):
    """가린 글에서 && · || · ; · | · & · 줄바꿈 자리 → [(시작, 끝, 구분자)]. >| · &> · >& · <& 는 구분자가 아니다."""
    out, start, i, n = [], 0, 0, len(m)
    while i < n:
        c = m[i]
        w = 0
        if m.startswith("&&", i) or m.startswith("||", i):
            w = 2
        elif c in ";\n":
            w = 1
        elif c == "|":
            if not (i > 0 and m[i - 1] == ">"):
                w = 2 if m.startswith("|&", i) else 1
        elif c == "&":
            if not ((i + 1 < n and m[i + 1] == ">") or (i > 0 and m[i - 1] in "<>")):
                w = 1
        if w:
            out.append((start, i, m[i:i + w]))
            i += w
            start = i
        else:
            i += 1
    out.append((start, n, ""))
    return out


def _scan(o, m):
    """조각 원문 o · 가린 조각 m(같은 길이) → (원문 낱말 목록, 리다이렉트 쓰기 대상의 [(자리, 원문)])."""
    words, redirs, cur, i, n = [], [], None, 0, len(m)
    while i < n:
        c = m[i]
        if c in " \t\n":
            if cur is not None:
                words.append(o[cur:i])
                cur = None
            i += 1
            continue
        if c in "<>" or (c == "&" and i + 1 < n and m[i + 1] == ">"):
            if cur is not None:
                w = o[cur:i]
                if not w.isdigit():  # 2> 의 2 는 낱말이 아니다
                    words.append(w)
                cur = None
            if c == "&":
                op = "&>>" if m.startswith("&>>", i) else "&>"
            elif c == ">":
                op = next(x for x in (">>", ">|", ">&", ">") if m.startswith(x, i))
            else:
                op = next(x for x in ("<<<", "<<", "<>", "<&", "<") if m.startswith(x, i))
            i += len(op)
            if op == "<<":
                d = ic._heredoc_delim(o, i)
                if d is not None:
                    i = d[2]
                    continue
            while i < n and m[i] in " \t":
                i += 1
            s = i
            while i < n and m[i] not in " \t\n<>":
                i += 1
            target = o[s:i]
            if not target:
                continue
            if op in (">", ">>", ">|", "&>", "&>>") or (op == ">&" and not target.isdigit() and target != "-"):
                redirs.append((s, target))
            continue
        if cur is None:
            cur = i
        i += 1
    if cur is not None:
        words.append(o[cur:])
    return words, redirs


def _unclosed_heredoc(cmd, masked):
    """가려지지 않은 자리의 <<끝표시 마다 끝표시 줄이 뒤에 없으면 True."""
    for mt in re.finditer(r"<<", cmd):
        k = mt.start()
        if masked[k] == "Q" or (k > 0 and cmd[k - 1] == "<") or cmd.startswith("<<<", k):
            continue
        d = ic._heredoc_delim(cmd, mt.end())
        if d is None:
            continue
        delim, _dash, end = d
        lines = cmd[end:].split("\n")[1:]
        if not any(l.lstrip("\t") == delim or l.lstrip("\t").startswith(delim + ")") for l in lines):
            return True
    return False


def _subshell_parens(masked):
    """가린 글의 맨 위 서브셸 괄호 자리 → (여는 자리 집합, 닫는 자리 집합, 짝이 맞나).
    $( · $(( 의 괄호는 서브셸로 치지 않는다(안쪽은 이미 가려져 있다)."""
    opens, closes, stack = set(), set(), []
    for i, c in enumerate(masked):
        if c == "(":
            # $( · $(( 의 둘째 괄호는 서브셸이 아니다
            sub = i > 0 and (masked[i - 1] == "$" or (masked[i - 1] == "(" and bool(stack) and stack[-1] == (i - 1, True)))
            stack.append((i, sub))
        elif c == ")":
            if not stack:
                return opens, closes, False
            j, sub = stack.pop()
            if not sub:
                opens.add(j)
                closes.add(i)
    return opens, closes, not stack


KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "{"}


def _command_words(words, after_dsemi):
    """앞의 셸 예약어 · case 패턴을 뗀 명령 낱말. for · select 조각은 명령이 아니라 빈 목록이다.
    after_dsemi: 조각이 「;;」 바로 뒤라 첫 낱말이 「…)」면 다음 case 패턴이다."""
    if after_dsemi and words and words[0].endswith(")"):
        words = words[1:]
    while True:
        before = words
        while words and words[0] in KEYWORDS:
            words = words[1:]
        words = ic.strip_prefix(words)
        if words and words[0] in ("for", "select"):
            return []
        if words and words[0] == "case":
            k = next((i for i, w in enumerate(words) if w == "in"), None)
            if k is None:
                return []
            p = next((i for i in range(k + 1, len(words)) if words[i].endswith(")")), None)
            words = words[p + 1:] if p is not None else []
        if words == before:
            return words


def _cd_target(args, base, home="~"):
    """cd 인자 → 옮긴 뒤 기준 폴더. 옵션(-L · -P · -e · -@ 묶음, --)은 건너뛰고 첫 비옵션 낱말이 대상이다.
    대상이 없으면 home. cd - · cd ~- · $ 든 낱말처럼 풀 수 없으면 None(모름, 상대 경로를 판정하지 않는다)."""
    i = 0
    while i < len(args) and args[i].startswith("-") and args[i] != "-":
        i += 1
        if args[i - 1] == "--":
            break
    target = args[i] if i < len(args) else home
    if target in ("-", "~-"):
        return None
    return resolve(target, base)


BLOCK_END = {"fi", "done", "esac", "}"}  # 묶음을 닫는 말
GROUP_WORD = re.compile(r"(?<![^\s;&|])(?:[{}]|fi|done|esac)(?![^\s;&|<>])")
FUNC_HEAD = re.compile(r"\s*(?:function\s+[^\s()]+\s*(?:\(\s*\))?|[^\s()]+\s*\(\s*\))\s*")


def _group_marks(masked, m2, s, e, closes):
    """조각 안에서 명령 자리에 있는 중괄호와 fi · done · esac 의 [(자리, 글자)]. m2 는 서브셸 괄호를 지운 글이다."""
    out = []
    for mt in GROUP_WORD.finditer(m2, s, e):
        i = mt.start()
        head = m2[s:i].split()
        if mt.group() == "{":
            real = all(h in KEYWORDS for h in head) or FUNC_HEAD.fullmatch(masked, s, i)
        else:
            real = all(h in BLOCK_END for h in head) or len(masked[:i].rstrip()) - 1 in closes
        if real:
            out.append((i, mt.group()))
    return out


def _redirect_bases(spots, marks, base, saved, braces, moved):
    """리다이렉트 자리 spots 마다의 기준 폴더와, 조각 끝의 기준 폴더. marks 는 조각 안 괄호와 묶음의 [(자리, 글자)]다.
    ( … ) 와 { … ; } 뒤의 리다이렉트는 묶음이 시작하기 전에 열려, 여는 자리의 폴더에 쓴다. 짝이 없으면 None(모름).
    fi · done · esac 뒤도 묶음 전에 열리지만 짝을 세지 않는다. 앞에서 cd 를 했으면(moved) 모름으로 둔다.
    saved 는 바꾸지 않고, braces(열린 중괄호 묶음의 폴더)는 다음 조각을 위해 고친다."""
    saved, target, out = list(saved), base, []
    for _, c in sorted(marks + [(i, ">") for i in spots]):
        if c == ">":
            out.append(target)
        elif c == "(":
            saved.append(base)
        elif c == "{":
            braces.append(base)
        elif c == ")":
            target = base = saved.pop() if saved else None
        elif c == "}":
            target = braces.pop() if braces else None
        elif moved:
            target = None
    return out, target


def pieces(cmd, cwd, expand=False):
    """명령 → 조각 목록. 끝 표시를 못 찾은 heredoc 이 있으면 None(그 명령은 판정하지 않는다).
    expand 면 같은 명령 안에서 글자로 대입한 변수를 푼다(_Vars)."""
    if not isinstance(cmd, str):
        return None
    masked = ic.mask_quotes(cmd)
    if len(masked) != len(cmd) or _unclosed_heredoc(cmd, masked):
        return None
    # ( … ) 안의 cd 는 닫는 괄호에서 끝난다. 괄호 짝을 못 맞추면 cd 를 따르지 않는다(덜 막기)
    opens, closes, paired = _subshell_parens(masked)
    m2 = "".join(" " if (i in opens or i in closes) else c for i, c in enumerate(masked))
    out, base, saved, before, braces, moved = [], cwd, [], "", [], False
    track = _Vars() if expand else None
    known = track.known if track else None
    for s, e, sep in _split(m2):
        n_open = sum(1 for i in range(s, e) if i in opens)
        n_close = sum(1 for i in range(s, e) if i in closes)
        outer = list(saved)
        saved.extend([base] * n_open)
        if not m2[s:e].strip():
            for _ in range(n_close):
                base = saved.pop() if saved else cwd
            continue
        raw, raw_redirs = _scan(cmd[s:e], m2[s:e])
        after_dsemi = s >= 2 and m2[s - 2:s] == ";;"
        if track:
            plain = _command_words(ic.strip_prefix([_unquote(w) for w in raw]), after_dsemi)
            track.follow(raw, cmd[s:e], plain, bool(saved) or not paired, before, sep)
            known = track.known
        before = sep
        words = _command_words(ic.strip_prefix([_word(w, known) for w in raw]), after_dsemi)
        redirs = [_word(w, known) for _, w in raw_redirs]
        marks = [(i, masked[i]) for i in range(s, e) if i in opens or i in closes] + _group_marks(masked, m2, s, e, closes)
        bases, group_base = _redirect_bases([s + i for i, _ in raw_redirs], marks, base, outer, braces, moved)
        if not paired and re.search(r"[()]", masked[s:e]):
            bases = [None] * len(redirs)
        out.append(Piece(base, words, redirs, sep, bases))
        moved = moved or words[:1] == ["cd"]
        if paired and words and words[0] == "cd":
            base = _cd_target(words[1:], base, _word("~", known))
        for _ in range(n_close):
            base = saved.pop() if saved else cwd
        if sep in ("|", "|&") and marks and max(marks)[1] == "}":
            base = group_base  # 파이프 앞 묶음은 서브셸에서 돈다. 그 안의 cd 는 파이프 뒤로 새지 않는다
    return out
