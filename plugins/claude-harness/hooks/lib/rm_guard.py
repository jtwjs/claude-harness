"""PreToolUse(Bash) — [rm-path] 재귀 지우기(rm -r)를 대상 경로로 가르는 본체. block-dangerous-bash.sh 가 부른다.

배경 사고: 재귀 강제 지우기를 경로와 상관없이 막아서, 트랙 세션이 작업 폴더 안에 자기가 만든 폴더도 지우지 못하고 섰다(2026-12-19).
경계: 재귀 플래그가 있는 rm / 재귀가 아닌 rm · find -delete · git clean · 스크립트 파일 안 지우기는 보지 않는다.
판정: 대상마다 실제 경로를 풀어 작업 폴더(세션의 git 꼭대기) 안인지 본다. 거절할지 물을지는 부르는 쪽이 정한다.
예외(이유): 임시 폴더 아래는 밖이어도 통과한다(세션이 만든 것을 두는 자리). 값을 모르는 가드 변수(${D:?})는 통과한다(빈 값이면 셸이 멈춘다).
오탐 방지: 따옴표 · heredoc 은 worktree_session 의 조각 함수로 가린다. 못 읽은 rm 이 있으면 forced 일 때만 막아서,
  커밋 메시지 속 글자 판정은 rm-recursive-force 패턴 때와 같다.
틀리는 방향: 더 막기 — 지우기는 되돌릴 수 없다. 모든 rm 을 읽어 냈고 모든 대상이 안일 때만 새로 통과시킨다.
오류 처리: 예외를 잡지 않는다. 0 이 아닌 종료를 보고 부르는 쪽이 막는다(fail-open 이 아닌 이유는 ask 트랙 ADR).

명령줄: python3 rm_guard.py <forced 0|1>, 표준 입력은 훅 입력 JSON. 막을 것이 있으면 첫 줄 갈래 · 둘째 줄 대상, 통과면 출력 없음.
"""
import fnmatch
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worktree_guard as wg  # noqa: E402  FIXED_TEMP 만 쓴다
import worktree_session as ws  # noqa: E402

MAX_SHOWN = 200  # 알림에 쓸 대상 글자 수
MAX_BASES = 64  # cd 로 갈 수 있는 폴더 수가 이보다 많으면 모르는 것으로 본다
MAX_VALUES = 256  # 변수 하나 · 대상 하나의 후보 수가 이보다 많으면 unreadable 이다
GLOB = re.compile(r"[*?\[]")
GUARDED = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*):\?[^}$`]*\}")  # ${D:?} · ${D:?글}
REF = re.compile(r"\$(?:([A-Za-z_][A-Za-z0-9_]*)|\{([A-Za-z_][A-Za-z0-9_]*)(?::?\?[^}$`]*)?\})")  # $D · ${D} · ${D:?글}
ASSIGN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)(\+?)=(.*)", re.S)
RAW_ASSIGN = re.compile(r"(?<!\S)([A-Za-z_][A-Za-z0-9_]*)\+?=")
DECLARE = {"export", "local", "declare", "typeset", "readonly"}
LINE_JOIN = re.compile(r"(?<!\\)((?:\\\\)*)\\\n")
RAW_RM = re.compile(r"(?<![A-Za-z0-9_.-])rm(?![A-Za-z0-9_.-])")
RAW_LN = re.compile(r"(?<![A-Za-z0-9_.-])ln(?![A-Za-z0-9_.-])")
RAW_CD = re.compile(r"(?<![A-Za-z0-9_./-])cd(?![A-Za-z0-9_./-])")
LOOP = re.compile(r"(?<![A-Za-z0-9_./-])(for|while|until|select|repeat)(?![A-Za-z0-9_./-])")
# 함수 정의 · 확장 글롭 · 프로세스 치환: 낱말에 붙은 여는 괄호와 빈 괄호. $( 와 (( 는 아니다
ODD_PAREN = re.compile(r"[^\s;&|($]\(|\(\s*\)")
GLOB_OPTION = re.compile(r"\b(shopt|setopt|dotglob|globdots|glob_dots)\b", re.I)  # * 가 .git 도 고르게 바꾼다
MOVERS = {"pushd", "popd", "chdir", "builtin", "eval", "source", "."}  # 폴더를 옮길 수 있는데 어디로인지 못 읽는 명령


