# explain 렌더 점검 learn_shot.py — 저장한 학습용의 실물 단계 그림 · 비유 그림(콜백 제외)을 Aside(`aside repl`)로 단계마다 펼쳐 찍는다(ADR-057 · ADR-059 결정 6). test.sh 가 source 한다.
# learn_shot.py 는 learn_check.py 의 파서를 가져다 쓰고, 학습용 틀(learn-template.html)의 LRN.setStep 으로 단계를 바꾼다.
# 「필요한 테스트」 (마) 실패를 통과로 판정하지 않기: Aside가 없거나 호출이 실패하면 종료 3 · 그림 0개(AC-5),
# 잘린 그림 · 높이 상한 넘김(리뷰 🟡) · 깨진 그림(elf). 나머지는 정상 하나(AC-6). Aside를 따로 찔러 봐서 안 되는 컴퓨터에서만 실제 렌더 케이스를 건너뛴다.
printf '\n[explain-learn-shot] 렌더 점검 — Aside 없음 · 실패는 종료 3 · 실물 · 비유 그림마다 그림 하나 · 없으면 「찍을 그림 없음」 · 잘라 찍지 않음\n'
_ls_py="$PLUGIN/skills/explain/scripts/learn_shot.py"
_ls_tpl="$PLUGIN/skills/explain/assets/learn-template.html"
_ls_d="$TMP/_ls_"
rm -rf "$_ls_d"; mkdir -p "$_ls_d/t3" "$_ls_d/tf" "$_ls_d/tb" "$_ls_d/t0" "$_ls_d/tl" "$_ls_d/tc"
# 입력: 학습용 틀 + 종합 앞에 비유 그림 하나 · 틀의 큰 그림 실물 그림을 다시 부른 콜백 하나(콜백은 찍지 않는다).
# 틀의 찍을 그림(콜백 제외 실물 · 비유)은 셋이라 찍을 그림은 넷이다
_ls_mk() { python3 - "$_ls_tpl" "$1" <<'EOF_PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
fig = ('<div class="slide" data-title="비유 더"><h2 class="slide-claim">더</h2>'
       '<figure class="fig" id="fig-extra-analogy" data-kind="analogy" data-why="scale" data-for="fig-trace" data-steps="2"><div class="fig-body split"><div class="code">'
       '<span class="ln" data-n="1" data-hl="1"><span class="t">a()</span></span><span class="ln" data-n="2" data-hl="2"><span class="t">b()</span></span></div>'
       '<div class="tr-zones"><div class="tr-zone" data-zone="Call Stack"><p class="tr-zone-k">Call Stack</p><span class="tr-tok grow" data-on="1">a</span></div>'
       '<div class="tr-zone" data-zone="Web API"><p class="tr-zone-k">Web API</p><span class="tr-tok grow" data-on="2-">a</span></div></div></div>'
       '<ol class="cap"><li data-on="1">하나</li><li data-on="2">둘</li></ol><div class="fig-ctrl"></div></figure></div>'
       '<div class="slide" data-title="실물 다시"><h2 class="slide-claim">다시</h2>'
       '<figure class="fig" id="fig-extra-again" data-kind="trace" data-callback="fig-trace"><div class="tr-zones"><div class="tr-zone" data-zone="Call Stack"><p class="tr-zone-k">Call Stack</p></div></div></figure></div>')
tag = '<section id="final">'
assert s.count(tag) == 1
open(sys.argv[2], "w", encoding="utf-8").write(s.replace(tag, fig + tag))
EOF_PY
}
_ls_mk "$_ls_d/in.html"
_ls_sha() { python3 -c 'import hashlib, sys; print(hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest())' "$1"; }
# 임시 폴더 안 그림 파일 수(.png · .jpg)
_ls_imgs() { find "$1" \( -name '*.png' -o -name '*.jpg' \) | wc -l | tr -d ' '; }
# 그림 높이를 CSS px로 낸다. 창 폭이 800 CSS px라 그림 폭 / 800 이 화면 배율이다(Aside는 배율 2).
# Aside는 type png 에도 JPEG를 준다(elf, 2026-12-12 확인). PNG는 IHDR, JPEG는 SOF 에서 읽고, 둘 다 아니면 0
_ls_imgh() { python3 - "$1" <<'EOF_PY'
import struct, sys
b = open(sys.argv[1], "rb").read()
w = h = 0
if b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR":
    w, h = struct.unpack(">II", b[16:24])
elif b[:3] == b"\xff\xd8\xff":
    i = 2
    while i + 9 <= len(b) and b[i] == 0xFF:
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            break
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
print(h * 800 // w if w else 0)
EOF_PY
}
# 그림 내용 형식: 머리와 끝이 온전한 PNG면 png, JPEG면 jpg, 아니면 bad
_ls_kind() { python3 -c '
import sys
b = open(sys.argv[1], "rb").read()
if b[:8] == b"\x89PNG\r\n\x1a\n" and b[-8:-4] == b"IEND": print("png")
elif b[:3] == b"\xff\xd8\xff" and b[-2:] == b"\xff\xd9": print("jpg")
else: print("bad")' "$1"; }

# ── Aside 없음 → 종료 3 · 「렌더 점검 못 함」 · 그림 0개 (AC-5) ──
_ls_out="$(TMPDIR="$_ls_d/t3" CLAUDE_EXPLAIN_SHOT_ASIDE="$_ls_d/no-aside" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/err3")"; _ls_rc=$?
_ls_png=$(_ls_imgs "$_ls_d/t3")
if [ "$_ls_rc" = 3 ] && printf '%s\n' "$_ls_out" | grep -qF '렌더 점검 못 함' && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_no_aside_exit3 — Aside가 없으면 종료 3과 「렌더 점검 못 함」, 그림 0개"
else bad "learn_shot_no_aside_exit3" "rc=$_ls_rc out=[$_ls_out] png=$_ls_png err=[$(cat "$_ls_d/err3")]"; fi

# ── Aside 호출 실패(프로필 연결 안 됨) → 종료 3 · 「렌더 점검 못 함」 · 그림 0개 (AC-5) ──
# 실제로 겪은 문제: Aside 앱 프로필이 연결 안 된 컴퓨터에서 `aside repl` 이 종료 1로 끝났다(anl step 4)
printf '#!/bin/sh\necho "Error: Aside Browser profile for account u0 is not connected to the daemon." >&2\nexit 1\n' > "$_ls_d/aside-down"
chmod +x "$_ls_d/aside-down"
_ls_out="$(TMPDIR="$_ls_d/tf" CLAUDE_EXPLAIN_SHOT_ASIDE="$_ls_d/aside-down" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/errf")"; _ls_rc=$?
_ls_png=$(_ls_imgs "$_ls_d/tf")
if [ "$_ls_rc" = 3 ] && printf '%s\n' "$_ls_out" | grep -qF '렌더 점검 못 함' && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_aside_fails_exit3 — Aside 호출이 실패하면 종료 3과 「렌더 점검 못 함」, 그림 0개"
else bad "learn_shot_aside_fails_exit3" "rc=$_ls_rc out=[$_ls_out] png=$_ls_png err=[$(cat "$_ls_d/errf")]"; fi

