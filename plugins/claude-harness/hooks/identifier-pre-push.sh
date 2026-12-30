#!/usr/bin/env bash
# pre-push(git 이 부름) — [identifier-pre-push] 나가는 커밋 · 태그 글 · 새 이름에 개인 식별자가 있으면 push 를 멈춘다 (ADR-079)
# 배경 사고: 명령 글자로 나가는 커밋을 추측하던 검사가 다른 커밋을 보고 통과시키는 꼴이 나왔다(2026-12-20)
# 경계: 이 훅이 git 설정으로 들어간 Claude 세션의 push / 사람이 Claude 밖에서 연 터미널의 push 는 걸리지 않는다
# 판정: git 이 표준 입력으로 준 줄(로컬 ref · 로컬 sha · 원격 ref · 원격 sha)이 가리키는 것을 목록 파일의 정규식과 견준다
# 예외(이유): 지우는 줄(나가는 것이 없다) · 그 원격에 이미 있는 커밋과 이름(이미 나갔다)
# 오탐 방지: 명령 글자를 읽지 않아 따옴표 · heredoc 을 가릴 일이 없다. 커밋 메시지 글자는 나가는 글이라 본다
# 틀리는 방향: 더 막기 — 공개된 뒤에는 되돌릴 수 없다
# 오류 처리: python3 없음은 경고하고 통과. 본체 예외 · 입력이나 목록을 못 읽음은 막는다(까닭은 ADR-061 결정 8 · ADR-079)
# 부르는 꼴: identifier-pre-push.sh --list <목록> <원격 이름> <원격 URL>. 뒤의 둘은 git 이 붙인다
set -uo pipefail
: "${HOME:=}"   # HOME 없이 push 해도 아래 기록 라이브러리가 set -u 로 죽지 않게 한다
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit identifier-pre-push   # pass · blocked · error · nopython

if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ identifier-pre-push: python3 없음 — push 전 식별자 검사가 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

# stdout(걸린 개수)은 push 출력에 섞이지 않게 여기서 받는다. 개수 없이 막혔으면 걸린 것이 아니라 검사를 못 한 것이다
n=$(python3 "$(dirname "${BASH_SOURCE[0]}")/lib/identifier_check.py" --pre-push "$@"); rc=$?
if [ "$rc" -eq 0 ]; then
  HOOK_RESULT=pass
elif [ "$rc" -eq 2 ] && [ -n "$n" ]; then
  HOOK_RESULT=blocked; HOOK_DETAIL="hits=$n"
else
  HOOK_RESULT=error; HOOK_DETAIL=blocked   # 0 이 아닌 종료라 git 이 push 를 멈춘다
fi
exit "$rc"
