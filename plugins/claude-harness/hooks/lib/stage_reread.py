"""[stage-reread] 판정 본체(ADR-119). stage-reread.sh 가 파일 수정 호출이거나 명령에 commit 이라는 글자가 있을 때만 부른다.

입력: 표준 입력의 PreToolUse(Bash · Write · Edit) 훅 JSON. 막으면 stderr 안내 · stdout 첫 줄에 `<수정|커밋>:<단계 이름이나 구현 세션>` · 종료 2.
판단할 자료(하네스 설정 · 대화 기록 · 단계 줄)를 못 읽으면 종료 0 이다. 예외는 종료 1(껍데기가 통과로 바꾼다).
단계와 글의 짝(STAGE_DOCS)은 여기에만 둔다. 압축 뒤 안내(rule_log.py)도 needed 로 읽는다.
표준 라이브러리만 쓴다.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import transcript_reads as tr  # noqa: E402

DOC_DIR = os.path.realpath(os.path.join(HERE, "..", "..", "skills", "sdd", "references"))
STAGE_DOCS = {  # 단계 이름 → 압축 뒤 그 단계에서 다시 읽을 글. 나눔 모드나 글을 바꾼 PR에서만 쓰는 글도 넣는다. 훅은 그 조건을 모른다
    "설계": ["interview.md", "design.md"],
    "계획": ["plan.md"],
    "구현": ["implement.md", "split-mode.md"],
    "리뷰": ["review.md", "rule-judgment.md", "doc-trial.md"],
    "회고": ["reflect.md"],
    "마무리": ["ship.md"],
}
DOC_PATH = re.compile(  # 어느 버전 폴더의 것이든 같은 글이다
    r"(?:.*/)?claude-harness/(?:.*/)?skills/sdd/references/("
    + "|".join(re.escape(d) for docs in STAGE_DOCS.values() for d in docs) + ")", re.S)
STAGE_LINE = re.compile(r"단계 (시작|끝): (" + "|".join(STAGE_DOCS) + r")(?: · .*)?")
STAGE_HINT = "단계 ".encode()  # 단계 줄이 들 수 있는 기록 줄만 JSON 으로 읽는다
IMPL_NAME, IMPL_DOCS = "구현 세션", STAGE_DOCS["구현"]
EDIT_TOOLS = ("Write", "Edit")
LINE_MAX = 200  # 막힘 글에 옮길 단계 줄의 글자 수


def texts(row):
    """대화 줄의 글 목록. content 가 글자인 꼴과 목록인 꼴을 같이 본다."""
    msg = row.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(content, str):
        return [content]
    return [x["text"] for x in tr.items(row) if x.get("type") == "text" and isinstance(x.get("text"), str)]


def open_stage(path):
    """마지막 단계 줄이 「시작」이면 (단계 이름, 줄 글자), 「끝」이거나 없으면 None. 못 열면 OSError."""
    for row in tr.rows_backward(path, (STAGE_HINT,)):
        if row["type"] != "assistant":
            continue
        for line in reversed("\n".join(texts(row)).splitlines()):
            m = STAGE_LINE.fullmatch(line.strip())
            if m:
                return (m.group(2), line.strip()[:LINE_MAX]) if m.group(1) == "시작" else None
    return None


def current(path):
    """지금 단계 → (이름, 막힘 글에 보일 줄, 글 이름 목록). 단계가 없으면 구현 세션인지 보고, 그것도 아니면 None. 못 열면 OSError."""
    stage = open_stage(path)
    if stage:
        return stage[0], stage[1], STAGE_DOCS[stage[0]]
    if tr.impl_mark(path):
        return IMPL_NAME, tr.IMPL_MARK, IMPL_DOCS
    return None


def doc_file(name):
    return os.path.join(DOC_DIR, name)


def needed(path):
    """지금 단계에서 읽어야 할 글의 절대 경로 목록. 단계도 구현 세션 표시도 없으면 빈 목록. 못 열면 OSError."""
    now = current(path)
    return [doc_file(d) for d in now[2]] if now else []


def compacted(path):
    """압축이 있었나. 대부분의 세션은 압축이 없어서, 무거운 판정 앞에 이것부터 본다. 못 열면 OSError."""
    return any(r["type"] == "system" and r.get("subtype") == "compact_boundary"
               for r in tr.rows_backward(path, (b"compact_boundary",)))


def look(path):
    """기록을 한 번 본다 → (더 볼 것이 없나, unread 의 답). 압축과 단계도 볼 때마다 다시 본다."""
    stage = current(path) if compacted(path) else None
    if stage is None:
        return True, None
    read, called, _ = tr.reads(path, DOC_PATH)
    missing = [d for d in stage[2] if d not in read]
    if not missing:
        return True, None
    return False, (stage[0], stage[1], missing) if called else None  # 도구 호출 줄을 못 알아보면 읽은 것도 못 알아본다


def unread(path):
    """마지막 압축 뒤에 지금 단계의 글을 다 읽지 않은 것이 분명하면 (이름, 줄, 빠진 글 이름들), 아니면 None."""
    return tr.reread(path, look)


def changes(tool, tool_input, cwd):
    """막을 호출이면 종류(수정 · 커밋), 아니면 None."""
    if tool in EDIT_TOOLS:
        return "수정"
    cmd = tool_input.get("command")
    if tool != "Bash" or not isinstance(cmd, str):
        return None
    import worktree_session as ws  # 셸 호출일 때만 불러온다
    from shell_parse import commands_only, git_sub
    for p in ws.pieces(commands_only(cmd), cwd) or []:
        g = git_sub(p.words)
        if g is not None and p.words[g[1]:g[1] + 1] == ["commit"]:
            return "커밋"
    return None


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


def has_harness(cwd):
    top = git_top(cwd)
    return top is not None and os.path.isfile(os.path.join(top, ".claude", "harness.json"))


def block(kind, name, line, missing):
    docs = "\n".join(doc_file(d) for d in missing)
    sys.stderr.write(
        "[stage-reread] 🚫 차단됨: 대화가 압축된 뒤 지금 단계의 글을 통째로 읽지 않고 파일을 고치거나 커밋하려 한다\n"
        f"지금 단계 줄: {line}\n"
        f"대신 할 일: 읽기 도구로 {docs} 를 통째로 읽은 뒤 같은 호출을 다시 부른다. 압축 앞에서 읽은 것은 세지 않는다\n"
        "단계가 바뀌었으면: 「단계 끝:」 · 「단계 시작:」 줄을 먼저 쓰고 그 단계의 글을 읽는다\n"
        "방금 같은 응답에서 단계 줄을 썼으면: 같은 호출을 한 번만 다시 부른다. 또 막히면 그 단계의 글을 통째로 읽는다\n"
        "여전히 되는 것: 읽기 · 검색 · 커밋이 아닌 셸 명령\n"
    )
    print(f"{kind}:{name}")
    return 2


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict) or data.get("agent_id") or not isinstance(data.get("tool_input"), dict):
        return 0
    cwd = data.get("cwd")
    if not isinstance(cwd, str) or not os.path.isabs(cwd):
        return 0
    kind = changes(data.get("tool_name"), data["tool_input"], cwd)
    if kind is None or not has_harness(cwd):
        return 0
    found = unread(data.get("transcript_path"))
    return block(kind, *found) if found else 0


if __name__ == "__main__":
    try:
        rc = main()
    except Exception as e:  # 훅은 문제가 생기면 지나간다. 껍데기가 0 · 2 가 아닌 코드를 통과로 바꾸고 기록에 error 를 남긴다
        sys.stderr.write(f"⚠️ stage-reread 오류({type(e).__name__}) — 통과시킨다\n")
        rc = 1
    sys.exit(rc)
