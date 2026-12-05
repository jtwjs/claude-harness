# plugins/claude-harness/scripts/local_verify.py — 레포 verify 의 lint · test 가 통과했을 때만 머리 커밋에 local-test 상태를 올린다(ADR-039). test.sh 가 source 한다.
# 임시 레포(origin/main 뒤에 커밋이 더 있는 브랜치)에서 플러그인 스크립트를 그 자리 그대로 부른다(옆의 base-branch.sh 도 진짜).
# verify 명령은 $_plv_d/cmd.log 에 한 줄 남기고 PLV_LINT · PLV_TEST 로 끝난다. 가짜 gh 는 인자를 남긴다. 진짜 GitHub 은 부르지 않는다.
printf '\n[plugin-local-verify] local_verify.py — 통과했을 때만 local-test 상태\n'
_plv_d="$TMP/_plv_"; mkdir -p "$_plv_d/bin" "$_plv_d/r/.claude"
cat > "$_plv_d/bin/gh" <<FAKE
#!/bin/sh
printf '%s\n' "\$*" >> "$_plv_d/gh.log"
exit 0
FAKE
chmod +x "$_plv_d/bin/gh"
_plv_git() { git -C "$_plv_d/r" -c user.email=t@t -c user.name=t "$@"; }
(cd "$_plv_d/r" && git init -q -b main && printf 'x\n' > a.txt && git add -A && git -c user.email=t@t -c user.name=t commit -qm i && git update-ref refs/remotes/origin/main HEAD)
_plv_base="$(git -C "$_plv_d/r" rev-parse HEAD)"
_plv_git checkout -q -b work
# harness.json 을 쓰고 커밋한다 — 트리가 깨끗해야 스크립트가 돈다. $1 = verify JSON
_plv_cfg() {
  printf '{"git":{"baseBranch":"main"},"verify":%s}\n' "$1" > "$_plv_d/r/.claude/harness.json"
  _plv_git add -A && _plv_git commit -qm cfg
}
_plv_run() {
  rm -f "$_plv_d/gh.log" "$_plv_d/cmd.log"
  (cd "$_plv_d/r" && PATH="$_plv_d/bin:$PATH" PLV_LOG="$_plv_d" PLV_LINT="$1" PLV_TEST="$2" python3 "$PLUGIN/scripts/local_verify.py" >"$_plv_d/out" 2>&1)
  echo $?
}
_plv_statuses() { cat "$_plv_d/gh.log" 2>/dev/null | grep -c 'statuses/'; }   # gh 가 안 불려 기록이 없으면 0
_plv_why() { printf 'exit=%s cmd=[%s] gh=[%s] %s' "$1" "$(cat "$_plv_d/cmd.log" 2>/dev/null | tr '\n' ' ')" "$(cat "$_plv_d/gh.log" 2>/dev/null)" "$(tr '\n' ' ' < "$_plv_d/out")"; }
_PLV_LINT='printf '"'"'lint %s\\n'"'"' \"${PWD##*/}\" >> \"$PLV_LOG/cmd.log\"; exit ${PLV_LINT:-0}'
_PLV_TEST='printf '"'"'test %s\\n'"'"' \"${PWD##*/}\" >> \"$PLV_LOG/cmd.log\"; echo PLV-OUT-MARK; exit ${PLV_TEST:-0}'

# AC-1 lint 가 실패하면 test 가 통과해도 상태를 올리지 않는다
_plv_cfg "{\"lint\":\"$_PLV_LINT\",\"test\":\"$_PLV_TEST\"}"
_plv_c=$(_plv_run 1 0)
[ "$_plv_c" = 1 ] && grep -q '^lint ' "$_plv_d/cmd.log" 2>/dev/null && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_lint_fail_no_status — lint 실패면 local-test 를 올리지 않는다" \
  || bad "plugin_lv_lint_fail_no_status" "$(_plv_why "$_plv_c")"

