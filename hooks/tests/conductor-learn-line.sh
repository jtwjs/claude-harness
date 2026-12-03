# conductor-context — 지휘 현황 끝 「안 옮긴 학습용 결과 N개」 한 줄(ADR-033 결정 4). test.sh 가 source 한다.
# 지휘 판정 조건: 0개면 줄 없음 · 저장 스크립트(learn_path.py list)가 없거나 실패하면 그 줄만 없고 나머지 현황은 그대로 · 훅은 0으로 끝난다.
# 지휘 설정 · 저장 폴더 설정 · gh · tracks_status 는 모두 임시 폴더의 가짜다. 실제 ~/.claude 를 읽지 않는다.
printf '\n[conductor-learn-line] 지휘 현황 — 안 옮긴 explain 학습용 결과 한 줄\n'
_ll_d="$(cd "$TMP" && pwd -P)/_ll_"; rm -rf "$_ll_d"
mkdir -p "$_ll_d/seat" "$_ll_d/out" "$_ll_d/plugin/.claude-plugin"
printf '{"name":"claude-harness","version":"0.1.0"}\n' > "$_ll_d/plugin/.claude-plugin/plugin.json"
printf '#!/bin/sh\nexit 0\n' > "$_ll_d/ts"; chmod +x "$_ll_d/ts"
printf '#!/bin/sh\necho "[]"\n' > "$_ll_d/gh"; chmod +x "$_ll_d/gh"
printf 'import sys\nprint("/x/2026-12-01-fake.html")\nsys.exit(1)\n' > "$_ll_d/fail.py"   # 출력은 있지만 실패 — 그 출력을 세면 안 된다
git -C "$_ll_d" init -q lr && git -C "$_ll_d/lr" -c user.email=t@t -c user.name=t commit -q --allow-empty -m init
git -C "$_ll_d/lr" remote add origin https://github.com/acme/lr.git
printf '{"seat":"%s","repos":["%s"]}' "$_ll_d/seat" "$_ll_d/lr" > "$_ll_d/conductor.json"
printf '{"dir":"%s"}' "$_ll_d/out" > "$_ll_d/learn.json"

_ll_run() { # $1 CLAUDE_EXPLAIN_LEARN_SCRIPT 값(빈 값이면 변수를 빼서 훅 옆 learn_path.py 를 쓴다) → _ll_rc · _ll_ctx
  local raw
  if [ -n "$1" ]; then
    raw="$(cd "$_ll_d/seat" && printf '{}' | env CLAUDE_CONDUCTOR_CONFIG="$_ll_d/conductor.json" CLAUDE_CONDUCTOR_GH="$_ll_d/gh" CLAUDE_CONDUCTOR_TS="$_ll_d/ts" \
      CLAUDE_PLUGIN_ROOT="$_ll_d/plugin" CLAUDE_EXPLAIN_LEARN_CONFIG="$_ll_d/learn.json" CLAUDE_EXPLAIN_LEARN_SCRIPT="$1" bash "$HOOKS/conductor-context.sh" 2>/dev/null)"; _ll_rc=$?
  else
    raw="$(cd "$_ll_d/seat" && printf '{}' | env -u CLAUDE_EXPLAIN_LEARN_SCRIPT CLAUDE_CONDUCTOR_CONFIG="$_ll_d/conductor.json" CLAUDE_CONDUCTOR_GH="$_ll_d/gh" CLAUDE_CONDUCTOR_TS="$_ll_d/ts" \
      CLAUDE_PLUGIN_ROOT="$_ll_d/plugin" CLAUDE_EXPLAIN_LEARN_CONFIG="$_ll_d/learn.json" bash "$HOOKS/conductor-context.sh" 2>/dev/null)"; _ll_rc=$?
  fi
  _ll_ctx="$(printf '%s' "$raw" | python3 -c 'import json,sys; print(json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"])' 2>/dev/null)"
}
_ll_repo_ok() { printf '%s\n' "$_ll_ctx" | grep -qF -- '- lr — '; }   # 레포 현황 줄이 그대로 나왔나
_ll_has_line() { printf '%s\n' "$_ll_ctx" | grep -qF '안 옮긴 학습용 결과'; }

# ── 1개 → 현황 끝에 한 줄 + 목록 명령 ──
printf 'x\n' > "$_ll_d/out/2026-12-01-a.html"; printf 'x\n' > "$_ll_d/out/2026-12-01-a.wrong.md"; printf 'x\n' > "$_ll_d/out/notes.md"
_ll_run ""
_ll_last="$(printf '%s\n' "$_ll_ctx" | tail -n 1)"
if [ "$_ll_rc" = 0 ] && _ll_repo_ok && printf '%s' "$_ll_last" | grep -qF '안 옮긴 학습용 결과 1개' && printf '%s' "$_ll_last" | grep -qF 'learn_path.py list'; then
  ok "learn_line_one_file — HTML 1개(짝 목록 · 다른 파일은 안 셈) → 현황 끝 「안 옮긴 학습용 결과 1개」 + 목록 명령"
else bad "learn_line_one_file" "rc=$_ll_rc last=[$_ll_last] ctx=[$_ll_ctx]"; fi

# ── 0개 → 줄 없음 ──
mkdir -p "$_ll_d/empty"; printf '{"dir":"%s"}' "$_ll_d/empty" > "$_ll_d/learn.json"
_ll_run ""
if [ "$_ll_rc" = 0 ] && _ll_repo_ok && ! _ll_has_line; then
  ok "learn_line_zero_files — 학습용 파일 0개 → 줄 없음, 레포 현황 그대로"
else bad "learn_line_zero_files" "rc=$_ll_rc ctx=[$_ll_ctx]"; fi
printf '{"dir":"%s"}' "$_ll_d/out" > "$_ll_d/learn.json"   # 아래 실패 경우는 파일 1개 자리에서 본다 — 줄이 없으면 스크립트를 못 쓴 탓이다

# ── 스크립트가 없다 → 그 줄만 없고 현황 그대로 · 0 ──
_ll_run "$_ll_d/nope.py"
if [ "$_ll_rc" = 0 ] && _ll_repo_ok && ! _ll_has_line; then
  ok "learn_line_script_missing — 저장 스크립트 없음 → 그 줄만 빠지고 현황 · exit 0 그대로"
else bad "learn_line_script_missing" "rc=$_ll_rc ctx=[$_ll_ctx]"; fi

# ── 스크립트가 실패한다(출력이 있어도) → 그 줄만 없고 현황 그대로 · 0 ──
_ll_run "$_ll_d/fail.py"
if [ "$_ll_rc" = 0 ] && _ll_repo_ok && ! _ll_has_line; then
  ok "learn_line_script_fails — 저장 스크립트 실패 → 출력을 세지 않고 그 줄만 빠짐, 현황 · exit 0 그대로"
else bad "learn_line_script_fails" "rc=$_ll_rc ctx=[$_ll_ctx]"; fi
