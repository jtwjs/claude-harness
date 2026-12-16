"""워크트리 경계 가드 본체(ADR-064). worktree-guard.sh 가 워크트리 세션일 때만 부른다.

입력: 표준 입력의 PreToolUse 훅 JSON. 막으면 stderr 안내 · stdout 첫 줄에 걸린 종류 · 종료 2.
판정이 애매하면(풀 수 없는 경로 · 대상 없음 · 예외) 종료 0 이다(결정 9).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worktree_session as ws  # noqa: E402

FIXED_TEMP = ["/tmp", "/private/tmp", "/var/folders", "/private/var/folders"]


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
        roots.append(os.path.join(home, ".local", "share", "claude-harness"))
    return [os.path.realpath(r) for r in roots if os.path.isabs(r)]


def block(kind, target, root):
    sys.stderr.write(
        f"🚫 차단됨: 워크트리 밖에 쓰려 한다 — {target}\n"
        f"이 세션의 워크트리: {root}\n"
        "소유 경로 밖이면 멈추고 지휘에 보고한다. 꼭 필요하면 고칠 내용을 사용자에게 보이고 "
        "사용자가 직접 실행하게 한다.\n"
    )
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
    if ws.under(target, ws.inside_roots(root)) or ws.under(target, exempt_roots()):
        return 0
    return block("write-tool", target, root)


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
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    except Exception as e:  # 애매하면 통과(결정 9)
        sys.stderr.write(f"⚠️ worktree-guard 오류({type(e).__name__}) — 통과시킨다\n")
        rc = 0
    sys.exit(rc)
