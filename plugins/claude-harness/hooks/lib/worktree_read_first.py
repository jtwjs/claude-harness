"""[worktree-read-first] 판정 본체(ADR-116). worktree-read-first.sh 가 명령에 worktree 라는 글자가 있을 때만 부른다.

입력: 표준 입력의 PreToolUse(Bash) 훅 JSON. 막으면 stderr 안내 · stdout 첫 줄에 걸린 종류(git-add · files-new) · 종료 2.
대화 기록을 못 읽거나 도구 호출 줄을 하나도 못 알아보면 종료 0 이다. 예외는 종료 1(껍데기가 통과로 바꾼다).
표준 라이브러리만 쓴다.
"""
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import transcript_reads as tr  # noqa: E402
import whole_read  # noqa: E402  COMMAND_SUB 를 같이 쓴다
import worktree_session as ws  # noqa: E402
from shared_commit import commands_only  # noqa: E402  줄 끝 주석 떼기를 같이 쓴다

DOC = os.path.realpath(os.path.join(HERE, "..", "..", "docs", "worktrees.md"))
DOC_PATH = re.compile(r"(?:.*/)?claude-harness/(?:.*/)?docs/(worktrees\.md)", re.S)  # 어느 버전 폴더의 것이든 같은 글이다
SCRIPT = "worktree_files.py"


def opens_worktree(cmd, cwd):
    """워크트리를 만드는 명령이면 종류(git-add · files-new), 아니면 None."""
    # 줄 끝 주석을 떼고 줄 이음을 붙인다. $(…) 는 낱말 하나로 둔다(안의 공백에서 스크립트 경로가 갈리지 않게)
    flat = whole_read.COMMAND_SUB.sub("$SUB", commands_only(cmd))
    for p in ws.pieces(flat, cwd) or []:
        g = ws.ic.git_sub(p.words)
        if g is not None and p.words[g[1]:g[1] + 2] == ["worktree", "add"]:
            return "git-add"
        if any(os.path.basename(a) == SCRIPT and b == "new" for a, b in zip(p.words, p.words[1:])):
            return "files-new"
    return None


def unread(path):
    """규칙 글을 읽지 않은 것이 분명하면 True. 읽었거나 기록을 못 읽으면 False."""
    if not isinstance(path, str) or not path:
        return False
    called, size = False, -1
    for i in range(tr.RETRIES + 1):
        if i:
            time.sleep(tr.WAIT)
        try:
            now = os.path.getsize(path)
            if now == size:
                continue
            size = now
            read, called, _ = tr.reads(path, DOC_PATH)
        except OSError:
            return False
        if read:
            return False
    return called


def block(kind):
    sys.stderr.write(
        "[worktree-read-first] 🚫 차단됨: 워크트리 규칙 글을 통째로 읽지 않고 워크트리를 만들려 한다\n"
        f"대신 할 일: 읽기 도구로 {DOC} 를 통째로 읽은 뒤 같은 명령을 다시 부른다. 압축 앞에서 읽은 것은 세지 않는다\n"
        "읽었으면 같은 명령을 한 번 다시 부른다. 읽은 기록이 늦게 적힐 수 있다\n"
        "서브에이전트가 읽은 것은 세지 않는다. 부모 세션이 이 글을 읽은 뒤 다시 부른다\n"
        "여전히 되는 것: `git worktree list` · `remove` · `prune`\n"
    )
    print(kind)
    return 2


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict) or data.get("tool_name") != "Bash" or not isinstance(data.get("tool_input"), dict):
        return 0
    cmd, cwd = data["tool_input"].get("command"), data.get("cwd")
    if not isinstance(cmd, str):
        return 0
    kind = opens_worktree(cmd, cwd if isinstance(cwd, str) and os.path.isabs(cwd) else None)
    if kind is None or not unread(data.get("transcript_path")):
        return 0
    return block(kind)


if __name__ == "__main__":
    try:
        rc = main()
    except Exception as e:  # 훅은 문제가 생기면 지나간다. 껍데기가 0 · 2 가 아닌 코드를 통과로 바꾸고 기록에 error 를 남긴다
        sys.stderr.write(f"⚠️ worktree-read-first 오류({type(e).__name__}) — 통과시킨다\n")
        rc = 1
    sys.exit(rc)