def _fold(s):
    return unicodedata.normalize("NFC", s).casefold()


def work_root(data):
    """작업 폴더의 실제 경로. 홈 · / · 홈의 윗 폴더면 None(안이 없다)."""
    base = os.environ.get("CLAUDE_PROJECT_DIR") or ""
    if not base and isinstance(data, dict) and isinstance(data.get("cwd"), str):
        base = data["cwd"]
    if not base:
        return None
    top = (ws._git(["rev-parse", "--show-toplevel"], base) or "").rstrip("\n")
    root = os.path.realpath(top or base)
    home = os.environ.get("HOME") or ""
    if root == os.sep or (home and ws.under(os.path.realpath(home), [root])):
        return None
    return root


def _temp_roots(env):
    """통과시키는 임시 폴더(실제 경로). TMPDIR 은 고정 목록 아래일 때만 넣는다."""
    roots = [os.path.realpath(p) for p in wg.FIXED_TEMP]
    tmpdir = env.get("TMPDIR") or ""
    if os.path.isabs(tmpdir):
        t = os.path.realpath(tmpdir)
        if t not in roots and ws.under(t, roots):
            roots.append(t)
    return roots


def _worktrees(root):
    """같은 레포의 모든 작업 트리(본 클론 포함) 실제 경로."""
    out = ws._git(["worktree", "list", "--porcelain"], root) if root else None
    return [os.path.realpath(l[len("worktree "):]) for l in (out or "").splitlines() if l.startswith("worktree ")]


def _removes(parent, name, kept):
    """parent/name 을 지우면 폴더 kept 도 같이 없어지나. name 은 글롭일 수 있다. 대소문자는 무시한다."""
    parent, name, kept = _fold(parent).rstrip(os.sep) + os.sep, _fold(name), _fold(kept)
    if not name:  # parent 자체가 대상이다
        return (kept + os.sep).startswith(parent)
    if not kept.startswith(parent):
        return False
    first = kept[len(parent):].split(os.sep)[0]
    return first == name or fnmatch.fnmatchcase(first, name)


def _is_dot_git(name):
    """이름이나 글롭이 .git 을 고르나. 글롭은 점으로 시작할 때만 점 파일을 고른다."""
    n = _fold(name)
    return n == ".git" or (n.startswith(".") and fnmatch.fnmatchcase(".git", n))


class _Places:
    def __init__(self, root, env):
        self.root = root
        self.temps = _temp_roots(env)
        self.trees = _worktrees(root)

    def kind(self, path):
        """절대 경로 글자 → (갈래 또는 None, 실제 경로). 설계서 「10. 상세 설계」 판정 순서 6 ~ 10."""
        name = os.path.basename(path)
        if name in ("", ".", ".."):  # 끝이 / 면 링크를 끝까지 따라간다
            parent, name = os.path.realpath(path), ""
        else:
            # realpath 는 .. 를 커널처럼 링크를 푼 뒤에 올라간다. 글자로 먼저 줄이지 않는다
            parent = os.path.realpath(os.path.dirname(path))
        real = os.path.join(parent, name) if name else parent
        if any(_is_dot_git(c) for c in parent.split(os.sep) + [name]):
            return "dot-git", real
        if name and not name.strip("*"):  # 폴더/* 는 그 폴더를 통째로 비운다
            name = ""
        if self.root and _removes(parent, name, self.root):
            return "root", real
        if any(_removes(parent, name, t) for t in self.temps + [w for w in self.trees if w != self.root]):
            return "outside", real
        owners = [w for w in self.trees if ws.under(real, [w])]
        if owners and max(owners, key=len) != self.root:  # 다른 작업 트리 안은 다른 세션의 일이다
            return "outside", real
        if (self.root and ws.under(real, [self.root])) or ws.under(real, self.temps):
            return None, real
        return "outside", real


