#!/usr/bin/env bash
# Stop — [stop-gate] 켠 레포에서 바뀐 파일이 있는데 타입 검사가 실패하면 차례 끝을 한 번 막는다 (하네스 레포 ADR-090 D3)
# 배경 사고: 세션이 타입 오류나 깨진 테스트를 남긴 채 차례를 끝낸다
# 경계: git 최상위의 .claude/harness.json 에 hooks.stopGate 가 true 인 레포만 / 설정이 없거나 꺼졌거나 브랜치 시작점 뒤 바뀐 파일이 없으면 지나간다
# 판정: verify.typecheck(앱별 꼴이면 앱마다 그 폴더에서)가 실패하고 stop_hook_active 가 참이 아니면 막는다.
#   타입 검사가 통과하면 verify."$step".test 를 돌리고, 실패하면 알리기만 한다
# 예외(이유): 한 번 막은 뒤 이어 간 차례(stop_hook_active 참)는 막지 않는다 — 고치지 못한 채 끝나지 못하게 묶이지 않게.
#   구현 세션(첫 사람 프롬프트에 「세션 역할: 구현」)이거나 대화 기록을 못 읽으면 테스트를 돌리지 않는다(R-6). 테스트 실패로는 막지 않는다
#   검사를 못 돌린 것(종료 126 · 127이거나 출력에 셸의 명령 없음 줄)은 막지 않고 알린다 — 타입 오류가 아니다
# 오탐 방지: 셸 명령을 읽지 않는다. 설정에 적힌 검사 명령의 종료 코드와 출력 줄 끝(명령 없음)만 본다. 검사 출력은 받아 두고 훅의 표준 출력으로 흘리지 않는다
# 틀리는 방향: 덜 막기 — 끝을 막는 훅은 모든 차례에 걸려, 잘못 막으면 일이 선다
# 오류 처리: python3 없음 · 설정 못 읽음 · 판정 예외 · 검사가 120초를 넘음이면 지나간다(종료 0). 넘긴 검사는 프로세스 묶음째 끝낸다. 판정은 lib/stop_gate.py
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit stop-gate   # 끝나는 모든 경로에서 기록 한 줄 — skip · pass · blocked(typecheck) · warn
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=skip HOOK_DETAIL=error; exit 0; }
input=$(cat 2>/dev/null || true)
# python 출력: 첫 줄은 기록용(결과 \t 상세 \t git 최상위, 빈 칸은 -), 둘째 줄은 있을 때만 훅이 낼 JSON 한 줄
out=$(printf '%s' "$input" | python3 "$HERE/lib/stop_gate.py" 2>/dev/null)
rc=$?
meta="${out%%$'\n'*}"
body=""
[ "$out" = "$meta" ] || body="${out#*$'\n'}"
IFS=$'\t' read -r HOOK_RESULT HOOK_DETAIL REPO_ROOT <<EOF
$meta
EOF
[ "$HOOK_DETAIL" = - ] && HOOK_DETAIL=""
[ "$REPO_ROOT" = - ] && REPO_ROOT=""
[ -n "$REPO_ROOT" ] || REPO_ROOT="$PWD"
if [ "$rc" != 0 ] || [ -z "$HOOK_RESULT" ]; then
  HOOK_RESULT=skip HOOK_DETAIL=error; exit 0
fi
[ "$HOOK_RESULT" = blocked ] && HOOK_INPUT="$input"   # 거절 줄이 남는다(lib/rule_log.py deny)
[ -n "$body" ] && printf '%s\n' "$body"
exit 0