# ── 깨진 그림 → 종료 3 · 「렌더 점검 못 함」 · 그림 0개 (elf AC-1) ──
# 실제로 겪은 문제: Aside는 type png 에도 JPEG를 주는데 learn_shot 은 형식 · 끝을 보지 않고 .png 로 썼다.
# 가짜 Aside가 그림 넷 중 둘째(개념 층 그림)만 끝(ffd9)이 잘린 JPEG를 준다. 하나라도 깨지면 그림을 하나도 쓰지 않는다
_ls_jpg_ok="$(python3 -c 'import base64; print(base64.b64encode(bytes.fromhex("ffd8ffe0") + bytes(40) + bytes.fromhex("ffd9")).decode())')"
_ls_jpg_cut="$(python3 -c 'import base64; print(base64.b64encode(bytes.fromhex("ffd8ffe0") + bytes(40)).decode())')"
printf '#!/bin/sh\necho "ANLPNG 0 %s"\necho "ANLPNG 1 %s"\necho "ANLPNG 2 %s"\necho "ANLPNG 3 %s"\n' "$_ls_jpg_ok" "$_ls_jpg_cut" "$_ls_jpg_ok" "$_ls_jpg_ok" > "$_ls_d/aside-cut"
chmod +x "$_ls_d/aside-cut"
_ls_out="$(TMPDIR="$_ls_d/tb" CLAUDE_EXPLAIN_SHOT_ASIDE="$_ls_d/aside-cut" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/errb")"; _ls_rc=$?
_ls_png=$(_ls_imgs "$_ls_d/tb")
if [ "$_ls_rc" = 3 ] && printf '%s\n' "$_ls_out" | grep -qF '렌더 점검 못 함' && printf '%s\n' "$_ls_out" | grep -qE '그림 fig-concept-[a-z]+ 깨짐' && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_broken_image_exit3 — 그림 하나라도 머리 · 끝이 안 맞으면 종료 3과 「렌더 점검 못 함 … 그림 <id> 깨짐」, 그림 0개"
else bad "learn_shot_broken_image_exit3" "rc=$_ls_rc out=[$_ls_out] img=$_ls_png err=[$(cat "$_ls_d/errb")]"; fi

