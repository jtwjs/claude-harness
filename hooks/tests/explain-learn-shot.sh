# explain 렌더 점검 learn_shot.py — 저장한 학습용의 비유 그림을 Aside(`aside repl`)로 단계마다 펼쳐 찍는다(ADR-057). test.sh 가 source 한다.
# learn_shot.py 는 learn_check.py 의 파서를 가져다 쓰고, 학습용 틀(learn-template.html)의 LRN.setStep 으로 단계를 바꾼다.
# 「필요한 테스트」 (마) 실패를 통과로 판정하지 않기: Aside가 없거나 호출이 실패하면 종료 3 · PNG 0개(AC-5),
# 잘린 PNG · 높이 상한 넘김(리뷰 🟡). 나머지는 정상 하나(AC-6). Aside를 따로 찔러 봐서 안 되는 컴퓨터에서만 실제 렌더 케이스를 건너뛴다.
printf '\n[explain-learn-shot] 렌더 점검 — Aside 없음 · 실패는 종료 3 · 비유 그림마다 PNG 하나 · 잘라 찍지 않음\n'
_ls_py="$PLUGIN/skills/explain/scripts/learn_shot.py"
_ls_tpl="$PLUGIN/skills/explain/assets/learn-template.html"
_ls_d="$TMP/_ls_"
rm -rf "$_ls_d"; mkdir -p "$_ls_d/t3" "$_ls_d/tf" "$_ls_d/t0" "$_ls_d/tl" "$_ls_d/tc"
cp "$_ls_tpl" "$_ls_d/in.html"
_ls_sha() { python3 -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' "$1"; }
# PNG 높이를 CSS px로 낸다. 창 폭이 800 CSS px라 PNG 폭 / 800 이 화면 배율이다(Aside는 배율 2)
_ls_pngh() { python3 -c 'import struct, sys; w, h = struct.unpack(">II", open(sys.argv[1], "rb").read()[16:24]); print(h * 800 // w)' "$1"; }

# ── Aside 없음 → 종료 3 · 「렌더 점검 못 함」 · PNG 0개 (AC-5) ──
_ls_out="$(TMPDIR="$_ls_d/t3" CLAUDE_EXPLAIN_SHOT_ASIDE="$_ls_d/no-aside" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/err3")"; _ls_rc=$?
_ls_png=$(find "$_ls_d/t3" -name '*.png' | wc -l | tr -d ' ')
if [ "$_ls_rc" = 3 ] && printf '%s\n' "$_ls_out" | grep -qF '렌더 점검 못 함' && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_no_aside_exit3 — Aside가 없으면 종료 3과 「렌더 점검 못 함」, PNG 0개"
else bad "learn_shot_no_aside_exit3" "rc=$_ls_rc out=[$_ls_out] png=$_ls_png err=[$(cat "$_ls_d/err3")]"; fi

# ── Aside 호출 실패(프로필 연결 안 됨) → 종료 3 · 「렌더 점검 못 함」 · PNG 0개 (AC-5) ──
# 실제로 겪은 문제: Aside 앱 프로필이 연결 안 된 컴퓨터에서 `aside repl` 이 종료 1로 끝났다(anl step 4)
printf '#!/bin/sh\necho "Error: Aside Browser profile for account u0 is not connected to the daemon." >&2\nexit 1\n' > "$_ls_d/aside-down"
chmod +x "$_ls_d/aside-down"
_ls_out="$(TMPDIR="$_ls_d/tf" CLAUDE_EXPLAIN_SHOT_ASIDE="$_ls_d/aside-down" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/errf")"; _ls_rc=$?
_ls_png=$(find "$_ls_d/tf" -name '*.png' | wc -l | tr -d ' ')
if [ "$_ls_rc" = 3 ] && printf '%s\n' "$_ls_out" | grep -qF '렌더 점검 못 함' && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_aside_fails_exit3 — Aside 호출이 실패하면 종료 3과 「렌더 점검 못 함」, PNG 0개"
else bad "learn_shot_aside_fails_exit3" "rc=$_ls_rc out=[$_ls_out] png=$_ls_png err=[$(cat "$_ls_d/errf")]"; fi