# AC-2 lint · test 가 통과하면 머리 sha 로 local-test 성공을 한 번 올린다. 설명에 레포 경로 · 명령 출력이 없고, 출력 끝은 화면에 보인다
_plv_head="$(git -C "$_plv_d/r" rev-parse HEAD)"
_plv_c=$(_plv_run 0 0)
_plv_line="$(grep 'statuses/' "$_plv_d/gh.log" 2>/dev/null)"
[ "$_plv_c" = 0 ] && [ "$(_plv_statuses)" = 1 ] \
  && printf '%s' "$_plv_line" | grep -q -- "-X POST" \
  && printf '%s' "$_plv_line" | grep -qF "statuses/$_plv_head" \
  && printf '%s' "$_plv_line" | grep -qF "state=success" \
  && printf '%s' "$_plv_line" | grep -qF "context=local-test" \
  && ! printf '%s' "$_plv_line" | grep -qF "PLV-OUT-MARK" \
  && ! printf '%s' "$_plv_line" | grep -qF "$_plv_d" \
  && grep -qF 'PLV-OUT-MARK' "$_plv_d/out" \
  && ok "plugin_lv_pass_posts_head — 통과면 머리 커밋에 local-test 성공 한 번, 설명에 경로 · 출력 없음" \
  || bad "plugin_lv_pass_posts_head" "$(_plv_why "$_plv_c")"

# AC-3 커밋 안 된 변경이 있으면 명령을 돌리지 않고 멈춘다
printf 'x\n' > "$_plv_d/r/dirty.txt"
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && [ ! -e "$_plv_d/cmd.log" ] && [ "$(_plv_statuses)" = 0 ] && grep -q '커밋 안 된 변경' "$_plv_d/out" \
  && ok "plugin_lv_dirty_tree_no_run — 변경이 남으면 명령도 상태도 없이 멈춘다" \
  || bad "plugin_lv_dirty_tree_no_run" "$(_plv_why "$_plv_c")"
rm -f "$_plv_d/r/dirty.txt"

# AC-5 앱별 verify 면 앱마다 그 폴더에서 돌리고, 하나라도 실패하면 상태가 없다
mkdir -p "$_plv_d/r/appa" "$_plv_d/r/appb"; : > "$_plv_d/r/appa/.keep"; : > "$_plv_d/r/appb/.keep"
_PLV_FAILB='printf '"'"'test %s\\n'"'"' \"${PWD##*/}\" >> \"$PLV_LOG/cmd.log\"; exit 1'
_plv_cfg "{\"appa\":{\"test\":\"$_PLV_TEST\"},\"appb\":{\"test\":\"$_PLV_FAILB\"}}"
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && grep -qx 'test appa' "$_plv_d/cmd.log" 2>/dev/null && grep -qx 'test appb' "$_plv_d/cmd.log" 2>/dev/null && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_app_fail_no_status — 앱마다 그 폴더에서 돌고, 한 앱이 실패하면 상태 없음" \
  || bad "plugin_lv_app_fail_no_status" "$(_plv_why "$_plv_c")"

# AC-6 verify 에 lint · test 가 없으면 검증한 것이 없으니 상태를 올리지 않는다
_plv_cfg '{"format":"true"}'
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_no_commands_no_status — lint · test 가 없으면 상태 없음" \
  || bad "plugin_lv_no_commands_no_status" "$(_plv_why "$_plv_c")"

# AC-7 $step.test 가 있고 시작점이 HEAD 가 아니면 {since} 에 브랜치 시작점(origin/main 과의 merge-base)이 들어간다
_PLV_STEP='printf '"'"'step %s\\n'"'"' {since} >> \"$PLV_LOG/cmd.log\"; exit ${PLV_TEST:-0}'
_plv_cfg "{\"test\":\"$_PLV_TEST\",\"\$step\":{\"test\":\"$_PLV_STEP\"}}"
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 0 ] && grep -qx "step $_plv_base" "$_plv_d/cmd.log" 2>/dev/null && ! grep -q '^test ' "$_plv_d/cmd.log" && [ "$(_plv_statuses)" = 1 ] \
  && ok "plugin_lv_step_since — \$step.test 의 {since} 에 브랜치 시작점" \
  || bad "plugin_lv_step_since" "$(_plv_why "$_plv_c")"

