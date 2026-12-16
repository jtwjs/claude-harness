"""워크트리 세션 판별 · 안 폴더 · 경로 풀기 · 명령 조각(ADR-064). worktree_guard.py 가 쓴다.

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

# 명령 조각: 기준 폴더(풀 수 없는 cd 뒤면 None) · 낱말(앞말 뗌) · 리다이렉트 쓰기 대상 · 뒤 구분자
Piece = namedtuple("Piece", "base words redirects sep")
UNRESOLVED = "$?"  # 따옴표를 못 푼 낱말 자리. resolve 가 None 을 돌려준다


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


def inside_roots(root):
    """세션 워크트리 + 같은 레포의 링크된 워크트리(첫 항목 = 본 클론은 뺀다). 모두 실제 경로."""
    roots = [os.path.realpath(root)]
    out = _git(["worktree", "list", "--porcelain"], root)
    if out is None:
        return roots
    seen = 0
    for line in out.splitlines():
        if not line.startswith("worktree "):
            continue
        seen += 1
        if seen == 1:
            continue
        p = os.path.realpath(line[len("worktree "):])
        if p not in roots:
            roots.append(p)
    return roots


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
    """조각 원문 o · 가린 조각 m(같은 길이) → (낱말 목록, 리다이렉트 쓰기 대상 목록)."""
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
                redirs.append(_unquote(target))
            continue
        if cur is None:
            cur = i
        i += 1
    if cur is not None:
        words.append(o[cur:])
    return [_unquote(w) for w in words], redirs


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


def _cd_target(args, base):
    """cd 인자 → 옮긴 뒤 기준 폴더. 옵션(-L · -P · -e · -@ 묶음, --)은 건너뛰고 첫 비옵션 낱말이 대상이다.
    대상이 없으면 ~(HOME). cd - · cd ~- · $ 든 낱말처럼 풀 수 없으면 None(모름, 상대 경로를 판정하지 않는다)."""
    i = 0
    while i < len(args) and args[i].startswith("-") and args[i] != "-":
        i += 1
        if args[i - 1] == "--":
            break
    target = args[i] if i < len(args) else "~"
    if target in ("-", "~-"):
        return None
    return resolve(target, base)


def pieces(cmd, cwd):
    """명령 → 조각 목록. 끝 표시를 못 찾은 heredoc 이 있으면 None(그 명령은 판정하지 않는다)."""
    if not isinstance(cmd, str):
        return None
    masked = ic.mask_quotes(cmd)
    if len(masked) != len(cmd) or _unclosed_heredoc(cmd, masked):
        return None
    # ( … ) 안의 cd 는 닫는 괄호에서 끝난다. 괄호 짝을 못 맞추면 cd 를 따르지 않는다(덜 막기)
    opens, closes, paired = _subshell_parens(masked)
    m2 = "".join(" " if (i in opens or i in closes) else c for i, c in enumerate(masked))
    out, base, saved = [], cwd, []
    for s, e, sep in _split(m2):
        n_open = sum(1 for i in range(s, e) if i in opens)
        n_close = sum(1 for i in range(s, e) if i in closes)
        saved.extend([base] * n_open)
        if not m2[s:e].strip():
            for _ in range(n_close):
                base = saved.pop() if saved else cwd
            continue
        words, redirs = _scan(cmd[s:e], m2[s:e])
        words = _command_words(ic.strip_prefix(words), s >= 2 and m2[s - 2:s] == ";;")
        out.append(Piece(base, words, redirs, sep))
        if paired and words and words[0] == "cd":
            base = _cd_target(words[1:], base)
        for _ in range(n_close):
            base = saved.pop() if saved else cwd
    return out