class _Unreadable(Exception):
    """후보가 너무 많거나 값을 낱말 하나로 읽을 수 없다."""


def _lookup(name, bases, assigned, env):
    """변수 이름 → (아는 값 후보 목록, 모르는 값도 있을 수 있나)."""
    if name in assigned:
        return assigned[name]
    if name == "PWD":  # 훅의 PWD 는 셸의 지금 폴더가 아닐 수 있다
        return (bases, False) if bases else ([], True)
    if name == "OLDPWD" or name not in env:
        return [], True
    return [env[name]], False


def _expand(text, bases, assigned, env):
    """넣는 값 글자 → (안의 변수를 푼 후보 목록, 못 푸는 값이 섞였나)."""
    if text == ws.UNRESOLVED:
        return [], True
    done, unknown, end = [""], False, 0
    for m in REF.finditer(text):
        vals, odd = _lookup(m.group(1) or m.group(2), bases, assigned, env)
        unknown = unknown or odd
        done = [d + text[end:m.start()] + v for d in done for v in vals]
        if len(done) > MAX_VALUES:
            raise _Unreadable
        end = m.end()
    if re.search(r"[$`]", REF.sub("", text)):  # $(...) · ${D:-x} · 백틱
        return [], True
    return [d + text[end:] for d in done], unknown


def _assign(o, m, bases, assigned, env):
    """조각이 값 넣기(NAME=값 · export NAME=값 · for NAME in …)면 assigned 에 후보를 더하고 True."""
    words = ws._scan(o, m)[0]
    while words and words[0] in ws.KEYWORDS:
        words = words[1:]
    new = []  # (이름, 덧붙이기인가, 후보, 모르는 값도 있나)
    if len(words) > 1 and words[0] in ("for", "select"):
        items = words[3:] if words[2:3] == ["in"] else words[2:]
        vals, unknown = [], not items
        for w in items:
            got, odd = _expand(w, bases, assigned, env)
            # 따옴표 없는 변수는 빈칸에서 낱말로 갈린다
            vals += [x for v in got for x in v.split()] if REF.search(w) else got
            unknown = unknown or odd
        new.append((words[1], False, vals, unknown))
    else:
        declared = bool(words) and words[0] in DECLARE
        if declared:
            words = [w for w in words[1:] if "=" in w or w == ws.UNRESOLVED]
        found = [ASSIGN.fullmatch(w) for w in words]
        if not words or any(a is None and w != ws.UNRESOLVED for a, w in zip(found, words)):
            return False
        if not RAW_ASSIGN.search(o):
            return declared
        for a in found:
            if a:
                new.append((a.group(1), bool(a.group(2))) + _expand(a.group(3), bases, assigned, env))
        read = {n[0] for n in new}
        # 낱말 하나로 못 푼 값(NAME=$(명령 인자))은 원문에서 이름만 읽는다
        new += [(n, False, [], True) for n in RAW_ASSIGN.findall(o) if n not in read]
    for name, append, vals, unknown in new:
        old, old_unknown = _lookup(name, bases, assigned, env) if append or name in assigned else ([], False)
        if append:
            vals = [a + b for a in old for b in vals]
        vals = list(dict.fromkeys(old + vals if name in assigned or append else vals))
        if len(vals) > MAX_VALUES:
            raise _Unreadable
        assigned[name] = (vals, unknown or old_unknown)
    return True