# AC-8 pull_request 트리거 워크플로가 있으면 명령도 상태도 없이 종료 3
mkdir -p "$_plv_d/r/.github/workflows"
printf 'on:\n  pull_request:\njobs: {}\n' > "$_plv_d/r/.github/workflows/ci.yml"
_plv_git add -A && _plv_git commit -qm ci
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 3 ] && [ ! -e "$_plv_d/cmd.log" ] && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_pr_ci_skips — PR CI 가 있으면 건너뛴다(종료 3)" \
  || bad "plugin_lv_pr_ci_skips" "$(_plv_why "$_plv_c")"
_plv_git rm -rq .github && _plv_git commit -qm noci

# AC-4 검증 중 머리 커밋이 바뀌면 상태를 올리지 않는다(test 명령이 커밋을 하나 더 만든다)
_PLV_MOVE='git -c user.email=t@t -c user.name=t commit -q --allow-empty -m moved; exit 0'
_plv_cfg "{\"test\":\"$_PLV_MOVE\"}"
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_head_moved_no_status — 검증 중 머리가 바뀌면 상태 없음" \
  || bad "plugin_lv_head_moved_no_status" "$(_plv_why "$_plv_c")"

# 리뷰 🟡-1: $step.test 만 있고 test 가 없는데 시작점을 못 구하면(기준 브랜치 없음) test 를 건너뛴 채 lint 만으로 통과시키지 않는다
_PLV_STEPFAIL='printf '"'"'step %s\\n'"'"' {since} >> \"$PLV_LOG/cmd.log\"; exit 1'
printf '{"verify":{"lint":"%s","$step":{"test":"%s"}}}\n' "$_PLV_LINT" "$_PLV_STEPFAIL" > "$_plv_d/r/.claude/harness.json"
_plv_git add -A && _plv_git commit -qm cfg-nobase
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_step_only_no_base_no_status — 쓸 수 있는 test 가 없으면 lint 만으로 올리지 않는다" \
  || bad "plugin_lv_step_only_no_base_no_status" "$(_plv_why "$_plv_c")"

# 리뷰 🟡-2: 검증 명령이 추적 파일을 고치면(머리는 그대로) 상태를 올리지 않는다
_PLV_TOUCH='printf '"'"'y\\n'"'"' >> a.txt; exit 0'
_plv_cfg "{\"test\":\"$_PLV_TOUCH\"}"
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_tree_changed_no_status — 검증 중 추적 파일이 바뀌면 상태 없음" \
  || bad "plugin_lv_tree_changed_no_status" "$(_plv_why "$_plv_c")"
_plv_git checkout -q -- a.txt

# 리뷰 🟢(지킬 것 ①): git 설정이 새 파일을 숨겨도(status.showUntrackedFiles=no) 커밋 안 된 새 파일이 있으면 돌리지 않는다
_plv_cfg "{\"test\":\"$_PLV_TEST\"}"
_plv_git config status.showUntrackedFiles no
printf 'x\n' > "$_plv_d/r/untracked-new.txt"
_plv_c=$(_plv_run 0 0)
[ "$_plv_c" = 1 ] && [ ! -e "$_plv_d/cmd.log" ] && [ "$(_plv_statuses)" = 0 ] \
  && ok "plugin_lv_untracked_hidden_no_run — 숨긴 새 파일도 커밋 안 된 변경으로 센다" \
  || bad "plugin_lv_untracked_hidden_no_run" "$(_plv_why "$_plv_c")"
rm -f "$_plv_d/r/untracked-new.txt"; _plv_git config --unset status.showUntrackedFiles
