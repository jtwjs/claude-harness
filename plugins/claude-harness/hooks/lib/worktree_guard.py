"""워크트리 경계 가드 본체(ADR-064 · ADR-117). worktree-guard.sh 가 워크트리 세션일 때만 부른다.

입력: 표준 입력의 PreToolUse 훅 JSON. 막으면 stderr 안내 · stdout 첫 줄에 걸린 종류 · 종료 2.
판정이 애매하면(풀 수 없는 경로 · 값을 모르는 변수 · 대상 없음 · 예외) 종료 0 이다(결정 9).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worktree_session as ws  # noqa: E402
from shell_parse import git_sub  # noqa: E402

FIXED_TEMP = ["/tmp", "/private/tmp", "/var/folders", "/private/var/folders"]
# git 쓰기 하위 명령(ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」). push · fetch · branch · tag · worktree 는 판정하지 않는다
GIT_WRITE = {"add", "am", "apply", "checkout", "cherry-pick", "clean", "commit", "merge", "mv", "pull",
             "rebase", "reset", "restore", "revert", "rm", "stash", "switch"}
STASH_READ = {"list", "show"}


def exempt_roots():
    """밖이어도 통과하는 폴더(결정 4). 모두 실제 경로."""
    temp = os.environ.get("CLAUDE_WORKTREE_GUARD_TEMP")
    roots = [p for p in temp.split(":") if p] if temp is not None else list(FIXED_TEMP)
    roots.append("/dev")
    tmpdir = os.environ.get("TMPDIR") or ""
    if tmpdir:
        roots.append(tmpdir)
    home = os.environ.get("HOME") or ""
    if home:
        roots.append(os.path.join(home, ".claude", "projects"))
        roots.append(os.path.join(home, ".claude", "plans"))  # 플랜 모드 플랜 파일
        roots.append(os.path.join(home, ".local", "share", "claude-harness"))
    return [os.path.realpath(r) for r in roots if os.path.isabs(r)]


def exempted(path):
    return ws.under(path, exempt_roots()) or ws.in_job_tmp(path)


def block(kind, target, root, created=()):
    """created: 같은 호출의 git worktree add 가 만드는 폴더들."""
    lines = [
        f"[worktree-guard] 🚫 차단됨: 워크트리 밖에 쓰려 한다 — {target}",
        f"이 세션의 워크트리: {root}",
    ]
    if ws.under(target, created):
        lines.append("대신 할 일: 만들기와 쓰기를 호출 둘로 나눠 다시 부른다")
    if ws.under(target, [p for p, _ in ws.worktrees(root)[1:]]):
        lines.append("대신 할 일: 공유 파일은 `shared`에서 고친다. 남의 폴더는 지휘에 부탁한다")
    lines += [
        "소유 경로 밖이면 멈추고 지휘에 보고한다. 꼭 필요하면 고칠 내용을 사용자에게 보이고 사용자가 직접 실행하게 한다",
        "여전히 되는 것: 밖 폴더 읽기 · 자기 phase 워크트리(브랜치 `<내 브랜치>--<phase>`)에 쓰기",
    ]
    sys.stderr.write("\n".join(lines) + "\n")
    print(kind)
    return 2


def check_write_tool(data, root):
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not path:
        return 0
    target = ws.resolve(path, root)
    if target is None:
        return 0
    if ws.under(target, ws.inside_roots(root)) or exempted(target):
        return 0
    return block("write-tool", target, root)


def _nonopts(args, takes_value=()):
    """옵션(-x · --x)을 뺀 인자. takes_value 의 옵션은 다음 낱말까지 뺀다. -- 뒤는 모두 인자다."""
    out, i, n = [], 0, len(args)
    while i < n:
        a = args[i]
        if a == "--":
            out.extend(args[i + 1:])
            break
        if a.startswith("-") and a != "-":
            i += 2 if a in takes_value else 1
            continue
        out.append(a)
        i += 1
    return out


def _has_i_flag(args):
    """sed · perl 의 제자리 고치기 옵션(-i · -i.bak · -pi · --in-place)이 있나."""
    for a in args:
        if a == "--in-place" or a.startswith("--in-place="):
            return True
        if a.startswith("-") and not a.startswith("--") and not a.startswith(("-M", "-m", "-e", "-E")) and "i" in a[1:]:
            return True
    return False


def write_targets(words):
    """조각 낱말 → [(종류, 쓰기 대상 낱말)]. 읽기 명령은 빈 목록."""
    if not words:
        return []
    cmd, args = os.path.basename(words[0]), words[1:]
    if cmd == "tee":
        return [("tee", a) for a in _nonopts(args)]
    if cmd in ("cp", "mv", "install", "rsync"):
        for i, a in enumerate(args):
            if a in ("-t", "--target-directory") and i + 1 < len(args):
                return [("copy", args[i + 1])]
            if a.startswith("--target-directory="):
                return [("copy", a.split("=", 1)[1])]
        rest = _nonopts(args, ("-e", "-S", "-o", "-g", "-m") if cmd in ("install", "rsync") else ())
        if cmd == "install" and "-d" in args:
            return [("copy", a) for a in rest]
        return [("copy", rest[-1])] if len(rest) >= 2 else []
    if cmd == "ln":
        rest = _nonopts(args)
        return [("copy", rest[-1])] if len(rest) >= 2 else []
    if cmd in ("rm", "rmdir", "mkdir", "touch", "truncate"):
        takes = {"mkdir": ("-m",), "truncate": ("-s", "-r")}.get(cmd, ())
        return [("remove", a) for a in _nonopts(args, takes)]
    if cmd in ("chmod", "chown"):
        return [("remove", a) for a in _nonopts(args)[1:]]
    if cmd == "sed" and _has_i_flag(args):
        files, script_given, i = [], False, 0
        while i < len(args):
            a = args[i]
            if a in ("-e", "-f", "--expression", "--file") and i + 1 < len(args):
                script_given = True
                i += 2
                continue
            if a.startswith(("--expression=", "--file=")):
                script_given = True
            elif a == "" or a.startswith("-"):
                pass  # -i '' 의 빈 낱말 · 다른 옵션
            else:
                files.append(a)
            i += 1
        return [("sed-i", f) for f in (files if script_given else files[1:])]
    if cmd == "perl" and _has_i_flag(args):
        files, script_given, i = [], False, 0
        while i < len(args):
            a = args[i]
            if a in ("-e", "-E") and i + 1 < len(args):
                script_given = True
                i += 2
                continue
            if not a.startswith("-") and a:
                files.append(a)
            elif a.startswith("-") and a[-1:] in ("e", "E") and not a.startswith("--") and i + 1 < len(args):
                script_given = True  # -pie 'script' 처럼 붙은 꼴
                i += 2
                continue
            i += 1
        return [("sed-i", f) for f in (files if script_given else files[1:])]
    return []


def created_worktrees(ps):
    """조각들의 git worktree add 가 만드는 폴더(실제 경로). 못 푼 것은 뺀다."""
    out = []
    for p in ps:
        g = git_sub(p.words)
        if g is None or p.words[g[1]:g[1] + 2] != ["worktree", "add"]:
            continue
        cdir, k = g
        args = _nonopts(p.words[k + 2:], ("-b", "-B", "--reason"))
        base = p.base if cdir is None else ws.resolve(cdir, p.base)
        path = ws.resolve(args[0], base) if args else None
        if path is not None:
            out.append(path)
    return out


def check_bash(data, root):
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0
    cwd = data.get("cwd")
    cwd = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else root
    ps = ws.pieces(tool_input.get("command"), cwd, expand=True)
    if not ps:
        return 0
    inside, created = ws.inside_roots(root), created_worktrees(ps)

    def outside(word, base):
        t = ws.resolve(word, base)
        if t is None or ws.under(t, inside) or exempted(t):
            return None
        return t

    for p in ps:
        cands = [("redirect", r, b) for r, b in zip(p.redirects, p.redirect_bases)]
        cands += [(kind, word, p.base) for kind, word in write_targets(p.words)]
        for kind, word, base in cands:
            t = outside(word, base)
            if t is not None:
                return block(kind, t, root, created)
        g = git_sub(p.words)
        if g is not None:
            cdir, k = g
            reads = p.words[k:k + 1] == ["stash"] and p.words[k + 1:k + 2] and p.words[k + 1] in STASH_READ
            if k < len(p.words) and p.words[k] in GIT_WRITE and not reads:
                t = outside(cdir if cdir is not None else ".", p.base)
                if t is not None:
                    return block("git", t, root, created)
    return 0


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict):
        return 0
    root = ws.session_root(data)
    if root is None:
        return 0
    tool = data.get("tool_name")
    if tool in ("Write", "Edit"):
        return check_write_tool(data, root)
    if tool == "Bash":
        return check_bash(data, root)
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    except Exception as e:  # 애매하면 통과(결정 9)
        sys.stderr.write(f"⚠️ worktree-guard 오류({type(e).__name__}) — 통과시킨다\n")
        rc = 0
    sys.exit(rc)
