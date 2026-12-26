#!/usr/bin/env bash
# PreToolUse(Write|Edit · Bash) — [tdd-guard] 짝 테스트가 없는 구현 파일을 쓰거나 커밋하는 것을 막는다
# 배경 사고: 세션이 코드를 모두 셸로 써서 이 훅이 한 번도 돌지 않았다(2026-12-26)
# 경계: .claude/harness.json 의 tdd.enabled 가 true 인 레포. 파일 수정 도구는 세션 폴더의 레포, 셸은 git commit 이 가는 레포의 설정을 본다 /
#   그 밖의 셸 명령은 보지 않는다. commit 이라는 글자가 없으면 python3 을 띄우지 않는다
# 판정: 대상 파일에 짝 테스트가 폴더에도 같은 커밋에도 없으면 막는다. 커밋은 그 커밋에 담길 내용으로 본다.
#   🔴 대상 · 면제는 하드코딩하지 않는다. tdd.include / tdd.exclude 를 읽는다.
#   (무엇을 테스트하고 무엇을 안 하는지의 이유는 .claude/rules/testing.md §0 이 정본이고, exclude 는 그 표와 같은 내용을 가리켜야 한다.
#    어긋나면 막는 것과 적힌 것이 달라진다.)
# 예외(이유): 테스트 파일 자체 · 선언만 있는 파일(시험할 동작이 없다) · 지운 파일과 내용 그대로 이름만 바꾼 파일(새 코드가 아니다) ·
#   병합 · cherry-pick · rebase · 되돌리기 중이거나 merge --squash 뒤(있던 코드를 옮기는 커밋이다) · 미리 보기(커밋을 만들지 않는다)
# 오탐 방지: 따옴표 · heredoc · 커밋 메시지 안 글자는 공통 함수(worktree_session.py pieces)가 가린다
# 틀리는 방향: 덜 막기. 셋만 더 막는다. 훅은 명령보다 먼저 돌아서 앞선 명령의 결과를 모른다. 앞의 둘은 커밋을 다음 명령으로 나누면 지나간다.
#   같은 명령에서 만들 파일은 내용을 몰라, 선언만 있는 파일이어도 막힌다 · 담긴 파일을 빼는 명령과 커밋을 한 호출에 쓰면 막힌다 ·
#   앞선 명령이 있는 호출에서 안 바뀐 짝 없는 파일을 add 에 글자로 적으면 막힌다. 그 경로를 빼면 지나간다
# 오류 처리: python3 없음 · 설정이나 입력이 깨짐 · git 상태를 못 읽음 · 본체 예외면 지나간다(종료 0). 기록에는 통과와 다른 이름을 남긴다. 본체는 lib/tdd_guard.py
# 훅 기록에는 결과와 걸린 종류만 남긴다. 커밋을 본 줄은 상세가 commit 이다. 명령 원문 · 파일 이름은 남기지 않는다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || {
  hook_log_on_exit() { :; }; hook_field() { HOOK_FIELD=""; }; hook_read_head() { :; }
  hook_read_rest() { HOOK_INPUT=$(cat 2>/dev/null || true); }
}
hook_log_on_exit tdd-guard   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit

HOOK_INPUT=""
hook_read_head
hook_field "$HOOK_INPUT" tool_name
root=""
if [ "$HOOK_FIELD" = Bash ]; then
  hook_read_rest
  case "$HOOK_INPUT" in
    *commit*) ;;
    *) HOOK_RESULT=pass; exit 0 ;;
  esac
  command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
else
  REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=norepo; exit 0; }
  [ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=nocfg; exit 0; }
  command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
  hook_read_rest
  [ -n "$HOOK_INPUT" ] || { HOOK_RESULT=noinput; exit 0; }
  root="$REPO_ROOT"
fi

# 판정은 lib/tdd_guard.py 가 한다. 막을 때는 deny JSON 한 줄, 아니면 결과 이름 한 단어(+ 탭 + 상세)를 stdout 에 — 기록용. JSON 만 그대로 내보낸다.
out=$(printf '%s' "$HOOK_INPUT" 2>/dev/null | python3 -I "$(dirname "${BASH_SOURCE[0]}")/lib/tdd_guard.py" "$root")
case "$out" in
  "{"*) HOOK_RESULT=blocked; [ "$HOOK_FIELD" != Bash ] || HOOK_DETAIL=commit; printf '%s\n' "$out" ;;
  "") HOOK_RESULT=error ;;   # python 이 죽음(예전처럼 통과)
  *) HOOK_RESULT="${out%%$'\t'*}" HOOK_DETAIL="${out#*$'\t'}" ;;
esac
exit 0