# ── 찍을 그림이 없으면 「찍을 그림 없음」 한 줄 · 종료 0 · 그림 0개 (ana AC-12) ──
python3 - "$_ls_d/in.html" "$_ls_d/none.html" <<'EOF_PY'
import re, sys
s = open(sys.argv[1], encoding="utf-8").read()
open(sys.argv[2], "w", encoding="utf-8").write(re.sub(r'data-kind="(trace|analogy)"', 'data-kind="flowchart"', s))
EOF_PY
mkdir -p "$_ls_d/tn"
_ls_out="$(TMPDIR="$_ls_d/tn" CLAUDE_EXPLAIN_SHOT_ASIDE="$_ls_d/aside-cut" python3 "$_ls_py" "$_ls_d/none.html" 2>"$_ls_d/errn")"; _ls_rc=$?
_ls_png=$(_ls_imgs "$_ls_d/tn")
if [ "$_ls_rc" = 0 ] && [ "$_ls_out" = "찍을 그림 없음" ] && [ "$_ls_png" = 0 ]; then
  ok "learn_shot_no_figures_line — 실물 · 비유 그림이 없으면 「찍을 그림 없음」 한 줄 · 종료 0 · 그림 0개"
else bad "learn_shot_no_figures_line" "rc=$_ls_rc out=[$_ls_out] png=$_ls_png err=[$(cat "$_ls_d/errn")]"; fi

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

# ── 정상: 학습용 틀(실물 셋) + 비유 그림 하나 + 콜백 하나 → 종료 0 · 찍을 그림(콜백 제외 실물 · 비유)마다 문서 차례로 한 장 · 입력 그대로 (anl AC-6 · ana AC-12) ──
_ls_h0="$(_ls_sha "$_ls_d/in.html")"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/t0" python3 "$_ls_py" "$_ls_d/in.html" 2>"$_ls_d/err0")"; _ls_rc=$?
if _ls_skip learn_shot_renders_trace_and_analogy "$_ls_rc" "$_ls_out"; then :
else
  _ls_n=0; _ls_okf=1
  while IFS= read -r _ls_f; do
    [ -n "$_ls_f" ] || continue
    _ls_n=$((_ls_n+1))
    # 이름 끝이 내용 형식과 같고 머리 · 끝이 온전하다(Aside는 JPEG를 준다, elf)
    [ -s "$_ls_f" ] && [ "$(_ls_kind "$_ls_f")" = "${_ls_f##*.}" ] || _ls_okf=0
  done <<EOF_LS
$_ls_out
EOF_LS
  _ls_png=$(_ls_imgs "$_ls_d/t0")   # 임시 폴더(TMPDIR 아래)에만 썼다
  if [ "$_ls_rc" = 0 ] && [ "$_ls_n" = 4 ] && [ "$_ls_png" = 4 ] && [ "$_ls_okf" = 1 ] \
     && [ "$(printf '%s\n' "$_ls_out" | sed 's|.*/||; s|\.[a-z]*$||' | tr '\n' ' ')" = "01-fig-trace 02-fig-concept-trace 03-fig-principle-trace 04-fig-extra-analogy " ] && [ "$(_ls_sha "$_ls_d/in.html")" = "$_ls_h0" ]; then
    ok "learn_shot_renders_trace_and_analogy — 콜백을 뺀 실물 셋 · 비유 하나를 문서 차례로 임시 폴더에 그림 하나 · 종료 0 · 입력 그대로"
  else bad "learn_shot_renders_trace_and_analogy" "rc=$_ls_rc n=$_ls_n png=$_ls_png okf=$_ls_okf out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/err0")]"; fi
fi

