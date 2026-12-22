#!/usr/bin/env bash
# PreToolUse(Read) — [whole-read] 레포가 정한 프롬프트 파일을 줄 수를 정해 잘라 읽지 못하게 막는다 (하네스 레포 ADR-090)
# 배경 사고: 프롬프트 파일을 앞 몇 줄만 읽으면 뒤쪽 지시가 안 보인 채 일한다. 사용자가 그 폴더의 파일은 통째로 읽게 정했다(2026-12-21)
# 경계: git 최상위의 .claude/harness.json 에 hooks.wholeRead(레포 기준 패턴 목록)가 있는 레포의 Read 만 / 설정 · 키가 없거나 목록이 비면 지나간다
# 판정: Read 입력에 limit 이 있거나 offset 이 1보다 크고, 파일이 git 최상위 안(실제 경로)이고 패턴에 맞고, 100KB 이하이고,
#   정한 범위가 파일 전체를 덮지 않을 때만 막는다
# 예외(이유): 100KB 를 넘는 파일은 통째로 읽기에 커서 막지 않는다. 범위가 전체를 덮으면(offset 1 이하 · limit 이 줄 수 이상) 막지 않는다
# 오탐 방지: 셸 명령을 읽지 않는다. Read 입력의 칸만 본다. 링크는 실제 경로로 풀어 레포 밖이면 보지 않는다
# 틀리는 방향: 덜 막기 — 잘못 막으면 프롬프트가 아닌 파일까지 통째로 읽어 차례가 느려지고 훅을 끄게 된다
# 오류 처리: python3 없음 · 설정이 JSON 이 아님 · 키의 꼴이 다름 · 판정 예외면 지나간다(종료 0, 기록 skip). 판정은 lib/whole_read.py
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit whole-read   # 끝나는 모든 경로에서 기록 한 줄 — pass · blocked(partial) · skip(off · error)
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=skip HOOK_DETAIL=error; exit 0; }
input=$(cat 2>/dev/null || true)
# stdout 은 기록용 한 줄(결과 \t 상세 \t git 최상위), 막을 때 알림은 python 이 stderr 에 바로 쓴다
out=$(printf '%s' "$input" | python3 "$HERE/lib/whole_read.py")
rc=$?
IFS=$'\t' read -r HOOK_RESULT HOOK_DETAIL REPO_ROOT <<EOF
$out
EOF
[ "$HOOK_DETAIL" = - ] && HOOK_DETAIL=""   # python 은 빈 칸을 - 로 낸다(이어진 탭이 합쳐져 칸이 밀리지 않게)
[ "$REPO_ROOT" = - ] && REPO_ROOT=""
[ -n "$REPO_ROOT" ] || REPO_ROOT="$PWD"
if [ "$rc" = 2 ]; then
  HOOK_RESULT=blocked HOOK_DETAIL=partial HOOK_INPUT="$input"   # 거절 줄이 남는다(lib/rule_log.py deny)
  exit 2
fi
[ "$rc" = 0 ] || { HOOK_RESULT=skip HOOK_DETAIL=error; }
exit 0
