#!/usr/bin/env bash
# PreToolUse(Bash) — 내보내기 전 식별자 검사(ADR-061). 나가는 명령(git push)이 내보낼 글에
#   사용자 목록 파일의 낱말 · 지금 홈 경로가 있으면 멈춘다(종료 2). 목록 파일이 없으면 아무것도 안 한다.
# 목록 파일: CLAUDE_PRIVATE_WORDS 가 있으면 그 경로, 없으면 플러그인 paths.json local.* 의 자리(lib/paths.py private-list).
#   레포 밖이라 공개 레포에 낱말을 두지 않는다(하네스 레포 ADR-071)
# 계약 파일을 못 읽으면(목록 자리를 모름) 내보내는 명령만 막고 다른 Bash 는 통과시킨다. 기록은 error(하네스 레포 ADR-071 결정 8)
#   한 줄에 정규식 하나다. 대소문자는 가리지 않는다
# push 는 이 세션에 pre-push 검사가 들어갔는지(표시, lib/identifier_session.py)에 따라 다르게 본다(ADR-079):
#   들어갔으면 건너뛰는 글자 · gh 쓰기 글 · 본문 파일만 보고, 나가는 커밋은 pre-push 하나가 본다(ADR-091). 안 들어갔으면 정해진 꼴만 통과시킨다
# 남는 구멍(ADR-091): 세션이 받은 환경과 git이 아닌 것으로 도는 push는 push 직전 검사가 있는 세션에서 어느 검사도 안 볼 수 있다.
#   꼴 셋이다: 다른 터미널 앱에 넣는 따옴표 안 push · 다른 git을 고른 push(앞에 `PATH=<다른 git 폴더>`를 붙이거나 git을 다른 경로로 부름) · `ssh`로 넘겨 도는 push
# 남는 구멍(사용자 결정): `$(…)`로 감싼 gh 쓰기(예: `URL=$(gh pr create --body-file <파일>)`)는 조각 읽기가 못 골라
#   본문 파일을 검사하지 않고 통과한다. 다시 볼 조건: 그 꼴로 본문의 식별자가 나간 일이 한 번이라도 날 때
# 검사 본체는 lib/identifier_check.py. 알림에 낱말 원문을 쓰지 않고, 훅 기록에는 걸린 개수만 남긴다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit identifier-check   # nolist · nopython · pass · blocked · error

# 목록 파일이 없으면 0.73.0 과 같다 — 검사하지 않고 출력도 없다
if [ -n "${CLAUDE_PRIVATE_WORDS:-}" ]; then
  list="$CLAUDE_PRIVATE_WORDS"
  [ -e "$list" ] || { HOOK_RESULT=nolist; exit 0; }
fi

# 사용자가 켠 검사라 꺼지는 조건은 소리 내서 꺼진다(block-dangerous-bash.sh 와 같은 꼴)
# python3 없음 경고는 목록이 없는 맥에서도 날 수 있다(목록 자리를 python 으로 풀기 때문이다)
if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ identifier-check: python3 없음 — 내보내기 전 식별자 검사가 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

lib="$(dirname "${BASH_SOURCE[0]}")/lib"
HOOK_INPUT=$(cat 2>/dev/null || true)
if [ -z "${CLAUDE_PRIVATE_WORDS:-}" ]; then
  if ! list=$(python3 "$lib/paths.py" private-list 2>/dev/null); then
    HOOK_RESULT=error   # 계약을 못 읽음 — 내보내는 명령만 막는다(종료 2), 다른 Bash 는 종료 0
    printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$lib/identifier_check.py" --contract-unreadable
    exit "${PIPESTATUS[1]}"
  fi
  [ -n "$list" ] || { HOOK_RESULT=nolist; exit 0; }
fi

# 표시는 push 글자가 있는 입력에서만 본다 — 다른 명령의 값을 늘리지 않는다
hook=off
case "$HOOK_INPUT" in
  *push*) [ "$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$lib/identifier_session.py" --state 2>/dev/null)" = on ] && hook=on ;;
esac
# 훅 입력 JSON 을 그대로 넘긴다. 종료 코드는 python 것만 본다(pipefail 이면 입력을 다 안 읽고 끝날 때 printf 의 141 이 섞인다).
# 알림은 python 이 stderr 에 쓰고, stdout 에는 막은 까닭만 낸다(걸린 개수 · skip · form · 오류면 빈 글)
n=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$lib/identifier_check.py" "$list" --hook "$hook"; exit "${PIPESTATUS[1]}"); rc=$?
case "$rc:$n" in
  0:*) HOOK_RESULT=pass ;;
  2:skip|2:form) HOOK_RESULT=blocked; HOOK_DETAIL="why=$n" ;;
  2:?*) HOOK_RESULT=blocked; HOOK_DETAIL="hits=$n" ;;
  *) HOOK_RESULT=error ;;
esac
exit "$rc"
