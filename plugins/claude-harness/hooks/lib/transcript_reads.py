"""대화 기록에서 마지막 압축 뒤에 글을 통째로 읽었는지 본다. worktree_read_first.py 와 stage_reread.py 가 같이 쓴다.

기록을 끝에서부터 읽는다. 대화 줄(종류가 assistant · user · system)만 보고, 서브에이전트 줄은 뺀다.
요청 내용을 다시 적은 줄에는 압축 앞의 읽기가 압축 뒤에 다시 나와서, 그 줄을 세면 안 읽은 글이 읽은 것으로 보인다.
표준 라이브러리만 쓴다.
"""
import json
import os

import whole_read  # number · count_lines 를 같이 쓴다. 부르는 훅 본체가 이 폴더를 sys.path 에 넣는다

RETRIES, WAIT = 2, 0.15  # 읽은 줄이 뒤늦게 적힐 때 다시 읽는 횟수 · 기다림(초). wkt-hooks step 1 이 잰 값
BLOCK = 1 << 20  # 기록을 끝에서부터 읽는 단위(바이트)
ROW_TYPES = ("assistant", "user", "system")  # 대화 줄의 종류
READ_MARKS = (b"tool_use", b"tool_result", b"compact_boundary")  # reads 가 볼 줄에 드는 글자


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


def rows_backward(path, needles=()):
    """대화 줄을 끝에서부터 낸다. needles(바이트 글자들)를 주면 하나도 안 든 줄은 JSON 으로 읽지 않고 건너뛴다. 못 열면 OSError."""
    with open(path, "rb") as f:
        for line in lines_backward(f):
            if needles and not any(n in line for n in needles):
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict) and row.get("type") in ROW_TYPES and row.get("isSidechain") is not True:
                yield row


def items(row):
    """대화 줄의 content 목록에서 사전인 것만. 목록이 아니면 빈 목록."""
    msg = row.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    return [x for x in content if isinstance(x, dict)] if isinstance(content, list) else []


def whole(tool_input, pattern):
    """읽기 도구 입력이 pattern 에 맞는 글을 통째로 읽은 것이면 첫 묶음이 잡은 글 이름, 아니면 None.

    offset 만 준 이어 읽기는 앞이 빠져 세지 않는다.
    """
    path = tool_input.get("file_path")
    m = pattern.fullmatch(os.path.normpath(path)) if isinstance(path, str) else None
    if m is None:
        return None
    offset, limit = whole_read.number(tool_input.get("offset")), whole_read.number(tool_input.get("limit"))
    if offset is not None and offset > 1:
        return None
    if limit is not None:
        try:
            if limit < whole_read.count_lines(path):
                return None
        except OSError:
            return None
    return m.group(1)


def reads(path, pattern):
    """대화 기록 → (마지막 압축 뒤에 통째로 읽어 성공한 글 이름 모음, 도구 호출 줄이 하나라도 있나, 압축이 있었나). 못 열면 OSError."""
    names, done, called, compacted = set(), set(), False, False
    for row in rows_backward(path, READ_MARKS):
        if row["type"] == "system" and row.get("subtype") == "compact_boundary":
            compacted = True
        for x in items(row):
            if x.get("type") == "tool_result" and x.get("is_error") is not True:
                done.add(x.get("tool_use_id"))
            elif x.get("type") == "tool_use":
                called = True
                if (not compacted and x.get("name") == "Read" and x.get("id") in done
                        and isinstance(x.get("input"), dict)):
                    name = whole(x["input"], pattern)
                    if name:
                        names.add(name)
        if compacted and called:
            break
    return names, called, compacted
