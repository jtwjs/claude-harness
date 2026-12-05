# scripts/local-verify.sh — 평소 검증이 통과했을 때만 머리 커밋에 local-test 커밋 상태를 올린다(ADR-034 결정 1). test.sh 가 source 한다.
# ADR-039 결정 5: 껍데기가 플러그인 공용 스크립트(local_verify.py)를 부르고, 공용 스크립트가 이 레포 꼴의 verify($step.test = hooks/test.sh --since {since})를 돈다.
# 임시 레포(main 커밋 하나 + origin/main)에서 /bin/bash 로 돌린다 — macOS 기본 bash 3.2 에서만 나는 파싱 오류를 잡으려고.
# 가짜 hooks/test.sh(LV_CODE 로 끝남, 불린 인자를 남김) · 가짜 gh(인자를 남김). 진짜 GitHub · 진짜 테스트는 부르지 않는다.
printf '\n[local-verify] local-verify.sh — 통과했을 때만 local-test 체크\n'
_lv_d="$TMP/_lv_"; mkdir -p "$_lv_d/bin" "$_lv_d/r/scripts" "$_lv_d/r/hooks" "$_lv_d/r/plugins/claude-harness/scripts" "$_lv_d/r/.claude"
cp "$ROOT/scripts/local-verify.sh" "$_lv_d/r/scripts/" 2>/dev/null
cp "$PLUGIN/scripts/local_verify.py" "$PLUGIN/scripts/base-branch.sh" "$_lv_d/r/plugins/claude-harness/scripts/" 2>/dev/null
printf '{"git":{"baseBranch":"main"},"verify":{"test":"bash hooks/test.sh","$step":{"test":"bash hooks/test.sh --since {since}"}}}\n' > "$_lv_d/r/.claude/harness.json"
cat > "$_lv_d/r/hooks/test.sh" <<'FAKE'
printf 'called %s\n' "$*" >> "$LV_LOG/test.log"
printf '──────────────\n통과 3 · 실패 %s\n' "$LV_CODE"
exit "$LV_CODE"
FAKE
(cd "$_lv_d/r" && git init -q -b main && git add -A && git -c user.email=t@t -c user.name=t commit -qm i && git update-ref refs/remotes/origin/main HEAD)
_lv_base="$(git -C "$_lv_d/r" rev-parse HEAD)"
# 시작점과 머리를 가른다 — 브랜치 커밋 하나를 더 올린다
(cd "$_lv_d/r" && git checkout -q -b work && git -c user.email=t@t -c user.name=t commit -q --allow-empty -m w)
_lv_head="$(git -C "$_lv_d/r" rev-parse HEAD)"
cat > "$_lv_d/bin/gh" <<FAKE
#!/bin/sh
printf '%s\n' "\$*" >> "$_lv_d/gh.log"
exit 0
FAKE
chmod +x "$_lv_d/bin/gh"
_lv_run() { rm -f "$_lv_d/gh.log" "$_lv_d/test.log"; (cd "$_lv_d/r" && PATH="$_lv_d/bin:$PATH" LV_LOG="$_lv_d" LV_CODE="$1" /bin/bash scripts/local-verify.sh >"$_lv_d/out" 2>&1); echo $?; }
_lv_statuses() { cat "$_lv_d/gh.log" 2>/dev/null | grep -c 'statuses/'; }   # gh 가 안 불려 기록이 없으면 0

# AC-1 평소 검증이 실패하면 체크를 올리지 않는다 — 평소 검증은 불렸고(--since 시작점) 커밋 상태 호출은 0번
_lv_c=$(_lv_run 1)
[ "$_lv_c" = 1 ] && grep -qx "called --since $_lv_base" "$_lv_d/test.log" 2>/dev/null && [ "$(_lv_statuses)" = 0 ] \
  && ok "local_verify_fail_no_status — 평소 검증 실패면 local-test 를 올리지 않는다" \
  || bad "local_verify_fail_no_status" "exit=$_lv_c test=[$(cat "$_lv_d/test.log" 2>/dev/null)] gh=[$(cat "$_lv_d/gh.log" 2>/dev/null)] $(tr '\n' ' ' < "$_lv_d/out")"

# AC-2 통과하면 머리 커밋 sha 로 local-test 성공 상태를 한 번 올리고, 출력 끝을 보인다. 설명은 고정 글이고 출력 원문(「통과 3」)을 넣지 않는다(ADR-039 결정 6)
_lv_c=$(_lv_run 0)
_lv_line="$(grep 'statuses/' "$_lv_d/gh.log" 2>/dev/null)"
[ "$_lv_c" = 0 ] && [ "$(_lv_statuses)" = 1 ] \
  && printf '%s' "$_lv_line" | grep -q -- "-X POST" \
  && printf '%s' "$_lv_line" | grep -qF "statuses/$_lv_head" \
  && printf '%s' "$_lv_line" | grep -qF "state=success" \
  && printf '%s' "$_lv_line" | grep -qF "context=local-test" \
  && printf '%s' "$_lv_line" | grep -qF "로컬 검증 통과" \
  && ! printf '%s' "$_lv_line" | grep -qF "통과 3" \
  && grep -qF '통과 3 · 실패 0' "$_lv_d/out" \
  && ok "local_verify_pass_posts_head — 통과면 머리 커밋에 local-test 성공 한 번" \
  || bad "local_verify_pass_posts_head" "exit=$_lv_c gh=[$(cat "$_lv_d/gh.log" 2>/dev/null)] $(tr '\n' ' ' < "$_lv_d/out")"

# AC-3 커밋 안 된 변경이 있으면 테스트를 돌리지 않고 멈춘다 — 검증한 내용과 커밋이 달라진다
printf 'x\n' > "$_lv_d/r/dirty.txt"
_lv_c=$(_lv_run 0)
[ "$_lv_c" = 1 ] && [ ! -e "$_lv_d/test.log" ] && [ "$(_lv_statuses)" = 0 ] && grep -q '커밋 안 된 변경' "$_lv_d/out" \
  && ok "local_verify_dirty_tree_no_run — 변경이 남으면 테스트도 체크도 없이 멈춘다" \
  || bad "local_verify_dirty_tree_no_run" "exit=$_lv_c test=[$(cat "$_lv_d/test.log" 2>/dev/null)] gh=[$(cat "$_lv_d/gh.log" 2>/dev/null)] $(tr '\n' ' ' < "$_lv_d/out")"
rm -f "$_lv_d/r/dirty.txt"
