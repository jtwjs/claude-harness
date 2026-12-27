#!/usr/bin/env bash
# PreToolUse(Bash) — 통째 담기 막기(ADR-092). 연결된 git worktree 에서 연 세션이 같은 레포의 연결된 worktree 에
#   변경을 통째로 담는 꼴(경로 없는 git add -A · -u · --all, 경로가 . 뿐인 git add, git commit -a · --all)을 부르면 멈춘다(종료 2).
# 배경 사고: 나눔 모드에서 한 세션이 git commit -am 을 했고, 같은 작업 폴더에서 다른 세션이 아직 커밋하지 않은 변경이 쓸려 들어갔다.
# 경계: 워크트리 세션이 아니면(본 클론 · git 아닌 폴더) python3 을 띄우지 않고 출력 없이 끝난다(worktree-guard.sh 와 같은 조건).
# 판정 본체는 lib/commit_sweep.py. 틀리는 방향은 덜 막기다: 애매하면 통과(R-6). 본체가 0 · 2 가 아닌 코드로 끝나면 통과로 바꾼다.
# 훅 기록에는 결과와 걸린 꼴만 남긴다. 명령 원문은 남기지 않는다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || {
  hook_log_on_exit() { :; }; hook_read_head() { :; }; hook_read_rest() { HOOK_INPUT=$(cat 2>/dev/null || true); }
}
hook_log_on_exit commit-sweep   # notworktree · nopython · pass · blocked · error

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
  printf '⚠️ commit-sweep: python3 없음 — 통째 담기 막기가 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

# 훅 입력 JSON 을 그대로 넘긴다. 종료 코드는 python 것만 본다(worktree-guard.sh 와 같은 까닭). 알림은 python 이 stderr 에, stdout 첫 줄은 걸린 꼴이다
hook_read_rest
out=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$(dirname "${BASH_SOURCE[0]}")/lib/commit_sweep.py"; exit "${PIPESTATUS[1]}"); rc=$?
kind=$(printf '%s\n' "$out" | sed -n 1p)
case "$rc" in
  0) HOOK_RESULT=pass ;;
  2) HOOK_RESULT=blocked; HOOK_DETAIL="${kind:-?}" ;;
  *) HOOK_RESULT=error; exit 0 ;;
esac
exit "$rc"
