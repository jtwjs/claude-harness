# 고정 진입점 claude-harness root (ADR-062). test.sh 가 source 한다.
# 플러그인 bin/ 은 켜진 버전 폴더째 Bash PATH 에 오른다. 명령은 자기 실제 위치로 플러그인 폴더를 풀어야
# 버전 · 현재 폴더 · 환경 변수와 상관없이 같은 글자로 스크립트를 부를 수 있다.
printf '\n[plugin-entry] claude-harness root — 자기 위치로 플러그인 폴더 한 줄\n'
_pe_src="$PLUGIN/bin/claude-harness"
_pe_plug="$TMP/pe/plug"   # 플러그인 폴더 사본(버전 폴더 흉내)
mkdir -p "$_pe_plug/.claude-plugin" "$_pe_plug/bin" "$TMP/pe/elsewhere" "$TMP/pe/pathdir"
printf '{"name":"claude-harness","version":"9.9.9"}\n' > "$_pe_plug/.claude-plugin/plugin.json"
[ -f "$_pe_src" ] && cp -p "$_pe_src" "$_pe_plug/bin/claude-harness"
_pe_want=$(cd "$_pe_plug" && pwd -P)

# $1=출력  → 한 줄 · 절대 경로 · 끝 / 없음 · 실제 폴더가 사본 플러그인 폴더면 0
_pe_is_plug() {
  [ "$(printf '%s\n' "$1" | wc -l | tr -d ' ')" = "1" ] || return 1
  case "$1" in /*) ;; *) return 1 ;; esac
  case "$1" in */) return 1 ;; esac
  [ -d "$1" ] && [ "$(cd "$1" && pwd -P)" = "$_pe_want" ]
}

# AC-1: 다른 현재 폴더에서, 엉뚱한 CLAUDE_PLUGIN_ROOT 가 있어도 자기 위치로 푼다
_pe_out=$(cd "$TMP/pe/elsewhere" && CLAUDE_PLUGIN_ROOT=/nonexistent "$_pe_plug/bin/claude-harness" root 2>/dev/null); _pe_code=$?
[ "$_pe_code" = "0" ] && _pe_is_plug "$_pe_out" && ok "entry_root_from_other_cwd" \
  || bad "entry_root_from_other_cwd" "exit=$_pe_code out=[$_pe_out] want=$_pe_want"

# AC-2: PATH 의 상대 링크로 불러도 링크를 따라간 실제 위치로 푼다
ln -s ../plug/bin/claude-harness "$TMP/pe/pathdir/claude-harness" 2>/dev/null
_pe_out=$(cd "$TMP/pe/elsewhere" && PATH="$TMP/pe/pathdir:$PATH" claude-harness root 2>/dev/null); _pe_code=$?
[ "$_pe_code" = "0" ] && _pe_is_plug "$_pe_out" && ok "entry_root_via_symlink" \
  || bad "entry_root_via_symlink" "exit=$_pe_code out=[$_pe_out] want=$_pe_want"

# AC-3: 인자 없음 → stdout 빈 값 · stderr 쓰는 법 한 줄 · 종료 2
_pe_out=$("$_pe_plug/bin/claude-harness" 2>"$TMP/pe/err0"); _pe_code=$?
_pe_err=$(cat "$TMP/pe/err0" 2>/dev/null)
[ "$_pe_code" = "2" ] && [ -z "$_pe_out" ] && [ "$_pe_err" = "쓰는 법: claude-harness root" ] && ok "entry_usage_without_args" \
  || bad "entry_usage_without_args" "exit=$_pe_code out=[$_pe_out] err=[$_pe_err]"

# AC-3: 모르는 인자 · 인자 둘 → 같은 꼴
_pe_ok=1
for _pe_args in "nope" "root extra" "ROOT"; do
  # shellcheck disable=SC2086
  _pe_out=$("$_pe_plug/bin/claude-harness" $_pe_args 2>"$TMP/pe/err1"); _pe_code=$?
  _pe_err=$(cat "$TMP/pe/err1" 2>/dev/null)
  if [ "$_pe_code" != "2" ] || [ -n "$_pe_out" ] || [ "$_pe_err" != "쓰는 법: claude-harness root" ]; then
    _pe_ok=0; _pe_why="args=[$_pe_args] exit=$_pe_code out=[$_pe_out] err=[$_pe_err]"; break
  fi
done
[ "$_pe_ok" = 1 ] && ok "entry_usage_on_unknown_arg" || bad "entry_usage_on_unknown_arg" "$_pe_why"

# AC-4: 플러그인 글의 스크립트 경로는 $(claude-harness root) 를 거친다 — ${CLAUDE_PLUGIN_ROOT} 는 경로로 읽은 글 · 셸에서
# 치환되지 않아 세션이 버전 경로를 손으로 적게 된다. hooks/ 아래는 Claude Code 가 치환하는 훅 등록 · 훅 스크립트라 뺀다
_pe_left=$(cd "$PLUGIN" && grep -rnE '\$\{CLAUDE_PLUGIN_ROOT\}/[^ `")]*\.(py|sh)' --exclude-dir=hooks . 2>/dev/null || true)
_pe_judge=$(grep -cF 'python3 "$(claude-harness root)/skills/sdd/scripts/tests_pass.py"' "$PLUGIN/skills/sdd/references/implement.md" 2>/dev/null)
[ -z "$_pe_left" ] && [ "${_pe_judge:-0}" -ge 1 ] && ok "entry_no_plugin_root_script_paths" \
  || bad "entry_no_plugin_root_script_paths" "남은 줄 $(printf '%s\n' "$_pe_left" | grep -c .)개: $(printf '%s\n' "$_pe_left" | head -3 | cut -c1-160) · 판정 줄 새 꼴 ${_pe_judge:-0}개"

# AC-5: sdd 는 버전 경로로 손 치환을 시키지 않고 claude-harness root 출력으로 바꿔 읽게 한다
_pe_sdd="$PLUGIN/skills/sdd/SKILL.md"
! grep -qF '명령에도 이 값을 넣는다' "$_pe_sdd" && grep -qF '`claude-harness root` 출력으로 바꿔 읽는다' "$_pe_sdd" \
  && ok "entry_sdd_no_manual_version_path" \
  || bad "entry_sdd_no_manual_version_path" "$(grep -nF 'CLAUDE_PLUGIN_ROOT` 변수 자리' "$_pe_sdd" | cut -c1-200)"
