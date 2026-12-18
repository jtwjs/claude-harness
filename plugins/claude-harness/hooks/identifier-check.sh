#!/usr/bin/env bash
# PreToolUse(Bash) — 내보내기 전 식별자 검사(ADR-061). 나가는 명령(git push)이 내보낼 글에
#   사용자 목록 파일의 낱말 · 지금 홈 경로가 있으면 멈춘다(종료 2). 목록 파일이 없으면 아무것도 안 한다.
# 목록 파일: CLAUDE_PRIVATE_WORDS 가 있으면 그 경로, 없으면 플러그인 paths.json local.* 의 자리(lib/paths.py private-list:
#   새 자리 → 옛 자리 순, 옛 자리 목록으로 막을 때만 옮기라는 안내 한 줄). 레포 밖이라 공개 레포에 낱말을 두지 않는다(하네스 레포 ADR-071)
# 계약 파일을 못 읽으면(목록 자리를 모름) 내보내는 명령만 막고 다른 Bash 는 통과시킨다. 기록은 error(하네스 레포 ADR-071 결정 8)
#   한 줄에 정규식 하나다. 대소문자는 가리지 않는다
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
if [ -z "${CLAUDE_PRIVATE_WORDS:-}" ]; then
  # 옛 자리 안내는 여기서 버리고, 막을 때만 아래에서 한 번 더 불러 낸다(Bash 호출마다 소리를 내지 않는다)
  if ! list=$(python3 "$lib/paths.py" private-list 2>/dev/null); then
    HOOK_RESULT=error   # 계약을 못 읽음 — 내보내는 명령만 막는다(종료 2), 다른 Bash 는 종료 0
    python3 "$lib/identifier_check.py" --contract-unreadable
    exit $?
  fi
  [ -n "$list" ] || { HOOK_RESULT=nolist; exit 0; }
fi

# 표준 입력(훅 입력 JSON)을 그대로 넘긴다. 알림은 python 이 stderr 에 쓰고, stdout 에는 걸린 개수만 낸다
n=$(python3 "$lib/identifier_check.py" "$list"); rc=$?
case "$rc" in
  0) HOOK_RESULT=pass ;;
  2) HOOK_RESULT=blocked; HOOK_DETAIL="hits=${n:-?}" ;;
  *) HOOK_RESULT=error ;;
esac
# 막을 때만 옛 자리 안내 한 줄을 붙인다(옛 자리가 아니면 private-list 는 stderr 에 아무것도 안 쓴다)
if [ "$rc" = 2 ] && [ -z "${CLAUDE_PRIVATE_WORDS:-}" ]; then
  python3 "$lib/paths.py" private-list >/dev/null
fi
exit "$rc"