def _fill(word, bases, assigned, env):
    """대상 낱말 → 가드한 변수를 후보 값으로 바꾼 낱말 목록. 모르는 변수는 그대로 남긴다."""
    out = [word]
    for name in dict.fromkeys(GUARDED.findall(word)):
        ref = re.compile(r"\$\{" + name + r":\?[^}$`]*\}")
        if name in ("PWD", "OLDPWD") and name not in assigned:
            # 지금 폴더는 상대 경로로 둬서 폴더 후보마다 판정하게 한다
            if name == "OLDPWD" or not ref.match(word) or len(ref.findall(word)) > 1:
                raise _Unreadable
            vals, unknown = ["."], False
        else:
            vals, unknown = _lookup(name, bases, assigned, env)
        if any(re.search(r"[\s$`]", v) for v in vals):  # 따옴표 없이 쓰면 낱말이 갈린다
            raise _Unreadable
        known = [v for v in vals if v]  # 빈 값이면 셸이 멈춰 rm 이 불리지 않는다
        filled = [ref.sub(lambda _m, v=v: v, w) for w in out for v in known]
        out = filled + (out if unknown or not known else [])
        if len(out) > MAX_VALUES:
            raise _Unreadable
    return out


def _judge_target(word, bases, assigned, env, places):
    """대상 낱말 하나 → (갈래, 대상) 또는 None. 후보 가운데 하나라도 걸리면 그 갈래다."""
    if word == ws.UNRESOLVED or any(unicodedata.category(c) == "Cc" for c in word):
        return "unreadable", word
    for filled in _fill(word, bases, assigned, env):
        hit = _judge_filled(word, filled, bases, env, places)
        if hit:
            return hit
    return None


def _judge_filled(word, filled, bases, env, places):
    """변수를 푼 대상 하나 → (갈래, 대상) 또는 None. bases 가 None 이면 지금 폴더를 모른다."""
    if filled.startswith("="):  # zsh 는 =ls 를 /bin/ls 로 펼친다
        return "unreadable", word
    rest = GUARDED.sub("", filled)
    if not filled or "$" in rest or "`" in rest:
        return "empty-var", word
    unknown = GUARDED.search(filled)
    if unknown and (unknown.start() != 0 or ".." in rest or GUARDED.search(filled, unknown.end())):
        return "unreadable", word
    parts = rest.split("/")
    if "{" in rest or any(GLOB.search(p) for p in parts[:-1]):
        return "unreadable", word
    if unknown:
        return ("dot-git", word) if any(_is_dot_git(p) for p in parts) else None
    if filled.startswith("~"):
        home = env.get("HOME") or ""
        if not os.path.isabs(home) or (filled != "~" and not filled.startswith("~/")):
            return "unreadable", word
        filled = home + filled[1:]
    if os.path.isabs(filled):
        paths = [filled]
    elif bases is None:
        return "unreadable", word
    else:
        paths = [os.path.join(b, filled) for b in bases]
    for p in paths:
        kind, real = places.kind(p)
        if kind:
            return kind, real
    return None


def _rm_args(args):
    """rm 인자 → (재귀인가, 대상 목록, 못 읽은 옵션이 있나). 옵션은 대상 뒤에 와도 옵션으로 본다."""
    recursive, odd, targets = False, False, []
    for i, a in enumerate(args):
        if a == "--":
            targets.extend(args[i + 1:])
            break
        if a.startswith("-") and a != "-":
            odd = odd or bool(re.search(r"[$`{]", a))
            recursive = recursive or (a.startswith("--r") if a.startswith("--") else "r" in a.lower())
        else:
            targets.append(a)
    return recursive, targets, odd


def _move(bases, args, env, cmd):
    """cd 인자 → 옮긴 뒤 있을 수 있는 폴더 모두. cd 가 실패한 때도 넣는다. 못 풀면 None."""
    if bases is None:
        return None
    while args and args[0] in ("-L", "-P", "--"):
        last = args[0] == "--"
        args = args[1:]
        if last:
            break
    target = args[0] if args else "~"
    if len(args) > 1 or target[:1] in ("-", "+", "=") or re.search(r"[$`*?\[{]", target) or not target:
        return None
    if target == "~" or target.startswith("~/"):
        home = env.get("HOME") or ""
        if not os.path.isabs(home):
            return None
        target = home + target[1:]
    elif target.startswith("~"):
        return None
    if not os.path.isabs(target) and target.split("/")[0] not in (".", "..") and (env.get("CDPATH") or "CDPATH" in cmd):
        return None
    out = list(bases)
    for b in bases:
        p = os.path.join(b, target)
        for q in (os.path.normpath(p), os.path.realpath(p)):  # 셸은 .. 를 글자로도, 링크를 푼 뒤로도 올라간다
            if q not in out:
                out.append(q)
    return out if len(out) <= MAX_BASES else None


