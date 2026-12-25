#!/usr/bin/env bash
# PostToolUse(Write|Edit) — 변경 파일 자동 포맷 (JS/TS/MD 계열 prettier · Kotlin ktlint)
# 실패해도 차단하지 않음 (exit 0 보장)
# 결과: formatted · nofmt(도구가 있는데 실패) · notool(도구가 없음) · norepo · nocfg · noinput · nofile · excluded · ignore
# 도구 찾기: prettier 는 편집한 파일의 폴더부터 레포 맨 위까지 node_modules/.bin/prettier 를 찾아 직접 부른다(npx 를 부르지 않는다). ktlint 는 PATH
set -uo pipefail
. "$(dirname "${BASH_SOURCE[0]}")/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit auto-format   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit

# 하네스가 깔린 레포에서만 동작한다.
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { HOOK_RESULT=norepo; exit 0; }
[ -f "$REPO_ROOT/.claude/harness.json" ] || { HOOK_RESULT=nocfg; exit 0; }

input=$(cat 2>/dev/null || true)
HOOK_INPUT="$input"
file_path=$(printf '%s' "$input" | python3 -I -c "import json,sys; d=json.load(sys.stdin); print(d.get('tool_input',{}).get('file_path',''))" 2>/dev/null || echo "")

[ -z "$file_path" ] && { HOOK_RESULT=noinput; exit 0; }
[ -f "$file_path" ] || { HOOK_RESULT=nofile; exit 0; }

# 제외 경로
case "$file_path" in
  */node_modules/*|*/dist/*|*/.next/*|*/build/*|*/.turbo/*|*/coverage/*|*/.gradle/*) HOOK_RESULT=excluded; exit 0 ;;
  *.generated.ts|*.generated.tsx) HOOK_RESULT=excluded; exit 0 ;;
esac

# Kotlin — ktlint CLI 가 PATH 에 있을 때만 (gradle 태스크는 편집마다 돌리기엔 느리다)
case "$file_path" in
  *.kt|*.kts)
    HOOK_DETAIL=ktlint
    command -v ktlint >/dev/null 2>&1 || { HOOK_RESULT=notool; exit 0; }
    HOOK_RESULT=nofmt
    ktlint -F --log-level=error "$file_path" >/dev/null 2>&1 && HOOK_RESULT=formatted
    exit 0 ;;
esac

# 대상 확장자만
case "$file_path" in
  *.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.md|*.json|*.css|*.html) ;;
  *) HOOK_RESULT=ignore; exit 0 ;;
esac

# prettier — 편집한 파일의 폴더부터 레포 맨 위까지 올라가며 node_modules/.bin/prettier 를 찾는다.
# npx 는 부르지 않는다: 없을 때 npx 가 내려받기를 시도하거나 느리게 실패하고, 기록에서 「도구 없음」과 「실패」를 가르지 못했다
HOOK_DETAIL=prettier
prettier="" app=""
abs="$(cd "$(dirname "$file_path")" 2>/dev/null && pwd -P)/$(basename "$file_path")"
dir="$(cd "$(dirname "$file_path")" 2>/dev/null && pwd -P)" || dir=""
root="$(cd "$REPO_ROOT" 2>/dev/null && pwd -P)" || root="$REPO_ROOT"
# 레포 맨 위 아래가 아니면 찾지 않는다 — 레포 밖 실행 파일을 부르지 않는다
case "$dir" in
  "$root"|"$root"/*) ;;
  *) dir="" ;;
esac
while [ -n "$dir" ]; do
  if [ -x "$dir/node_modules/.bin/prettier" ]; then prettier="$dir/node_modules/.bin/prettier"; app="$dir"; break; fi
  [ "$dir" = "$root" ] && break
  dir="$(dirname "$dir")"
done
[ -n "$prettier" ] || { HOOK_RESULT=notool; exit 0; }
# 앱 폴더가 레포 맨 위와 다르면, 맨 위의 무시 파일(.prettierignore)에 든 파일인지 맨 위에서 먼저 묻는다.
# 앱 폴더에서 부르면 맨 위 무시 파일을 읽지 않아 생성물이 다시 포맷된다. 묻기가 실패하거나 출력을 못 읽으면 그대로 포맷한다
if [ "$app" != "$root" ]; then
  info=$( (cd "$root" && "$prettier" --file-info "$abs") 2>/dev/null ) \
    && printf '%s' "$info" | grep -Eq '"ignored"[[:space:]]*:[[:space:]]*true' \
    && { HOOK_RESULT=excluded; exit 0; }
fi
HOOK_RESULT=nofmt
# 찾은 node_modules 가 있는 앱 폴더에서 부른다 — 그 앱의 prettier 설정 · 무시 파일을 읽게. 파일은 절대 경로로 넘긴다(입력이 상대 경로여도)
(cd "$app" && "$prettier" --write --log-level warn "$abs") >/dev/null 2>&1 && HOOK_RESULT=formatted || true

exit 0
