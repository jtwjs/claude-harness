#!/usr/bin/env bash
# SessionStart — guard.prodDb 를 적었는데 운영 DB 주소를 못 읽으면 소리 내서 알린다. 비차단(exit 0).
# 조용히 꺼진 차단은 켜진 줄 알게 만든다(block-dangerous-bash 의 python3 경고와 같은 이유). 호스트 값은 출력하지 않는다.
# guard.prodDb 가 있는 레포에서는 이 가드가 못 막는 것 셋(GAPS)도 같은 알림에 늘 낸다 — 막히는 줄 알고 다른 길로 운영 DB 를 건드리지 않게.
# 결과: warn(주소나 설정 파일을 못 읽음. 설정을 읽었으면 못 막는 것도 같이 냄) · notice(잘 읽음, 못 막는 것만 냄) · clean(설정 없음) · nopython · norepo · nocfg
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit prod-db-check   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit
IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # 기록의 세션 칸에만 쓴다
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=norepo; exit 0; }
[ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=nocfg; exit 0; }
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
lines=$(python3 "$SCRIPT_DIR/lib/prod_db.py" status "$REPO_ROOT" 2>/dev/null) \
  || lines="판별 스크립트가 죽음(종료 코드 $?) — 이 상태면 Bash 명령마다 차단된다"
GAPS="이 가드가 못 막는 것: DB 도구 호출(MCP 등 Bash 밖) · 설정 파일 고침 · 값이 파일에 있는 compose 실행"
has_guard=$(python3 -I -c '
import json, sys
try:
    g = (json.load(open(sys.argv[1], encoding="utf-8")).get("guard") or {}).get("prodDb")
except Exception:
    g = None
print("1" if g else "")' "$REPO_ROOT/.claude/harness.json" 2>/dev/null) || has_guard=""
if [ -n "$lines" ]; then
  HOOK_RESULT=warn
  MSG="🔴 운영 DB 차단(guard.prodDb): $(printf '%s' "$lines" | paste -sd'·' -)"
  case "$lines" in
    "설정 파일을 못 읽음"*) ;;   # 고칠 것이 from 항목이 아니라 파일이다
    *) MSG="$MSG. harness.json 의 from 항목을 고친다" ;;
  esac
  [ -n "$has_guard" ] && MSG="$MSG. ⚠️ $GAPS"
elif [ -n "$has_guard" ]; then
  HOOK_RESULT=notice
  MSG="⚠️ 운영 DB 차단(guard.prodDb): $GAPS"
else
  HOOK_RESULT=clean; exit 0
fi
MSG="$MSG" python3 -I -c '
import json, os
m = os.environ["MSG"]
print(json.dumps({"systemMessage": m, "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": m}}, ensure_ascii=False))'
exit 0
