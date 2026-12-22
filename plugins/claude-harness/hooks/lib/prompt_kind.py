#!/usr/bin/env python3
"""사람이 친 프롬프트인지 가른다. hypothesis-gate.sh 와 rule_log.py signal 이 같이 쓴다(하네스 레포 ADR-090).

kind(prompt) → 0 거름 · 3 plannotator 답(머리 줄 없음) · 4 plannotator 답(머리 줄 있음) · 1 사람.
CLI: 표준 입력 훅 입력 JSON 의 prompt 를 갈라 그 값으로 끝난다. JSON 이 아니거나 prompt 가 글자가 아니면 1.

사람이 친 게 아닌 턴(세션 간 메시지만)은 거른다(ADR-019 D3 · #17) — 줄 수 · hyp 비율이 희석되지 않게.
표식: CLI 가 그 턴의 프롬프트를 「Another Claude session sent a message:」 + <cross-session-message …>…</cross-session-message>
  + 「This came from another Claude session …」 안내 문단으로 감싼다. 같은 세션의 서브에이전트 · 팀원 보고는 같은 머리에
  <agent-message …>…</agent-message> + 「That "other Claude session" is an agent …」 문단. 셋을 걷어 내고 남는 글이 없을 때만 거른다.
  ADR-026 D4: 백그라운드 완료(<task-notification> 블록만) ·
  플러그인 메시지(「The … plugin sent a message:」 머리 줄 + 본문) · 압축 뒤 이어 가기 요약(머리 문장 + 본문)도 거른다.
  ADR-028 결정 6 · ADR-083: 세션 간 전달 알림 · 멈춤 알림(「[Cross-session delivery notice]」 · 「[Cross-session idle notice]」 한 줄)도
  거른다 — 지휘 자리에도 그대로 온다.
  머리 문구를 말로 꺼낸 한 줄 프롬프트는 거르지 않는다(머리 줄 뒤 줄바꿈까지 요구한다).
  #17: 상태판의 `[seat] <낱말> …` 깨움 줄만 있는 턴도 거른다(보낸 쪽이 human 으로 기록돼 글 꼴로만 가른다).
  ADR-053: plannotator 답(Inbox 답 · 설계서 · 계획 승인 답)은 거르지 않는다(3 · 4).
  훅은 CLI 가 머리 줄을 붙이기 전 원래 글을 받는 것으로 본다(추정, #17 — 대화 기록에는 머리 줄 붙은 글이 남는다).
  그래서 머리 줄 있는 꼴(4)과 없는 꼴(3)을 둘 다 알아본다.
  입력이 깨졌거나 판별이 안 되면 사람 프롬프트로 본다(1).
"""
import json
import re
import sys

# plannotator 답 본문 첫 줄: 「Plannotator Inbox: <제목> (<id>)」 · 「Plannotator: <이름> (pn-<hex>) …」
PN = re.compile(r"Plannotator Inbox: [^\n]*\([^)\n]+\)[ \t]*(?:\n|\Z)|Plannotator: [^\n]*\(pn-[0-9a-f]+\)")
TASK = re.compile(r"<task-notification>.*?</task-notification>", re.S)
BLOCK = re.compile(r"<(cross-session-message|agent-message)\b[^>]*>.*?</\1>", re.S)


def kind(p):
    if not isinstance(p, str):
        return 1
    t = p.strip()
    # ADR-026 D4 — 사람이 치지 않은 턴. 통째로 그 꼴일 때만 거른다(사람 글이 붙으면 사람 입력)
    if PN.match(t):
        return 3   # plannotator 답, 머리 줄 없음
    m = re.match(r"The ([\w.@/-]+) plugin sent a message:[ \t]*\n", t)
    if m:
        return 4 if m.group(1) == "plannotator" and PN.match(t[m.end():].lstrip()) else 0   # 그 밖 플러그인 메시지는 거른다
    if re.fullmatch(r"(?:\[seat\] [a-z]+ [^\n]*\s*)+", t):
        return 0   # 상태판 깨움(#17)
    if re.match(r"This session is being continued from a previous conversation that ran out of context\.[^\n]*\n", t):
        return 0   # 압축 뒤 이어 가기 요약
    if re.fullmatch(r"\[Cross-session (?:delivery|idle) notice\][^\n]*", t):
        return 0   # 세션 간 전달 · 멈춤 알림 — CLI 가 보내는 한 줄. 아래에 사람 글이 붙으면 사람 입력
    if TASK.search(t) and not TASK.sub("", t).strip():
        return 0   # 백그라운드 완료
    if not BLOCK.search(p):
        return 1
    rest = BLOCK.sub("", p).replace("Another Claude session sent a message:", "")
    rest = re.sub(r"(?:This came from another Claude session\b|That \x22other Claude session\x22 is an agent\b).*?(?:\n\s*\n|\Z)", "", rest, flags=re.S)
    return 1 if rest.strip() else 0


def main():
    try:
        p = json.loads(sys.stdin.read()).get("prompt")
    except Exception:
        return 1
    return kind(p)


if __name__ == "__main__":
    try:
        code = main()
    except Exception:
        code = 1
    sys.exit(code)
