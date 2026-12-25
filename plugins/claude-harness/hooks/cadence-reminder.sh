#!/usr/bin/env bash
# SessionStart — 레포에 깔린 하네스 버전이 설치본과 다르면 한 줄로 알린다. 비차단(exit 0).
# 배경 사고: 깔린 템플릿 사본은 릴리스 뒤 낡는데, harness-doctor §0 은 사람이 돌릴 때만 잡는다(ADR-018 B-10).
# 경계: .claude/harness.json 이 있는 git 레포의 세션 시작 / 그 밖의 폴더에서는 조용히 빠진다.
# 판정: 레포의 harness.version 과 설치본 plugin.json 의 version 이 다르면 알린다.
# 예외(이유): 레포 값이 비었거나 없으면(템플릿 기본값 "") 비교하지 않는다. 견줄 것이 없다.
# 오탐 방지: 해당 없음. 셸 명령을 해석하지 않는다.
# 틀리는 방향: 덜 알리기 — 알림일 뿐이고, 버전은 harness-doctor §0 이 다시 본다.
# 오류 처리: git · python3 이 없거나 버전을 못 읽으면 조용히 넘어간다.
#
# 고침 커밋 수 · 글 크기 · 그날 첫 세션 점검 지시는 뺐다(사용자, 2026-12-26). 알림이 점검 실행으로 이어지지 않았다.
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit cadence-reminder   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit
IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # hook 입력(JSON) 소비 — 기록의 세션 칸에만 쓴다

# 플러그인 훅 실행이면 CLAUDE_PLUGIN_ROOT 가 있고, 테스트 · 직접 실행이면 이 스크립트 폴더의 상위다. 아래 cd 전에 정한다(상대 경로로 실행돼도 풀리게).
PLUGIN_ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

command -v git >/dev/null 2>&1 || { HOOK_RESULT=nogit; exit 0; }
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=norepo; exit 0; }
[ -n "$REPO_ROOT" ] || { HOOK_RESULT=norepo; exit 0; }
[ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=nocfg; exit 0; }
cd "$REPO_ROOT" 2>/dev/null || { HOOK_RESULT=norepo HOOK_DETAIL="cd 실패"; exit 0; }

# 옛 판이 남긴 상태줄 권고 파일 둘을 지운다. 이제 고쳐 쓰는 곳이 없어서, 안 지우면 옛 권고가 상태줄에 계속 뜬다.
HINT_DIR="${CLAUDE_SKILL_HINTS_DIR:-$HOME/.claude/skill-hints}"
HINT_KEY="$(printf '%s' "$REPO_ROOT" | tr '/' '-')"
rm -f "$HINT_DIR/$HINT_KEY" "$HINT_DIR/$HINT_KEY.doctor-date" 2>/dev/null || true

# 값의 큰따옴표 · 역슬래시는 지운다. 아래에서 JSON 으로 직접 싼다.
read_ver() { python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); v=(d.get(sys.argv[2]) or {}).get("version") if sys.argv[2] else d.get("version"); print(v if isinstance(v,str) else "")' "$1" "${2:-}" 2>/dev/null | tr -d '"\\'; }
repo_ver="$(read_ver .claude/harness.json harness)"
inst_ver="$(read_ver "$PLUGIN_ROOT/.claude-plugin/plugin.json")"
HOOK_RESULT=clean
if [ -n "$repo_ver" ] && [ -n "$inst_ver" ] && [ "$repo_ver" != "$inst_ver" ]; then
  HOOK_RESULT=drift HOOK_DETAIL="${repo_ver}→${inst_ver}"
  msg="⚠️ 하네스 ${repo_ver} → ${inst_ver}, /harness-init 업그레이드 모드"
  # SessionStart 는 stdout JSON 의 additionalContext 를 컨텍스트로 넣는다
  printf '{"systemMessage":"%s","hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$msg" "$msg"
fi

exit 0
