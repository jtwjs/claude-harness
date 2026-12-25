#!/usr/bin/env bash
# SessionStart — AI-Readiness 점수를 조용히 잰다. 글을 내지 않는다. 비차단(exit 0).
# 배경 사고: 이 채점은 hooks.json 어디에도 등록돼 있지 않았고, 다시 재라는 환기만 94세션 떴다. 실행은 0번이었다(2026-10-11).
# 경계: .claude/harness.json 이 있고 활발한 git 레포의 세션 시작 / 그 밖의 폴더에서는 조용히 빠진다.
# 판정: 마지막 채점 뒤 14일 이상 + 활발한 레포(lib/active-repo.sh: 최근 14일 커밋 20건·활동일 3일)면 채점을 **백그라운드로** 시작한다.
#   리포트가 없으면 활발한 레포인지만 본다. (2026-10-12: 7일·커밋 20건 → 2주·활발한 레포만)
#   큰 레포는 5초가 걸려(실측: 사내 레포 C 5.17s, 사내 레포 D 0.85s) 세션 시작을 막지 않는다.
# 예외(이유): 같은 날 폴더가 있으면 다시 띄우지 않는다. 뒤에서 채점하는 중일 수 있다.
# 오탐 방지: 해당 없음. 셸 명령을 해석하지 않는다.
# 틀리는 방향: 덜 재기 — 못 재면 다음 세션에 다시 본다.
# 오류 처리: git · python3 · 채점기가 없으면 조용히 빠진다. 채점이 실패하면 빈 날짜 폴더를 지운다.
#
# 점수가 떨어졌다는 알림은 뺐다(사용자, 2026-12-26). 채점은 남긴다. harness-doctor 의 「점수」 칸이 여기 쌓인 앞 점수와 견준다.
#
# 레포에 쓰는 것: .claude/reports/<날짜>/ai-readiness-score.json 뿐이다. .claude/reports/ 는 .git/info/exclude 에도 넣어
#   gitignore 가 없는 옛 레포에서도 git status 에 뜨지 않게 한다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit weekly-readiness-check   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit
IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # hook 입력(JSON) 소비 — 기록의 세션 칸에만 쓴다

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"          # 🔴 채점기는 '플러그인'에, 리포트는 '프로젝트'에
command -v git >/dev/null 2>&1 || { HOOK_RESULT=nogit; exit 0; }
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=norepo; exit 0; }
[ -n "$REPO_ROOT" ] || { HOOK_RESULT=norepo; exit 0; }
[ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=nocfg; exit 0; }
# 본 레포(메인 워크트리) 기준으로 잰다 — 워크트리마다 재면 새 워크트리 첫 세션마다 채점이 돌고,
# 리포트가 워크트리와 함께 지워져 점수가 쌓이지 않는다(2026-10-11 리뷰).
COMMON="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null)"
case "$COMMON" in */.git) [ -d "${COMMON%/.git}" ] && REPO_ROOT="${COMMON%/.git}" ;; esac
cd "$REPO_ROOT" 2>/dev/null || { HOOK_RESULT=norepo HOOK_DETAIL="cd 실패"; exit 0; }
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }

SCORER="$PLUGIN_ROOT/skills/harness-doctor/scripts/score.py"
[ -f "$SCORER" ] || { HOOK_RESULT=noscorer; exit 0; }
OUT_DIR=".claude/reports"
DATE="$(date +%F)"
GAP_DAYS=14
# shellcheck source=lib/active-repo.sh
. "$SCRIPT_DIR/lib/active-repo.sh" 2>/dev/null || { HOOK_RESULT=nolib; exit 0; }
HINT_DIR="${CLAUDE_SKILL_HINTS_DIR:-$HOME/.claude/skill-hints}"
HINT_KEY="$(printf '%s' "$REPO_ROOT" | tr '/' '-')"
# 옛 판이 남긴 상태줄 권고 파일과 본 날짜 기록을 지운다. 이제 고쳐 쓰는 곳이 없어서, 안 지우면 옛 권고가 상태줄에 계속 뜬다.
rm -f "$HINT_DIR/$HINT_KEY.readiness" "$HINT_DIR/$HINT_KEY.readiness-seen" 2>/dev/null || true

# ── 0. 리포트 폴더를 이 맥에서 git 제외 ─────────────────────────────────────
EXCLUDE="$(git rev-parse --git-path info/exclude 2>/dev/null)"
if [ -n "$EXCLUDE" ]; then
  case "$EXCLUDE" in /*) ;; *) EXCLUDE="$REPO_ROOT/$EXCLUDE" ;; esac
  mkdir -p "$(dirname "$EXCLUDE")" 2>/dev/null
  grep -qxF '.claude/reports/' "$EXCLUDE" 2>/dev/null || printf '.claude/reports/\n' >> "$EXCLUDE" 2>/dev/null || true
fi

# ── 1. 채점할 때가 됐으면 백그라운드로 ──────────────────────────────────────
# 결과 파일이 있는 날짜만 센다 — 채점이 중간에 죽어 빈 폴더가 남으면 14일 동안 다시 안 재는 일이 생긴다(2026-10-11 리뷰).
last="$(for x in "$OUT_DIR"/*/ai-readiness-score.json; do [ -f "$x" ] && basename "$(dirname "$x")"; done 2>/dev/null \
  | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' | sort | tail -1)"
due=0
HOOK_RESULT=clean
if active_repo "$REPO_ROOT"; then
  if [ -z "$last" ]; then
    due=1
  else
    days=$(python3 -I -c "import datetime,sys; print((datetime.date.today()-datetime.date.fromisoformat(sys.argv[1])).days)" "$last" 2>/dev/null || echo 0)
    [ "${days:-0}" -ge "$GAP_DAYS" ] && due=1
  fi
fi
if [ "$due" = 1 ] && [ ! -d "$OUT_DIR/$DATE" ]; then   # 같은 날 두 번 띄우지 않는다(백그라운드 채점 중일 수 있다)
  mkdir -p "$OUT_DIR/$DATE" 2>/dev/null || { HOOK_DETAIL="리포트 폴더 못 만듦"; exit 0; }
  HOOK_RESULT=scoring
  run() {
    # score.py 인자는 repo · --json · --markdown · --quiet 뿐이다. 실패하면 빈 날짜 폴더를 지운다(채점했다고 믿지 않게).
    python3 "$SCORER" "$REPO_ROOT" --quiet --json "$OUT_DIR/$DATE/ai-readiness-score.json" >/dev/null 2>&1 \
      || rm -rf "$OUT_DIR/$DATE" 2>/dev/null
  }
  if [ -n "${CLAUDE_READINESS_SYNC:-}" ]; then run; else ( run & ) >/dev/null 2>&1; fi   # 테스트만 동기 실행
fi

exit 0
