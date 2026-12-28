#!/usr/bin/env python3
"""PostToolBatch · Stop — [한국어 답변] 세션이 영어로 쓰면 한국어로 돌아오게 알린다. 이 맥 전용(플러그인 아님)

배경 사고: 「한국어로 쓴다」는 글 규칙이 실려 있는데도 30일 동안 일하는 중간 글 8,110개 중 1,268개,
    마지막 답 9,971개 중 253개가 영어였다(2026-12-21에 셈).
경계: 사람이 여는 세션의 중간 글과 마지막 답 / 서브에이전트(agent_id) · 무인 실행(claude -p)은 걸리지 않는다.
판정: 코드 블록 · 백틱 · 주소 · 파일 경로 · 인용 줄(>)을 뺀 글에서, 두 글자 이상 영어 낱말이 MIN_WORDS개 이상이고
    한글 글자 수보다 많으면 영어다.
    - PostToolBatch: 방금 끝난 도구를 부른 응답의 글만 본다. 도구 묶음마다 한 번 돌고 응답마다 글이 달라서,
      기록을 남기지 않아도 같은 글을 두 번 알리지 않는다. 막지 않고 알리기만 한다.
      대화 기록은 이 훅보다 늦게 써지기도 한다(72~82ms로 잼). 그 응답이 나타날 때까지 WAIT_SECONDS까지 기다린다.
    - Stop: 마지막 답이 영어면 한 번 다시 쓰게 한다. 다시 쓴 답(stop_hook_active)은 영어여도 통과시킨다.
예외(이유): 마지막 사용자 글이 영어로 써 달라거나 번역해 달라고 했으면 조용하다(시킨 일이다).
오탐 방지: 명령 · 코드 · 오류 원문은 위에서 뺀다. 커밋 메시지와 파일에 쓴 글은 도구 입력이라 보지 않는다.
틀리는 방향: 덜 잡기. 잘못 걸리면 멀쩡한 답을 다시 써서 시간과 토큰이 든다.
한계: MIN_WORDS개보다 짧은 영어 글은 놓친다. 코드 표시 없이 길게 옮긴 영어 원문은 걸릴 수 있다.
    영어로 써 달라는 말이 마지막 글보다 앞에 있었거나, 긴 글의 뒤쪽에 있었으면 걸린다(기록의 lastPrompt는
    200자쯤에서 잘린다). 그때 할 일은 알림 글에 적었다.
    Stop 알림음을 켠 폴더에서는 마지막 답을 다시 쓰면 알림음도 한 번 더 난다.
    CLAUDE_CODE_ENTRYPOINT는 공식 문서에 없는 값이다. 사라지면 무인 실행에도 걸린다.
오류 처리: 입력 · 기록을 못 읽거나 예외가 나면 통과시킨다. 시간 상한은 settings.json의 timeout이고,
    넘으면 Claude Code가 훅을 끊고 통과시킨다.
"""
import json
import os
import re
import sys
import time

MIN_WORDS = 6
TAIL_BYTES = 1024 * 1024  # 대화 기록은 수백 MB까지 커져서 끝부분만 읽는다
WAIT_SECONDS = 1.0  # 대화 기록은 늦게 써진다. 방금 쓴 글이 나타날 때까지 기다리는 상한
QUOTE_CHARS = 120
NOT_PROSE = re.compile(
    r"```[\s\S]*?(?:```|\Z)"  # 코드 블록
    r"|`[^`\n]*`"
    r"|\]\([^)\n]*\)"  # 마크다운 링크의 주소
    r"|https?://\S+"
    r"|[\w.~-]*/[\w./~-]+"  # 파일 경로
    r"|^[ \t]*>.*$",  # 인용 줄
    re.M,
)
ASKED_ENGLISH = re.compile(
    r"영어로\s*(?!\S*지\s*말)[^\s?.!]+?\s*(?:줘|주세요|달라)"
    r"|영문으로|영작"
    r"|\A(?![\s\S]*(?:한국어|한글|우리말)로)[\s\S]*번역해"
    r"|\bin English\b|\btranslate\b(?![\s\S]*\bKorean\b)",
    re.I,
)


def is_english(text):
    prose = NOT_PROSE.sub(" ", text)
    words = len(re.findall(r"[A-Za-z]{2,}", prose))
    return words >= MIN_WORDS and words > len(re.findall(r"[가-힣]", prose))


def tail_lines(path):
    with open(path, "rb") as f:
        size = f.seek(0, os.SEEK_END)
        f.seek(max(0, size - TAIL_BYTES))
        return f.read().split(b"\n")


def text_before_tools(lines, tool_ids):
    """방금 끝난 도구를 부른 응답의 글. 그 응답이 기록에 아직 없으면 None"""
    message_id, texts = None, []
    for line in reversed(lines):
        if b'"type":"assistant"' not in line:
            continue
        try:
            message = json.loads(line)["message"]
        except (ValueError, KeyError, TypeError):  # 잘린 첫 줄 · 다른 꼴의 줄
            continue
        blocks = message.get("content") or []
        if message_id is None:
            if any(b.get("id") in tool_ids for b in blocks):
                message_id = message.get("id")
        elif message.get("id") != message_id:
            break
        if message_id is not None:
            texts[:0] = [b["text"] for b in blocks if b.get("type") == "text"]
    return None if message_id is None else "\n".join(texts)


def asked_english(lines):
    for line in reversed(lines):
        if b'"type":"last-prompt"' in line:
            try:
                return bool(ASKED_ENGLISH.search(json.loads(line).get("lastPrompt") or ""))
            except ValueError:
                continue
    return False


def main():
    data = json.load(sys.stdin)
    if data.get("agent_id") or os.environ.get("CLAUDE_CODE_ENTRYPOINT", "").startswith("sdk"):
        return
    event = data.get("hook_event_name")
    if event == "Stop":
        if data.get("stop_hook_active"):
            return
        text = data.get("last_assistant_message") or ""
        if not is_english(text):
            return
        lines = tail_lines(data["transcript_path"])
    elif event == "PostToolBatch":
        tool_ids = {c.get("tool_use_id") for c in data.get("tool_calls") or []}
        deadline = time.monotonic() + WAIT_SECONDS
        while True:
            lines = tail_lines(data["transcript_path"])
            text = text_before_tools(lines, tool_ids)
            if text is not None or time.monotonic() > deadline:
                break
            time.sleep(0.02)
        if not text or not is_english(text):
            return
    else:
        return
    if asked_english(lines):
        return

    quote = " ".join(text.split())
    quote = quote[:QUOTE_CHARS] + ("…" if len(quote) > QUOTE_CHARS else "")
    if event == "Stop":
        out = {
            "decision": "block",
            "reason": f"[한국어 답변] 마지막 답이 영어예요: 「{quote}」\n"
            "같은 내용을 한국어로 다시 써 주세요. 도구를 부르거나 일을 더 하지 않아요.\n"
            "사용자가 영어로 써 달라고 한 답이면 「요청대로 영어로 썼어요」 한 줄만 쓰면 돼요.",
        }
    else:
        out = {
            "hookSpecificOutput": {
                "hookEventName": event,
                "additionalContext": f"[한국어 답변] 방금 쓴 글이 영어예요: 「{quote}」\n"
                "지금부터 사용자에게 보이는 글은 한국어로 이어 써 주세요. 하던 일은 그대로 계속해요.\n"
                "사용자가 영어로 써 달라고 한 글 · 커밋 메시지 같은 영어 산출물 · 오류 원문은 영어 그대로 두면 돼요.",
            }
        }
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
