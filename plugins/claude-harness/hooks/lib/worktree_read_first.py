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
import whole_read  # noqa: E402  number · count_lines · COMMAND_SUB 를 같이 쓴다
import worktree_session as ws  # noqa: E402

DOC = os.path.realpath(os.path.join(HERE, "..", "..", "docs", "worktrees.md"))
DOC_PATH = re.compile(r"(?:.*/)?claude-harness/(?:.*/)?docs/worktrees\.md", re.S)  # 어느 버전 폴더의 것이든 같은 글이다
SCRIPT = "worktree_files.py"
RETRIES, WAIT = 2, 0.15  # 읽은 줄이 뒤늦게 적힐 때 다시 읽는 횟수 · 기다림(초). wkt-hooks step 1 이 잰 값
BLOCK = 1 << 20  # 기록을 끝에서부터 읽는 단위(바이트)


def opens_worktree(cmd, cwd):
    """워크트리를 만드는 명령이면 종류(git-add · files-new), 아니면 None."""
    # 줄 이음을 붙이고, $(…) 는 낱말 하나로 둔다(안의 공백에서 스크립트 경로가 갈리지 않게)
    flat = whole_read.COMMAND_SUB.sub("$SUB", cmd.replace("\\\n", ""))
    for p in ws.pieces(flat, cwd) or []:
        g = ws.ic.git_sub(p.words)
        if g is not None and p.words[g[1]:g[1] + 2] == ["worktree", "add"]:
            return "git-add"
        if any(os.path.basename(a) == SCRIPT and b == "new" for a, b in zip(p.words, p.words[1:])):
            return "files-new"
    return None


def lines_backward(f):
    """이진 파일의 줄을 끝에서부터 낸다."""
    pos, tail = f.seek(0, os.SEEK_END), b""
    while pos > 0:
        step = min(BLOCK, pos)
        pos -= step
        f.seek(pos)
        parts = (f.read(step) + tail).split(b"\n")
        tail = parts[0]
        yield from reversed(parts[1:])
    if tail:
        yield tail


def whole(tool_input):
    """읽기 도구 입력이 규칙 글을 통째로 읽은 것이면 True. offset 만 준 이어 읽기는 앞이 빠져 세지 않는다."""
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not DOC_PATH.fullmatch(os.path.normpath(path)):
        return False
    offset, limit = whole_read.number(tool_input.get("offset")), whole_read.number(tool_input.get("limit"))
    if offset is not None and offset > 1:
        return False
    if limit is None:
        return True
    try:
        return limit >= whole_read.count_lines(path)
    except OSError:
        return False


def items(row):
    msg = row.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    return [x for x in content if isinstance(x, dict)] if isinstance(content, list) else []


def scan(path):
    """대화 기록 → (마지막 압축 뒤에 규칙 글을 통째로 읽었나, 도구 호출 줄이 하나라도 있나). 못 열면 OSError."""
    done, called, compacted = set(), False, False
    with open(path, "rb") as f:
        for line in lines_backward(f):
            if not (b"tool_use" in line or b"tool_result" in line or b"compact_boundary" in line):
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict) or row.get("isSidechain") is True:
                continue
            if row.get("type") == "system" and row.get("subtype") == "compact_boundary":
                compacted = True
            for x in items(row):
                if x.get("type") == "tool_result" and x.get("is_error") is not True:
                    done.add(x.get("tool_use_id"))
                elif x.get("type") == "tool_use":
                    called = True
                    if (not compacted and x.get("name") == "Read" and x.get("id") in done
                            and isinstance(x.get("input"), dict) and whole(x["input"])):
                        return True, True
            if compacted and called:
                break
    return False, called


def unread(path):
    """규칙 글을 읽지 않은 것이 분명하면 True. 읽었거나 기록을 못 읽으면 False."""
    if not isinstance(path, str) or not path:
        return False
    called, size = False, -1
    for i in range(RETRIES + 1):
        if i:
            time.sleep(WAIT)
        try:
            now = os.path.getsize(path)
            if now == size:
                continue
            size = now
            read, called = scan(path)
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
