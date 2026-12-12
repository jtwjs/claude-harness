# explain 렌더 점검 learn_shot.py — 저장한 학습용의 비유 그림을 헤드리스 Chrome 계열로 단계마다 찍는다(ADR-057). test.sh 가 source 한다.
# learn_shot.py 는 learn_check.py 의 파서를 가져다 쓰고, 학습용 틀(learn-template.html)의 LRN.setStep 으로 단계를 바꾼다.
# 「필요한 테스트」 (마) 실패를 통과로 판정하지 않기: 브라우저가 없으면 종료 3 · PNG 0개(AC-5), 잘린 PNG · 높이 상한 넘김(리뷰 🟡). 나머지는 정상 하나(AC-6).
printf '\n[explain-learn-shot] 렌더 점검 — 브라우저 없음은 종료 3 · 비유 그림마다 PNG 하나\n'
_ls_py="$PLUGIN/skills/explain/scripts/learn_shot.py"
_ls_tpl="$PLUGIN/skills/explain/assets/learn-template.html"
_ls_d="$TMP/_ls_"
rm -rf "$_ls_d"; mkdir -p "$_ls_d/t3" "$_ls_d/t0"
cp "$_ls_tpl" "$_ls_d/in.html"
_ls_sha() { python3 -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' "$1"; }

# ── 브라우저 없음 → 종료 3 · 「렌더 점검 못 함」 · PNG 0개 (AC-5) ──
_ls_out="$(TMPDIR="$_ls_d/t3" CLAUDE_EXPLAIN_SHOT_BROWSER="$_ls_d/no-browser" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/err3")"; _ls_rc=$?
_ls_png=$(find "$_ls_d/t3" -name '*.png' | wc -l | tr -d ' ')
if [ "$_ls_rc" = 3 ] && printf '%s\n' "$_ls_out" | grep -qF '렌더 점검 못 함' && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_no_browser_exit3 — 브라우저가 없으면 종료 3과 「렌더 점검 못 함」, PNG 0개"
else bad "learn_shot_no_browser_exit3" "rc=$_ls_rc out=[$_ls_out] png=$_ls_png err=[$(cat "$_ls_d/err3")]"; fi

# ── 정상: 학습용 틀(콜백 아닌 비유 그림 셋) → 종료 0 · 그림마다 PNG 하나 · 입력 그대로 (AC-6) ──
# 브라우저가 없는 컴퓨터면 통과로 세지 않고 건너뜀 한 줄만 찍는다
_ls_h0="$(_ls_sha "$_ls_d/in.html")"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_BROWSER TMPDIR="$_ls_d/t0" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/err0")"; _ls_rc=$?
if [ "$_ls_rc" = 3 ]; then
  printf '  - learn_shot_renders_png_per_analogy — 브라우저 없음, 건너뜀(통과로 세지 않음)\n'
else
  _ls_n=0; _ls_okf=1
  while IFS= read -r _ls_f; do
    [ -n "$_ls_f" ] || continue
    _ls_n=$((_ls_n+1))
    [ -s "$_ls_f" ] || _ls_okf=0
  done <<EOF_LS
$_ls_out
EOF_LS
  _ls_png=$(find "$_ls_d/t0" -name '*.png' | wc -l | tr -d ' ')   # 임시 폴더(TMPDIR 아래)에만 썼다
  if [ "$_ls_rc" = 0 ] && [ "$_ls_n" = 3 ] && [ "$_ls_png" = 3 ] && [ "$_ls_okf" = 1 ] && [ "$(_ls_sha "$_ls_d/in.html")" = "$_ls_h0" ]; then
    ok "learn_shot_renders_png_per_analogy — 틀의 비유 그림 셋마다 임시 폴더에 PNG 하나 · 종료 0 · 입력 그대로"
  else bad "learn_shot_renders_png_per_analogy" "rc=$_ls_rc n=$_ls_n png=$_ls_png okf=$_ls_okf out=[$_ls_out] err=[$(head -c 300 "$_ls_d/err0")]"; fi
fi

# ── 잘린 PNG를 통과로 내지 않기 (anl 리뷰 🟡, 「필요한 테스트」 (마)) ──
# 실제로 겪은 문제: 창 높이를 단계 수로만 정해 마지막 단계(다리 · 깨지는 곳)가 잘린 PNG가 종료 0으로 나왔다
# 큰 그림 비유의 깨지는 곳 줄을 길게 채운다. 줄 글만 3000px을 넘으니 PNG 높이가 3000 아래면 잘린 것이다
_ls_long() { python3 - "$_ls_tpl" "$2" "$1" <<'EOF_PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
tag = '<p class="fg-limit" data-on="3-">'
i = s.index(tag) + len(tag)
open(sys.argv[2], "w", encoding="utf-8").write(s[:i] + "가나다라마바사아자차" * int(sys.argv[3]) + s[i:])
EOF_PY
}
_ls_pngh() { python3 -c 'import struct, sys; print(struct.unpack(">I", open(sys.argv[1], "rb").read()[20:24])[0])' "$1"; }
mkdir -p "$_ls_d/tl" "$_ls_d/tc"
_ls_long 1200 "$_ls_d/long.html"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_BROWSER TMPDIR="$_ls_d/tl" python3 "$_ls_py" "$_ls_d/long.html" 2>"$_ls_d/errl")"; _ls_rc=$?
if [ "$_ls_rc" = 3 ]; then
  printf '  - learn_shot_long_figure_not_cut — 브라우저 없음, 건너뜀(통과로 세지 않음)\n'
else
  _ls_first="$(printf '%s\n' "$_ls_out" | head -1)"
  _ls_h=$( [ -s "$_ls_first" ] && _ls_pngh "$_ls_first" || echo 0 )
  if [ "$_ls_rc" = 0 ] && [ "$_ls_h" -ge 3000 ]; then
    ok "learn_shot_long_figure_not_cut — 마지막 단계 글이 길어도 PNG가 그 끝까지 담긴다(높이 $_ls_h)"
  else bad "learn_shot_long_figure_not_cut" "rc=$_ls_rc h=$_ls_h out=[$_ls_out] err=[$(head -c 300 "$_ls_d/errl")]"; fi
fi
_ls_long 12000 "$_ls_d/huge.html"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_BROWSER TMPDIR="$_ls_d/tc" python3 "$_ls_py" "$_ls_d/huge.html" 2>"$_ls_d/errc")"; _ls_rc=$?
if [ "$_ls_rc" = 3 ]; then
  printf '  - learn_shot_over_height_cap_exit2 — 브라우저 없음, 건너뜀(통과로 세지 않음)\n'
else
  if [ "$_ls_rc" = 2 ] && grep -qF '높이' "$_ls_d/errc" && [ -z "$_ls_out" ]; then
    ok "learn_shot_over_height_cap_exit2 — 높이 상한을 넘는 그림은 잘라 찍지 않고 종료 2 「높이」"
  else bad "learn_shot_over_height_cap_exit2" "rc=$_ls_rc out=[$_ls_out] err=[$(head -c 300 "$_ls_d/errc")]"; fi
fi
