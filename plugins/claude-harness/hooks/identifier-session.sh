#!/usr/bin/env bash
# SessionStart(모두) — [identifier-session] 막지 않는다. pre-push 식별자 검사를 이 Claude 세션의 환경에만 넣는다 (ADR-079)
# 배경 사고: 명령 글자로 나가는 커밋을 추측하던 검사가 다른 커밋을 보고 통과시키는 꼴이 나왔다(2026-12-20)
# 경계: 비공개 목록 파일이 있는 컴퓨터의 Claude 세션과 그 세션이 띄운 터미널 / 사람이 Claude 밖에서 연 터미널은 걸리지 않는다
# 판정: 목록 파일이 있고, 임시 레포에서 git 이 우리 훅을 켜진 채 잡으면 환경 파일에 넣고 세션 번호로 표시를 남긴다
# 예외(이유): 목록이 없으면 아무것도 넣지 않는다(검사를 켜지 않은 사람이다)
# 오탐 방지: 명령을 읽지 않는다
# 틀리는 방향: 덜 넣기 — 표시가 없으면 명령 검사(identifier-check.sh)가 정해진 꼴만 통과시킨다
# 오류 처리: 어떤 경우에도 종료 0 · 출력 없음. 넣지 못한 까닭은 훅 기록에만 남긴다
set -uo pipefail
: "${HOME:=}"
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit identifier-session   # injected · nolist · nogit · nopython · error

IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # 기록의 세션 칸과 본체가 같이 쓴다
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
# 본체의 출력은 세션 글에 섞이지 않게 여기서 받는다
out=$(python3 "$(dirname "${BASH_SOURCE[0]}")/lib/identifier_session.py" 2>/dev/null <<<"$HOOK_INPUT") || out=error
case "$out" in
  injected|nolist|nogit) HOOK_RESULT="$out" ;;
  *) HOOK_RESULT=error; HOOK_DETAIL="${out#error}"; HOOK_DETAIL="${HOOK_DETAIL# }" ;;
esac
exit 0
