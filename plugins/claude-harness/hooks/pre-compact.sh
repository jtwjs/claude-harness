#!/usr/bin/env bash
# PreCompact(거름 없음 — 수동 · 자동 둘 다) — [pre-compact] 압축 요약에 남길 것을 지시로 넘긴다. 막지 않는다
# 배경 사고: 압축 뒤 세션이 단계 밖의 안 한 일(보내기로 한 보고 · 기다리는 답 · 미룬 측정)을 잃는다. 남는 자리가 요약뿐이다
# 경계: 플러그인이 켜진 모든 세션의 압축 / 하네스 설정이 없는 레포에서도 같은 글을 낸다(글이 레포에 기대지 않는다)
# 판정: 없다. 입력이 무엇이든 정해진 글 한 줄을 표준 출력으로 낸다. 종료 0 의 표준 출력이 요약을 만드는 지시로 들어간다
# 예외(이유): 없음
# 오탐 방지: 입력의 trigger 가 manual · auto 일 때만 기록의 상세 칸에 쓴다. 대화 내용 · 파일 내용 · 경로는 출력에 넣지 않는다
# 틀리는 방향: 덜 막기 — 입력을 못 읽어도 같은 글을 낸다. 압축을 막으면 세션이 이어지지 못한다
# 오류 처리: python3 없음 · 입력이 JSON 이 아님 · git 실패면 상세나 레포 칸만 달라진다. 어느 길로 끝나도 종료 0
set -uo pipefail
CARRYOVER='요약에 다음을 남긴다: 안 한 일 · 기다리는 답 · 미룬 측정과 그 까닭, 합의한 문서의 자리.'
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit pre-compact   # 끝나는 모든 경로에서 기록 한 줄 — pass(manual · auto · 빈 값)
HOOK_RESULT=pass
input=$(cat 2>/dev/null || true)
printf '%s\n' "$CARRYOVER"
REPO_ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || REPO_ROOT="$PWD"
HOOK_DETAIL=$(printf '%s' "$input" | python3 -c '
import json, sys
trigger = json.load(sys.stdin).get("trigger")
print(trigger if trigger in ("manual", "auto") else "")
' 2>/dev/null) || HOOK_DETAIL=""
exit 0