# ── 실제 렌더 케이스의 건너뜀은 Aside를 따로 한 번 찔러 본 결과로 정한다 ──
# 실제로 겪은 문제: learn_shot 의 종료 3에는 우리 REPL 스크립트 오류도 든다. 종료 3만 보고 건너뛰면
# 렌더 코드가 망가져도 「실패 0」이 됐다(anl 리뷰 2회차 🟡, `page.screenshot` 오타 변이로 재현)
_ls_aside=""
if command -v aside >/dev/null 2>&1; then _ls_aside="$(command -v aside)"
elif [ -x "$HOME/.local/bin/aside" ]; then _ls_aside="$HOME/.local/bin/aside"; fi
_ls_live=0
if [ -n "$_ls_aside" ] && "$_ls_aside" repl --agent claude-code --title "explain 렌더 테스트 확인" "console.log('anl-probe-ok')" 2>/dev/null | grep -qF anl-probe-ok; then _ls_live=1; fi
# 종료 3이고 Aside가 안 되는 컴퓨터면 건너뜀 한 줄(통과로 세지 않음)을 찍고 0. Aside가 되는데 종료 3이면 1(판정으로 간다)
_ls_skip() {
  [ "$2" = 3 ] || return 1
  [ "$_ls_live" = 1 ] && return 1
  printf '  - %s — Aside 연결 안 됨, 건너뜀(통과로 세지 않음): %s\n' "$1" "$3"
  return 0
}

# ── 정상: 학습용 틀(콜백 아닌 비유 그림 셋) → 종료 0 · 그림마다 PNG 하나 · 입력 그대로 (AC-6) ──
_ls_h0="$(_ls_sha "$_ls_d/in.html")"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/t0" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/err0")"; _ls_rc=$?
if _ls_skip learn_shot_renders_png_per_analogy "$_ls_rc" "$_ls_out"; then :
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
  else bad "learn_shot_renders_png_per_analogy" "rc=$_ls_rc n=$_ls_n png=$_ls_png okf=$_ls_okf out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/err0")]"; fi
fi

# ── 잘린 PNG를 통과로 내지 않기 (anl 리뷰 🟡) ──
# 실제로 겪은 문제: 창 높이를 단계 수로만 정해 마지막 단계(다리 · 깨지는 곳)가 잘린 PNG가 종료 0으로 나왔다
# 큰 그림 비유의 깨지는 곳 줄을 길게 채운다(상자 높이 약 5~6천 CSS px, 상한 8000 아래). 옛 창 높이 식(2420)보다 한참 기니 4000 아래면 잘린 것이다
_ls_long() { python3 - "$_ls_tpl" "$2" "$1" <<'EOF_PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
tag = '<p class="fg-limit" data-on="3-">'
i = s.index(tag) + len(tag)
open(sys.argv[2], "w", encoding="utf-8").write(s[:i] + "가나다라마바사아자차" * int(sys.argv[3]) + s[i:])
EOF_PY
}
_ls_long 300 "$_ls_d/long.html"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/tl" python3 "$_ls_py" "$_ls_d/long.html" 2>"$_ls_d/errl")"; _ls_rc=$?
if _ls_skip learn_shot_long_figure_not_cut "$_ls_rc" "$_ls_out"; then :
else
  _ls_first="$(printf '%s\n' "$_ls_out" | head -1)"
  _ls_h=$( [ -s "$_ls_first" ] && _ls_pngh "$_ls_first" || echo 0 )
  if [ "$_ls_rc" = 0 ] && [ "$_ls_h" -ge 4000 ]; then
    ok "learn_shot_long_figure_not_cut — 마지막 단계 글이 길어도 PNG가 그 끝까지 담긴다(CSS 높이 $_ls_h)"
  else bad "learn_shot_long_figure_not_cut" "rc=$_ls_rc h=$_ls_h out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/errl")]"; fi
fi
_ls_long 12000 "$_ls_d/huge.html"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/tc" python3 "$_ls_py" "$_ls_d/huge.html" 2>"$_ls_d/errc")"; _ls_rc=$?
if _ls_skip learn_shot_over_height_cap_exit2 "$_ls_rc" "$_ls_out"; then :
else
  if [ "$_ls_rc" = 2 ] && grep -qF '높이' "$_ls_d/errc" && [ -z "$_ls_out" ]; then
    ok "learn_shot_over_height_cap_exit2 — 높이 상한을 넘는 그림은 잘라 찍지 않고 종료 2 「높이」"
  else bad "learn_shot_over_height_cap_exit2" "rc=$_ls_rc out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/errc")]"; fi
fi