def _read(cmd, cwd):
    """명령 → [(조각 원문, 가린 조각, 조각)]. 못 읽으면 None. 나누는 법은 ws.pieces 와 같다."""
    ps = ws.pieces(cmd, cwd)
    if ps is None:
        return None
    masked = ws.ic.mask_quotes(cmd)
    opens, closes, _ = ws._subshell_parens(masked)
    blank = opens | closes
    o = "".join(" " if i in blank else c for i, c in enumerate(cmd))
    m = "".join(" " if i in blank else c for i, c in enumerate(masked))
    segs = [(o[s:e], m[s:e]) for s, e, _sep in ws._split(m) if m[s:e].strip()]
    if len(segs) != len(ps):
        return None
    return [(a, b, p) for (a, b), p in zip(segs, ps)]


def _is_rm(piece):
    return bool(piece.words) and os.path.basename(piece.words[0]) == "rm"


def judge(cmd, cwd, root, forced, env):
    """명령 → (갈래, 대상) 또는 None(통과). 갈래: outside · empty-var · dot-git · root · unreadable.
    forced: rm-recursive-force 패턴에 걸렸나. 못 읽은 rm 이 있을 때 막을지를 정한다."""
    cmd = LINE_JOIN.sub(r"\1", cmd)
    whole = ("unreadable", cmd)
    segs = _read(cmd, cwd)
    if segs is None or any(len(RAW_RM.findall(o)) != int(_is_rm(p)) for o, _m, p in segs):
        return whole if forced else None
    if not any(_is_rm(p) and _rm_args(p.words[1:])[0] for _o, _m, p in segs):
        return whole if forced else None

    masked = ws.ic.mask_quotes(cmd)
    if RAW_LN.search(cmd) or ODD_PAREN.search(masked) or GLOB_OPTION.search(cmd):
        return whole

    places = _Places(root, env)
    moves = any(p.words and (p.words[0] == "cd" or p.words[0] in MOVERS) for _o, _m, p in segs)
    bases = [cwd] if isinstance(cwd, str) and os.path.isabs(cwd) else None
    loop = LOOP.search(masked)
    if moves and loop:  # 돌 때마다 폴더가 바뀐다
        bases = None
    try:
        return _walk(segs, bases, loop, cmd, env, places)
    except _Unreadable:
        return whole


def _walk(segs, bases, loop, cmd, env, places):
    """조각을 앞에서부터 읽으며 값 넣기 · cd 를 따라가고 rm 대상을 판정한다."""
    assigned = {}  # 이름 → (아는 값 후보 목록, 모르는 값도 있을 수 있나)
    if loop:  # 뒤에서 넣은 값이 다음 바퀴의 앞 rm 에 쓰인다
        for o, m, _p in segs:
            _assign(o, m, bases, assigned, env)
    for o, m, p in segs:
        if _assign(o, m, bases, assigned, env):
            continue
        if p.words and p.words[0] == "cd":
            bases = _move(bases, p.words[1:], env, cmd)
            continue
        if (p.words and p.words[0] in MOVERS) or RAW_CD.search(m):
            bases = None
        if not _is_rm(p):
            continue
        recursive, targets, odd = _rm_args(p.words[1:])
        if not recursive:
            continue
        if odd:
            return "unreadable", o.strip()
        for t in targets:
            hit = _judge_target(t, bases, assigned, env, places)
            if hit:
                return hit
    return None


def main():
    data = json.load(sys.stdin)
    cmd = data["tool_input"]["command"]
    hit = judge(cmd, data.get("cwd"), work_root(data), sys.argv[1] == "1", os.environ)
    if hit:
        kind, target = hit
        shown = "".join(c for c in target if not unicodedata.category(c).startswith("C"))[:MAX_SHOWN]
        print(f"{kind}\n{shown}")


if __name__ == "__main__":
    main()
