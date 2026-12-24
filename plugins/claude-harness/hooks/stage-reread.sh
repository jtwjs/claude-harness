#!/usr/bin/env bash
# PreToolUse(Bash · Write|Edit) — [stage-reread] 대화가 압축된 뒤 지금 단계의 글을 통째로 다시 읽지 않은 세션이 파일을 고치거나 커밋하지 못하게 막는다 (하네스 레포 ADR-119)
# 배경 사고: 단계 도중 압축된 세션이 단계 글을 다시 읽지 않고 고치고 커밋했다(지난 기록에서 35번 가운데 32번)
# 경계: 하네스가 깔린 레포에서 sdd 단계가 열린 세션과 구현 세션의 파일 수정 도구 · git commit / 압축이 없던 세션 · 단계 줄도 구현 세션 표시도 없는 세션 · 다른 셸 명령은 보지 않는다
# 판정: 대화 기록의 마지막 단계 줄이 「단계 시작:」이면 그 단계의 글을, 단계가 없고 첫 입력에 「세션 역할: 구현」이 있으면 구현 글을 요구한다.
#   마지막 압축 뒤에 읽기 도구로 그 글을 모두 통째로 읽어 성공한 줄이 없으면 막는다. 셸로 읽은 것 · 일부만 읽은 것은 세지 않는다
# 예외(이유): 서브에이전트의 호출은 지나간다. 훅이 받는 기록이 부모 것이라, 부모가 압축되면 서브에이전트까지 막힌다
# 오탐 방지: 따옴표 · heredoc · 커밋 메시지 안 글자는 공통 함수(worktree_session.py pieces)가 가리고, 줄 끝 주석은 떼고 본다(shared_commit.py commands_only). 기록이 늦게 적힐 수 있어 잠깐 기다려 다시 읽는다
# 틀리는 방향: 덜 막기 — 기록을 못 읽는데 막으면 글을 읽어도 풀리지 않아 세션이 멈춘다
# 오류 처리: python3 없음 · 기록 경로 없음 · 기록을 못 엶 · 도구 호출 줄이 하나도 없음 · 본체 예외면 지나간다(종료 0). 본체는 lib/stage_reread.py
# 훅 기록에는 결과와 `<수정|커밋>:<단계>`만 남긴다. 명령 원문과 파일 경로는 남기지 않는다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit stage-reread   # noword · nopython · pass · blocked · error

HOOK_INPUT=$(cat 2>/dev/null || true)
# 빠른 길: 셸 호출인데 명령에 commit 이라는 글자가 없으면 python3 을 띄우지 않는다. 폴더 경로에 든 글자는 세지 않게 command 칸만 본다
is_bash=$(printf '%s' "$HOOK_INPUT" | LC_ALL=C grep -oE '"tool_name"[[:space:]]*:[[:space:]]*"Bash"' 2>/dev/null || true)
if [ -n "$is_bash" ]; then
  command_field=$(printf '%s' "$HOOK_INPUT" | LC_ALL=C grep -oE '"command"[[:space:]]*:[[:space:]]*"([^"\\]|\\.)*"' 2>/dev/null || true)
  case "$command_field" in
    *commit*) ;;
    *) HOOK_RESULT=noword; exit 0 ;;
  esac
fi

if ! command -v python3 >/dev/null 2>&1; then
  printf '⚠️ stage-reread: python3 없음 — 압축 뒤 단계 글을 읽었는지 보지 못합니다\n' >&2
  HOOK_RESULT=nopython; exit 0
fi

# 종료 코드는 python 것만 본다(worktree-guard.sh 와 같은 까닭). 알림은 python 이 stderr 에, stdout 첫 줄은 걸린 종류다
out=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 "$(dirname "${BASH_SOURCE[0]}")/lib/stage_reread.py"; exit "${PIPESTATUS[1]}"); rc=$?
kind=$(printf '%s\n' "$out" | sed -n 1p)
case "$rc" in
  0) HOOK_RESULT=pass ;;
  2) HOOK_RESULT=blocked; HOOK_DETAIL="${kind:-?}" ;;
  *) HOOK_RESULT=error; exit 0 ;;
esac
exit "$rc"
