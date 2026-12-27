#!/usr/bin/env bash
# PreToolUse(Bash) — [var-hangul] 셸 변수 바로 뒤에 한글이 붙은 명령을 알린다. 막지 않는다 (하네스 레포 ADR-122)
# 배경 사고: 다른 세션을 여는 명령의 첫 지시에 "$B를 읽고 …"라고 써서 파일 경로 자리가 비었다. 셸이 「B를」을 변수 이름으로 읽었고 오류는 없었다
# 경계: 모든 세션의 Bash / 변수 이름이 영문이나 _ 로 시작하는 것만. $1 같은 자리 인자는 보지 않는다
# 판정: 셸이 값을 넣는 자리의 $이름 바로 뒤에 한글(음절 · 자모)이 오면 한 줄을 알린다. 큰따옴표 안 · 따옴표 밖 · 따옴표 없는 heredoc 본문이 그 자리다
# 예외(이유): ${이름} 뒤의 한글은 보지 않는다 — 이름의 끝이 정해져 있다. 역슬래시로 막은 $ 는 글자 그대로라 보지 않는다
# 오탐 방지: 작은따옴표 안 · $'…' 안 · 주석 · 끝 표시를 따옴표로 감싼 heredoc 본문은 가리고 본다.
#   공통 함수 mask_quotes(shell_parse.py)는 셸이 값을 넣는 큰따옴표 안도 가려서 쓰지 못한다. 가림은 lib/var_hangul.py 에 따로 둔다
# 틀리는 방향: 덜 알리기 — 잘못 뜨는 알림이 잦으면 진짜 알림도 안 읽는다
# 오류 처리: python3 없음 · 입력 못 읽음 · 본체 예외면 아무것도 내지 않는다. 어떤 경우에도 종료 0 이다
# 훅 기록에는 결과와 걸린 이름의 수만 남긴다. 변수 이름과 명령 글은 남기지 않는다.
set -u   # pipefail 을 켜지 않는다 — grep -q 가 먼저 끝나 printf 가 끊긴 것을 「못 찾음」으로 읽는다
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit var-hangul   # noword · nopython · pass · notice · error

IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # cat 대신 read 인 까닭은 lib/hook-log.sh 에 있다
# 빠른 길: $이름 바로 뒤에 ASCII 가 아닌 바이트나 \u(JSON 이 한글을 적는 다른 꼴)가 없으면 python3 을 띄우지 않는다
case "$HOOK_INPUT" in
  *'$'*) ;;
  *) HOOK_RESULT=noword; exit 0 ;;
esac
printf '%s' "$HOOK_INPUT" 2>/dev/null | LC_ALL=C grep -qE '\$[A-Za-z_][A-Za-z0-9_]*(\\u|[^ -~])' 2>/dev/null \
  || { HOOK_RESULT=noword; exit 0; }
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }

# 본체 출력: 첫 줄은 걸린 이름의 수, 둘째 줄은 있을 때만 훅이 낼 JSON 한 줄
out=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$(dirname "${BASH_SOURCE[0]}")/lib/var_hangul.py" 2>/dev/null) \
  || { HOOK_RESULT=error; exit 0; }
case "$out" in
  0) HOOK_RESULT=pass ;;
  *$'\n'*) HOOK_RESULT=notice; HOOK_DETAIL="${out%%$'\n'*}"; printf '%s\n' "${out#*$'\n'}" ;;
  *) HOOK_RESULT=error ;;
esac
exit 0
