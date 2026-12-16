"""워크트리 세션 판별 · 안 폴더 · 경로 풀기(ADR-064). worktree_guard.py · whole_read.py 가 같이 쓴다.

표준 라이브러리만 쓴다. git 이 실패하면 None · 빈 목록을 돌려주고, 부르는 쪽이 통과시킨다(결정 9).
"""
import os
import subprocess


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
    """~ 펼침 → base 기준 이음 → 정규화 → 실제 경로. $ · 백틱이 든 낱말은 풀 수 없어 None."""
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
