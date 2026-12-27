#!/usr/bin/env bash
# PreToolUse(Bash) — [shared-commit] shared 가 아닌 워크트리에서 공유 파일이 담긴 커밋을 막는다 (하네스 레포 ADR-116)
# 배경 사고: 사용자가 훅으로 막기로 정함(2026-12-24)
# 경계: 연결된 git worktree 에서 연 세션의 git commit / 본 클론 · git 아닌 폴더의 세션은 python3 을 띄우지 않고 끝난다
# 판정: 커밋이 가는 폴더(cd · git -C 를 따라간 곳)의 워크트리로 본다. 공유 파일 목록은 그 워크트리의 .claude/harness.json worktree.sharedPaths 다.
#   경로 없는 git commit 은 이미 담긴 파일과 같은 호출의 앞선 git add · rm · mv 경로를, 경로를 준 git commit 은 그 경로만 본다.
#   add 와 commit 의 경로는 풀지 않고 git status 에 넘겨 바뀐 파일을 받는다. rm 과 mv 의 경로는 git ls-files 로 추적 파일을 받고,
#   mv 의 새 경로만 글자로 만든다. 같은 호출에 앞선 명령이 있으면, add 와 commit 에 글자로 적힌 공유 파일은 git 이 안 바뀌었다고 해도 센다
# 예외(이유): 병합 · cherry-pick · rebase 중(shared 에서 머지된 것을 받는 커밋이다) · shared 워크트리와 그 임시 · phase 워크트리 · 본 클론 ·
#   shared 워크트리가 없는 레포(고치러 갈 자리가 없다) · 목록이 없거나 빔 ·
#   미리 보기(--dry-run · --short · --porcelain · --long. 커밋을 만들지 않는다)
# 오탐 방지: 따옴표 · heredoc · 커밋 메시지 안 글자는 공통 함수(worktree_session.py pieces)가 가린다
# 틀리는 방향: 덜 막기. 둘만 더 막는다: 담긴 공유 파일을 빼는 명령과 커밋을 한 호출에 쓰면 막힌다(훅은 명령보다 먼저 돈다). 호출 둘로 나누면 지나간다.
#   앞선 명령이 있는 호출에서 안 바뀐 공유 파일을 글자로 적으면 막힌다. 그 경로를 빼면 지나간다
# 오류 처리: python3 없음 · 설정이 JSON 이 아님 · git 상태를 못 읽음 · 본체 예외면 지나간다(종료 0). 본체는 lib/shared_commit.py
# 훅 기록에는 결과와 걸린 종류만 남긴다. 명령 원문 · 파일 이름은 남기지 않는다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || {
  hook_log_on_exit() { :; }; hook_read_head() { :; }; hook_read_rest() { HOOK_INPUT=$(cat 2>/dev/null || true); }
}
hook_log_on_exit shared-commit   # notworktree · nopython · pass · blocked · error

hook_read_head   # 일찍 끝나는 길의 기록에도 세션이 남게 git 앞에서 받는다
base="${CLAUDE_PROJECT_DIR:-$PWD}"
dirs=$(git -C "$base" rev-parse --path-format=absolute --git-dir --git-common-dir 2>/dev/null) \
  || { HOOK_RESULT=notworktree; exit 0; }
gitdir=$(printf '%s\n' "$dirs" | sed -n 1p)
commondir=$(printf '%s\n' "$dirs" | sed -n 2p)
if [ -z "$gitdir" ] || [ -z "$commondir" ] || [ "$gitdir" = "$commondir" ]; then
  HOOK_RESULT=notworktree; exit 0
fi

hook_read_rest
# 빠른 길: commit 이라는 글자가 없으면 python3 을 띄우지 않는다
case "$HOOK_INPUT" in
  *commit*) ;;
  *) HOOK_RESULT=pass; exit 0 ;;
esac

if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ shared-commit: python3 없음 — 공유 파일 커밋 막기가 꺼져 있습니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

# 종료 코드는 python 것만 본다(worktree-guard.sh 와 같은 까닭). 알림은 python 이 stderr 에, stdout 첫 줄은 걸린 종류다
out=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$(dirname "${BASH_SOURCE[0]}")/lib/shared_commit.py"; exit "${PIPESTATUS[1]}"); rc=$?
kind=$(printf '%s\n' "$out" | sed -n 1p)
case "$rc" in
  0) HOOK_RESULT=pass ;;
  2) HOOK_RESULT=blocked; HOOK_DETAIL="${kind:-?}" ;;
  *) HOOK_RESULT=error; exit 0 ;;
esac
exit "$rc"
