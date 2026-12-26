#!/usr/bin/env bash
# TDD Guard — PreToolUse[Write|Edit] (HARD BLOCK)
#
# 구현 파일을 쓰려는데 짝 테스트가 없으면 차단한다.
# 🔴 대상·면제는 하드코딩하지 않는다 — .claude/harness.json 의 tdd.include / tdd.exclude 를 읽는다.
#    (무엇을 테스트하고 무엇을 안 하는지의 '이유'는 .claude/rules/testing.md §0 이 정본이고,
#     이 훅의 exclude 는 그 표와 같은 내용을 가리켜야 한다. 어긋나면 막는 것과 적힌 것이 달라진다.)
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit tdd-guard   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit

REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=norepo; exit 0; }
[ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=nocfg; exit 0; }
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }

input=$(cat 2>/dev/null || true)
HOOK_INPUT="$input"
[ -n "$input" ] || { HOOK_RESULT=noinput; exit 0; }

# 판정은 lib/tdd_guard.py 가 한다. 막을 때는 deny JSON 한 줄, 아니면 결과 이름 한 단어(+ 탭 + 상세)를 stdout 에 — 기록용. JSON 만 그대로 내보낸다.
out=$(printf '%s' "$input" 2>/dev/null | python3 -I "$(dirname "${BASH_SOURCE[0]}")/lib/tdd_guard.py" "$REPO_ROOT")
case "$out" in
  "{"*) HOOK_RESULT=blocked; printf '%s\n' "$out" ;;
  "") HOOK_RESULT=error ;;   # python 이 죽음(예전처럼 통과)
  *) HOOK_RESULT="${out%%$'\t'*}" HOOK_DETAIL="${out#*$'\t'}" ;;
esac
exit 0
