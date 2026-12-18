#!/usr/bin/env bash
# PreToolUse(Bash) — 내보내기 전 식별자 검사(ADR-061). 나가는 명령(git push)이 내보낼 글에
#   사용자 목록 파일의 낱말 · 지금 홈 경로가 있으면 멈춘다(종료 2). 목록 파일이 없으면 아무것도 안 한다.
# 목록 파일: CLAUDE_PRIVATE_WORDS 가 있으면 그 경로, 없으면 ~/.config/claude-dotfiles/company-patterns (레포 밖, 공개 레포에 낱말을 두지 않는다)
#   dotfiles sync 가 읽는 파일과 같은 파일 · 같은 꼴(한 줄에 정규식 하나)이다. 대소문자는 가리지 않는다
# 검사 본체는 lib/identifier_check.py. 알림에 낱말 원문을 쓰지 않고, 훅 기록에는 걸린 개수만 남긴다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit identifier-check   # nolist · nopython · pass · blocked · error

list="${CLAUDE_PRIVATE_WORDS:-$HOME/.config/claude-dotfiles/company-patterns}"
# 목록 파일이 없으면 0.73.0 과 같다 — python 을 띄우지 않고 출력도 없다
[ -e "$list" ] || { HOOK_RESULT=nolist; exit 0; }

# 사용자가 켠 검사라 꺼지는 조건은 소리 내서 꺼진다(block-dangerous-bash.sh 와 같은 꼴)
if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ identifier-check: python3 없음 — 내보내기 전 식별자 검사가 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

# 표준 입력(훅 입력 JSON)을 그대로 넘긴다. 알림은 python 이 stderr 에 쓰고, stdout 에는 걸린 개수만 낸다
n=$(python3 "$(dirname "${BASH_SOURCE[0]}")/lib/identifier_check.py" "$list"); rc=$?
case "$rc" in
  0) HOOK_RESULT=pass ;;
  2) HOOK_RESULT=blocked; HOOK_DETAIL="hits=${n:-?}" ;;
  *) HOOK_RESULT=error ;;
esac
exit "$rc"