# ── 잘린 그림을 통과로 내지 않기 (anl 리뷰 🟡) ──
# 실제로 겪은 문제: 창 높이를 단계 수로만 정해 마지막 단계(다리 · 깨지는 곳)가 잘린 그림이 종료 0으로 나왔다
# 큰 그림 칸 첫 찍을 그림의 마지막 단계 글을 길게 채운다(실물 그림 상자 높이 약 5~6천 CSS px, 상한 8000 아래). 옛 창 높이 식(2420)보다 한참 기니 4000 아래면 잘린 것이다
_ls_long() { python3 - "$_ls_tpl" "$2" "$1" <<'EOF_PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
tag = '<li data-on="3">'
i = s.index(tag, s.index('<section id="big">')) + len(tag)
open(sys.argv[2], "w", encoding="utf-8").write(s[:i] + "가나다라마바사아자차 " * int(sys.argv[3]) + s[i:])
EOF_PY
}
_ls_long 600 "$_ls_d/long.html"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/tl" python3 "$_ls_py" "$_ls_d/long.html" 2>"$_ls_d/errl")"; _ls_rc=$?
if _ls_skip learn_shot_long_figure_not_cut "$_ls_rc" "$_ls_out"; then :
else
  _ls_first="$(printf '%s\n' "$_ls_out" | head -1)"
  _ls_h=$( [ -s "$_ls_first" ] && _ls_imgh "$_ls_first" || echo 0 )
  if [ "$_ls_rc" = 0 ] && [ "$_ls_h" -ge 4000 ]; then
    ok "learn_shot_long_figure_not_cut — 마지막 단계 글이 길어도 그림이 그 끝까지 담긴다(CSS 높이 $_ls_h)"
  else bad "learn_shot_long_figure_not_cut" "rc=$_ls_rc h=$_ls_h out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/errl")]"; fi
fi
# 실제로 겪은 문제: 넓은 탭(1440px, 코드와 상자가 나란히)에서 잰 높이로 800px 폭(위아래로 쌓임)을 찍어, 8단계 그림이 6단계에서 잘리고 종료 0이었다(efg, 2026-12-17)
# 틀의 큰 그림 실물 그림을 8단계 · 줄 여덟 · 상자 넷으로 늘린다. 800px 폭에서 다 담으면 약 5660 CSS px, 넓은 탭 높이로 자르면 약 4040이라 5000으로 가른다
python3 - "$_ls_tpl" "$_ls_d/steps8.html" <<'EOF_PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
i = s.index('<figure class="fig" id="fig-trace"'); j = s.index('</figure>', i)
f = s[i:j].replace('data-steps="3"', 'data-steps="8"', 1)
ln = "".join('<span class="ln" data-n="%d" data-hl="%d"><span class="t">이벤트 루프: 동작 %d</span></span>' % (k, k, k) for k in range(4, 9))
zone = "".join('<div class="tr-zone" data-zone="%s"><p class="tr-zone-k">%s</p></div>' % (z, z) for z in ("Web API", "Task Queue"))
cap = "".join('<li data-on="%d">%d단계</li>' % (k, k) for k in range(4, 9))
f = f.replace('</div>\n        <div class="tr-zones">', ln + '</div>\n        <div class="tr-zones">' + zone, 1).replace('</ol>', cap + '</ol>', 1)
assert f.count('class="ln"') == 8 and f.count('<li ') == 8 and f.count('class="tr-zone"') == 4
open(sys.argv[2], "w", encoding="utf-8").write(s[:i] + f + s[j:])
EOF_PY
mkdir -p "$_ls_d/t8"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/t8" python3 "$_ls_py" "$_ls_d/steps8.html" 2>"$_ls_d/err8")"; _ls_rc=$?
if _ls_skip learn_shot_stacked_figure_not_cut "$_ls_rc" "$_ls_out"; then :
else
  _ls_first="$(printf '%s\n' "$_ls_out" | head -1)"
  _ls_h=$( [ -s "$_ls_first" ] && _ls_imgh "$_ls_first" || echo 0 )
  if [ "$_ls_rc" = 0 ] && [ "$_ls_h" -ge 5000 ]; then
    ok "learn_shot_stacked_figure_not_cut — 넓은 탭에서 나란한 8단계 실물 그림도 찍는 폭에서 잰 높이로 마지막 단계까지 담긴다(CSS 높이 $_ls_h)"
  else bad "learn_shot_stacked_figure_not_cut" "rc=$_ls_rc h=$_ls_h out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/err8")]"; fi
fi
_ls_long 12000 "$_ls_d/huge.html"
_ls_out="$(env -u CLAUDE_EXPLAIN_SHOT_ASIDE TMPDIR="$_ls_d/tc" python3 "$_ls_py" "$_ls_d/huge.html" 2>"$_ls_d/errc")"; _ls_rc=$?
if _ls_skip learn_shot_over_height_cap_exit2 "$_ls_rc" "$_ls_out"; then :
else
  if [ "$_ls_rc" = 2 ] && grep -qF '높이' "$_ls_d/errc" && [ -z "$_ls_out" ]; then
    ok "learn_shot_over_height_cap_exit2 — 높이 상한을 넘는 그림은 잘라 찍지 않고 종료 2 「높이」"
  else bad "learn_shot_over_height_cap_exit2" "rc=$_ls_rc out=[$(printf '%s' "$_ls_out" | head -c 300)] err=[$(head -c 300 "$_ls_d/errc")]"; fi
fi
