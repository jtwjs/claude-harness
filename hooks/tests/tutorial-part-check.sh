# 튜토리얼 틀 고정 표시 수 검사 part_check.py — 틀 대신 본문을 새로 써서 data-part 가 빠진 결과를 잡는다. test.sh 가 source 한다.
# 「필요한 테스트」 (바) 실제로 겪은 문제: 고정 표시 page-map 이 0개인 튜토리얼 결과(불편 원장 2026-12-07)(AC-5) + 정상 둘.
printf '\n[tutorial-part-check] 틀 고정 표시 수 검사 — 0개 결과 잡기\n'
_pc_py="$PLUGIN/skills/tutorial/scripts/part_check.py"
_pc_tpl="$PLUGIN/skills/tutorial/assets/tutorial-template.html"
_pc_d="$TMP/_pc_"
rm -rf "$_pc_d"; mkdir -p "$_pc_d"
_pc_run() { # 스크립트 인자 → _pc_out · _pc_rc
  _pc_out="$(python3 "$_pc_py" "$@" 2>"$_pc_d/err")"; _pc_rc=$?
}

# ── 틀과 같은 결과 → 종료 0 ──
cp "$_pc_tpl" "$_pc_d/same.html"
_pc_run "$_pc_d/same.html"
if [ "$_pc_rc" = 0 ]; then
  ok "part_check_same_as_template_ok — 틀을 복사해 채운 결과는 통과"
else bad "part_check_same_as_template_ok" "rc=$_pc_rc out=[$_pc_out] err=[$(cat "$_pc_d/err")]"; fi

# ── 고정 표시가 0개인 결과(실제로 겪은 꼴: 본문을 새로 씀) → 종료 1 · 이름별 수 ──
sed 's/ data-part="page-map"//g' "$_pc_tpl" > "$_pc_d/zero.html"
_pc_n="$(grep -o 'data-part="page-map"' "$_pc_tpl" | wc -l | tr -d ' ')"
_pc_run "$_pc_d/zero.html"
if [ "$_pc_rc" = 1 ] && printf '%s' "$_pc_out" | grep -q "page-map 틀 $_pc_n · 결과 0"; then
  ok "part_check_zero_marks_fails — page-map 고정 표시 0개면 종료 1 과 「page-map 틀 $_pc_n · 결과 0」"
else bad "part_check_zero_marks_fails" "rc=$_pc_rc out=[$_pc_out] want=[page-map 틀 $_pc_n · 결과 0]"; fi

# ── 지운 쪽(request-map · 앱 화면 없음): --drop page-map 이고 0개 → 종료 0, 남아 있으면 종료 1 ──
_pc_run "$_pc_d/zero.html" --drop page-map
_pc_rc1="$_pc_rc"
_pc_run "$_pc_d/same.html" --drop page-map
if [ "$_pc_rc1" = 0 ] && [ "$_pc_rc" = 1 ]; then
  ok "part_check_drop_zero_ok — --drop page-map 은 0개일 때만 통과"
else bad "part_check_drop_zero_ok" "rc(0개)=$_pc_rc1 rc(남음)=$_pc_rc out=[$_pc_out]"; fi
