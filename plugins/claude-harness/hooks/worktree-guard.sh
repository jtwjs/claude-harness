#!/usr/bin/env bash
# PreToolUse(Write|Edit · Bash) — 워크트리 경계 가드(ADR-064 · ADR-117). 링크된 git 워크트리에서 연 세션이
#   그 워크트리와 그 phase 워크트리(브랜치 `<내 브랜치>--<phase>`) 밖에 쓰려 하면 멈춘다(종료 2).
# 워크트리 세션이 아니면(본 클론 · git 아닌 폴더) python3 을 띄우지 않고 출력 없이 끝난다(결정 2).
# 판정 본체는 lib/worktree_guard.py. 판정이 애매하면 통과다(결정 9). 훅 기록에는 결과와 걸린 종류만 남긴다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || {
  hook_log_on_exit() { :; }; hook_read_head() { :; }; hook_read_rest() { HOOK_INPUT=$(cat 2>/dev/null || true); }
}
hook_log_on_exit worktree-guard   # notworktree · nopython · pass · blocked · error

hook_read_head   # 일찍 끝나는 길의 기록에도 세션이 남게 git 앞에서 받는다
base="${CLAUDE_PROJECT_DIR:-$PWD}"
dirs=$(git -C "$base" rev-parse --path-format=absolute --git-dir --git-common-dir 2>/dev/null) \
  || { HOOK_RESULT=notworktree; exit 0; }
gitdir=$(printf '%s\n' "$dirs" | sed -n 1p)
commondir=$(printf '%s\n' "$dirs" | sed -n 2p)
if [ -z "$gitdir" ] || [ -z "$commondir" ] || [ "$gitdir" = "$commondir" ]; then
  HOOK_RESULT=notworktree; exit 0
fi

if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ worktree-guard: python3 없음 — 워크트리 경계 가드가 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

# 훅 입력 JSON 을 그대로 넘긴다. 종료 코드는 python 것만 본다(identifier-check.sh 와 같은 까닭). 알림은 python 이 stderr 에 쓰고, stdout 첫 줄은 걸린 종류다
hook_read_rest
out=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$(dirname "${BASH_SOURCE[0]}")/lib/worktree_guard.py"; exit "${PIPESTATUS[1]}"); rc=$?
kind=$(printf '%s\n' "$out" | sed -n 1p)
case "$rc" in
  0) HOOK_RESULT=pass ;;
  2) HOOK_RESULT=blocked; HOOK_DETAIL="${kind:-?}" ;;
  *) HOOK_RESULT=error; exit 0 ;;
esac
exit "$rc"
