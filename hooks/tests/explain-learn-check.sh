# explain 학습용 검사 learn_check.py — 저장한 학습용 결과의 셀 수 있는 규칙을 센다(ADR-054). test.sh 가 source 한다.
# 「필요한 테스트」 (바) 실제로 겪은 문제: 장 글자 1,118 · 1,280자(2026-12-10 학습용 결과)의 막을 입력 · 통과시킬 입력(AC-2).
# 나머지 갈래는 갈래마다 걸릴 입력으로 정상 작동을 본다(AC-3~8). 정상 견본은 모든 갈래를 지나는 최소 꼴이다.
printf '\n[explain-learn-check] 학습용 검사 — 장 설명 글 400자 · 콜백 · 앵커 · 배역 · 띠 · ~같다 · 주장형 제목 · 비유 장면 · 깨지는 곳 · 쉬운 말 조각 · 용어 부록 표 금지\n'
_lc_py="$PLUGIN/skills/explain/scripts/learn_check.py"
_lc_tpl="$PLUGIN/skills/explain/assets/learn-template.html"
_lc_d="$TMP/_lc_"
rm -rf "$_lc_d"; mkdir -p "$_lc_d"

# 정상 견본 + 바꾼 견본을 만든다. $1 이름 · $2 바꾸기(파이썬 식: s 를 받아 s 를 돌려줌, 빈 값이면 그대로)
_lc_make() {
  python3 - "$_lc_d/$1.html" "$2" <<'PYEOF'
import sys
out, edit = sys.argv[1], sys.argv[2]
def anchor_lines(n):
    return ''.join('<span class="ln" data-n="%d"><span class="lb">%d</span><span class="t">x%d</span></span>' % (i, (i - 1) % 3 + 1, i) for i in range(1, n + 1))
# 비유 장면: 사물(g.fg-prop[data-real]) 둘 + 다리(ul.fg-bridge). 셋의 장면 뼈대(태그 · 클래스 차례)가 서로 다르다
SCENES = {
    'big': ('<svg class="fg-scene" viewBox="0 0 640 320"><g class="fg-prop" data-real="스레드" data-cast="1"><rect class="paper"/><path class="ink"/></g>'
            '<g class="fg-prop" data-real="요청 큐" data-cast="2"><circle class="soft"/></g></svg>'
            '<ul class="fg-bridge"><li><b>점원</b> → <code>스레드</code></li><li><b>줄</b> → <code>요청 큐</code></li></ul>'),
    'concept': ('<svg class="fg-scene" viewBox="0 0 640 320"><g class="fg-prop" data-real="캐시 항목"><polygon class="soft"/><text>가격표</text></g>'
                '<g class="fg-prop" data-real="DB 원본"><rect class="paper"/><rect class="ink"/></g></svg>'
                '<ul class="fg-bridge"><li><b>가격표</b> → <code>캐시 항목</code></li><li><b>주방</b> → <code>DB 원본</code></li></ul>'),
    'principle': ('<svg class="fg-scene" viewBox="0 0 640 320"><g class="fg-prop" data-real="TTL"><circle class="paper"/><path class="ink"/><path class="hot"/></g>'
                  '<g class="fg-prop" data-real="재검증"><ellipse class="soft"/></g></svg>'
                  '<ul class="fg-bridge"><li><b>유통기한</b> → <code>TTL</code></li><li><b>다시 채우기</b> → <code>재검증</code></li></ul>'),
}
# 비유 그림 단계 글: 비유 문장 + 쉬운 말 조각(span.kid-echo). 조각을 이으면 같은 칸 12살 단락(p.kid)이다(ADR-057)
ECHO = {
    'big': ['손님이 오면 스레드가 요청을 받는다.', '스레드가 모자라면 요청 큐가 길어진다.'],
    'concept': ['캐시 항목은 DB 원본을 베껴 둔 값이다.', 'DB 원본이 바뀌어도 캐시 항목은 그대로다.'],
    'principle': ['TTL이 지나면 캐시 항목을 버린다.', '다음 요청이 오면 재검증으로 DB에 다시 묻는다.'],
}
KIDS = {k: ' '.join(v) for k, v in ECHO.items()}
def caps(lid, echoes=None):
    return '<ol class="cap">' + ''.join('<li data-on="%d">비유 %s %d<span class="kid-echo">%s</span></li>' % (i + 1, lid, i + 1, e)
                                       for i, e in enumerate(echoes or ECHO[lid])) + '</ol>'
CAPS = {k: caps(k) for k in ECHO}
LIMITS = {k: '<p class="fg-limit">%s 비유는 여기서 실제와 다르다.</p>' % k for k in ECHO}
def layer(lid, cb):
    s = '<section id="%s" class="layer">' % lid
    s += ('<div class="slide" data-title="%s · 목적지에서 이 조각"><h2 class="slide-claim">조각</h2>'
          '<figure class="fig" id="fig-%s-anchor" data-callback="fig-anchor"><div class="code">%s</div></figure></div>') % (lid, lid, anchor_lines(1))
    if lid in SCENES:
        s += '<div class="slide" data-title="%s · 들어가기"><p class="kid">%s</p></div>' % (lid, KIDS[lid])
        s += ('<div class="slide" data-title="%s · 비유"><h2 class="slide-claim">비유 %s</h2>'
              '<figure class="fig" id="fig-%s-analogy" data-kind="analogy">%s</figure><p class="core-line">핵심 %s</p></div>') % (lid, lid, lid, SCENES[lid] + CAPS[lid] + LIMITS[lid], lid)
    s += ('<div class="slide" data-title="%s · 그림"><h2 class="slide-claim">주장 %s</h2>'
          '<figure class="fig" id="fig-%s" data-kind="flowchart"><div class="node" data-cast="1">요청 A</div>'
          '%s</figure></div>') % (lid, lid, lid,
          '<div class="fg-stack"><div class="fg-stack-row"><span class="fg-stack-k">몫</span><div class="fg-stack-bar">'
          '<span class="fg-seg" data-cast="1" style="--w: 60">A 60</span><span class="fg-seg" data-cast="2" style="--w: 40">B 40</span>'
          '</div></div></div>' if lid == 'concept' else '')
    if cb:
        s += ('<div class="slide" data-title="%s · 앞 그림 다시"><h2 class="slide-claim">다시</h2>'
              '<figure class="fig" id="fig-%s-callback" data-callback="%s"><div class="node" data-cast="2">요청 B</div></figure></div>') % (lid, lid, cb)
    s += '<div class="slide" data-title="%s · 사전 시험"><div class="q" data-n="1" data-layer="x">문항</div></div>' % lid
    return s + '</section>'
final_anchor = ''.join('<div class="slide" data-title="회수 %d"><figure class="fig" id="fig-final-anchor-%d" data-callback="fig-anchor"><div class="code">%s</div></figure></div>' % (i, i, anchor_lines(3)) for i in (1, 2, 3))
s = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>.x { color: red; }</style></head><body data-file="t.html">'
     '<div class="deck"><aside class="rail"></aside><main class="stage">'
     '<header class="cell"><div class="slide" data-title="표지"><h1>제목</h1>'
     '<figure class="fig" id="fig-symptom"><div class="node">증상</div></figure></div></header>'
     '<section id="big">'
     '<div class="slide" data-title="큰 그림 · 쉬운 말"><p class="kid">' + KIDS['big'] + '</p></div>'
     '<div class="slide" data-title="큰 그림 · 비유"><h2 class="slide-claim">한 줄</h2>'
     '<figure class="fig" id="fig-analogy" data-kind="analogy">' + SCENES['big'] + CAPS['big'] + LIMITS['big'] + '</figure><p class="core-line">핵심</p></div>'
     '<div class="slide" data-title="배역과 장난감 입력"><ul class="cast"><li data-cast="1"><b class="who">요청 A</b></li><li data-cast="2"><b class="who">요청 B</b></li></ul></div>'
     '<div class="slide" data-title="목적지"><h2 class="slide-claim">목적지</h2>'
     '<figure class="fig" id="fig-anchor" data-kind="code"><div class="code">ANCHOR</div></figure></div>'
     '</section>'
     '<section id="map"><div class="slide" data-title="전체 지도"><ol class="map">'
     '<li><span class="map-q">질문</span> <span class="map-like">~같다: 점원</span> <a href="#concept">개념</a></li></ol></div>'
     '<div class="slide" data-title="도착 표"><table class="arrive"><thead><tr><th>층</th><th>증상</th><th>더하는 것</th><th>새 대가</th><th>~같다</th></tr></thead>'
     '<tbody><tr data-row="concept"><th>개념</th><td>a</td><td>b</td><td>c</td><td>d</td></tr></tbody></table></div></section>'
     + layer('concept', '') + layer('principle', 'fig-concept') + layer('application', 'fig-principle') +
     '<section id="final">' + final_anchor + '<div class="slide" data-title="종합 · 1"><div class="q" data-n="9" data-layer="종합">문항</div></div></section>'
     '<section id="sources"><div class="slide" data-title="출처"><p>' + '가' * 600 + '</p></div></section>'
     '</main></div></body></html>').replace('ANCHOR', anchor_lines(3))
if edit:
    s = eval(edit, {'s': s, 'anchor_lines': anchor_lines, 'SCENES': SCENES, 'ECHO': ECHO, 'CAPS': CAPS, 'LIMITS': LIMITS, 'caps': caps})
open(out, 'w', encoding='utf-8').write(s)
PYEOF
}
_lc_run() { # $1 HTML → _lc_out · _lc_rc
  _lc_out="$(python3 "$_lc_py" "$1" 2>"$_lc_d/err")"; _lc_rc=$?
}
_lc_fail() { # $1 테스트 이름 · $2 바꾸기 · $3 갈래 · $4 줄에 들어갈 글자(빈 값이면 갈래만 본다)
  _lc_make "$1" "$2"; _lc_run "$_lc_d/$1.html"
  if [ "$_lc_rc" = 1 ] && printf '%s\n' "$_lc_out" | grep "^$3: " | grep -qF -- "$4"; then
    ok "$1 — 종료 1과 「$3: …$4…」 줄"
  else bad "$1" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")] want=[$3: …$4…]"; fi
}
_lc_slide() { printf "s.replace('<section id=\"final\">', '%s<section id=\"final\">', 1)" "$1"; }   # 개념 층 뒤 · 종합 앞에 장 하나를 끼운다

# ── 정상 견본 → 종료 0 ──
_lc_make ok ""; _lc_run "$_lc_d/ok.html"
if [ "$_lc_rc" = 0 ] && [ "$_lc_out" = "학습용 검사 통과" ]; then
  ok "learn_check_fixture_ok — 모든 갈래를 지나는 견본은 종료 0과 「학습용 검사 통과」"
else bad "learn_check_fixture_ok" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── chars: 그림 카드 밖 설명 글 400자는 지나고 401자는 걸린다 (AC-2, (바)) ──
_lc_make c400 "$(_lc_slide "<div class=\"slide\" data-title=\"긴 장\"><p>$(printf '가%.0s' $(seq 1 400))</p></div>")"
_lc_run "$_lc_d/c400.html"; _lc_rc400="$_lc_rc"
_lc_make c401 "$(_lc_slide "<div class=\"slide\" data-title=\"긴 장\"><p>$(printf '가%.0s' $(seq 1 401))</p></div>")"
_lc_run "$_lc_d/c401.html"
if [ "$_lc_rc400" = 0 ] && [ "$_lc_rc" = 1 ] && printf '%s\n' "$_lc_out" | grep '^chars: ' | grep -F '긴 장' | grep -qF '401'; then
  ok "learn_check_chars_401_fails — 설명 글 400자는 통과 · 401자는 종료 1과 「chars: 긴 장 · 401자」"
else bad "learn_check_chars_401_fails" "rc400=$_lc_rc400 rc401=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── chars: 그림 카드 안 글은 세지 않는다 (AC-2) ──
_lc_make cfig "$(_lc_slide "<div class=\"slide\" data-title=\"그림 장\"><h2 class=\"slide-claim\">주장</h2><figure class=\"fig\" id=\"fig-long\" data-kind=\"flowchart\"><div class=\"node\" data-cast=\"1\">$(printf '나%.0s' $(seq 1 300))</div><ol class=\"cap\"><li data-on=\"1\">$(printf '다%.0s' $(seq 1 300))</li></ol></figure><p>$(printf '라%.0s' $(seq 1 90))</p></div>")"
_lc_run "$_lc_d/cfig.html"
if [ "$_lc_rc" = 0 ]; then
  ok "learn_check_figure_text_not_counted — 그림 안 600자 + 밖 100자 안쪽인 장은 통과"
else bad "learn_check_figure_text_not_counted" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── chars: 문항이 든 장은 세지 않는다 (AC-2) ──
_lc_make cq "$(_lc_slide "<div class=\"slide\" data-title=\"문항 장\"><div class=\"q\" data-n=\"20\" data-layer=\"x\"><p class=\"q-text\">$(printf '마%.0s' $(seq 1 600))</p></div></div>")"
_lc_run "$_lc_d/cq.html"
if [ "$_lc_rc" = 0 ]; then
  ok "learn_check_quiz_slide_not_counted — 문항 장 600자는 통과"
else bad "learn_check_quiz_slide_not_counted" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── callback (AC-3) ──
_lc_fail learn_check_callback_missing_fails "s.replace('id=\"fig-principle-callback\" data-callback=\"fig-concept\"', 'id=\"fig-principle-callback\"')" callback principle
_lc_fail learn_check_callback_dangling_fails "s.replace('data-callback=\"fig-principle\"', 'data-callback=\"fig-nope\"')" callback fig-nope

# ── anchor (AC-4) ──
_lc_fail learn_check_anchor_11_lines_fails "s.replace('id=\"fig-anchor\" data-kind=\"code\"><div class=\"code\">' + anchor_lines(3), 'id=\"fig-anchor\" data-kind=\"code\"><div class=\"code\">' + anchor_lines(11))" anchor 11
_lc_fail learn_check_anchor_layer_missing_fails "s.replace('id=\"fig-application-anchor\" data-callback=\"fig-anchor\"', 'id=\"fig-application-anchor\"')" anchor application
_lc_fail learn_check_anchor_final_missing_fails "s.replace(' data-callback=\"fig-anchor\"><div class=\"code\">' + anchor_lines(3), '><div class=\"code\">' + anchor_lines(3))" anchor 회수

# ── cast (AC-5) ──
_lc_fail learn_check_cast_one_item_fails "s.replace('<li data-cast=\"2\"><b class=\"who\">요청 B</b></li>', '')" cast 배역표
_lc_fail learn_check_cast_layer_missing_fails "s.split('<section id=\"principle\"')[0] + '<section id=\"principle\"' + s.split('<section id=\"principle\"')[1].split('<section id=\"application\"')[0].replace(' data-cast=\"1\"', '').replace(' data-cast=\"2\"', '') + '<section id=\"application\"' + s.split('<section id=\"application\"')[1]" cast principle

# ── stack (AC-6) ──
_lc_fail learn_check_stack_sum_fails "s.replace('style=\"--w: 40\"', 'style=\"--w: 30\"')" stack 90
_lc_fail learn_check_stack_unit_fails "s.replace('style=\"--w: 60\"', 'style=\"--w: 60%\"').replace('style=\"--w: 40\"', 'style=\"--w: 40%\"')" stack 단위

# ── like (AC-7) ──
_lc_fail learn_check_like_map_missing_fails "s.replace(' <span class=\"map-like\">~같다: 점원</span>', '')" like 지도
_lc_fail learn_check_like_arrive_missing_fails "s.replace('<th>~같다</th>', '').replace('<td>d</td>', '')" like '도착 표'

# ── claim · analogy (AC-8) ──
_lc_fail learn_check_claim_missing_fails "s.replace('<h2 class=\"slide-claim\">주장 concept</h2>', '')" claim 'concept · 그림'
_lc_fail learn_check_analogy_missing_fails "s.replace('id=\"fig-analogy\" data-kind=\"analogy\"', 'id=\"fig-analogy\" data-kind=\"flowchart\"')" analogy '큰 그림 칸에 비유 그림'

# ── analogy 장면 (amf AC-2~6): 옛 틀 · 사물 수 · 다리 · 층 비유 · 같은 뼈대 ──
# 실제로 겪은 문제: 2026-12-10 학습용 4장의 비유 그림이 주제와 상관없이 모두 얼굴 줄 + 말풍선 꼴이었고, 층 비유 그림은 4장 모두 0개였다
_lc_fail learn_check_analogy_face_frame_fails "s.replace('<figure class=\"fig\" id=\"fig-analogy\" data-kind=\"analogy\">', '<figure class=\"fig\" id=\"fig-analogy\" data-kind=\"analogy\"><div class=\"fg-cast-row\"><div class=\"fg-char\" data-cast=\"1\"><span class=\"fg-face\"></span></div></div><p class=\"fg-say\">말</p>', 1)" analogy 'fig-analogy · 옛 틀'
_lc_fail learn_check_analogy_one_prop_fails "s.replace('<g class=\"fg-prop\" data-real=\"요청 큐\" data-cast=\"2\"><circle class=\"soft\"/></g>', '', 1)" analogy 'fig-analogy · 사물 1개'
_lc_fail learn_check_analogy_bridge_missing_name_fails "s.replace('<code>스레드</code>', '<code>쓰레드</code>', 1)" analogy '다리(ul.fg-bridge)에 없는 실제 이름 스레드'
_lc_fail learn_check_analogy_layer_missing_fails "s.replace('id=\"fig-principle-analogy\" data-kind=\"analogy\"', 'id=\"fig-principle-analogy\" data-kind=\"flowchart\"')" analogy 'principle 층에 비유 그림 없음'
# 콜백으로 큰 그림 장면만 다시 부른 층은 그 층 비유가 없는 것이다(amf 리뷰 0ffaf31-3)
_lc_fail learn_check_analogy_layer_callback_only_fails "s.replace('id=\"fig-concept-analogy\" data-kind=\"analogy\"', 'id=\"fig-concept-analogy\" data-kind=\"analogy\" data-callback=\"fig-analogy\"')" analogy 'concept 층에 비유 그림 없음'

# ── analogy 깨지는 곳 · 쉬운 말 조각 (anl AC-1 · AC-2, ADR-057) ──
# 실제로 겪은 문제: 2026-12-12 학습용의 비유 장면 셋 모두 깨지는 곳 줄이 0개였고, 12살 단락과 같은 차례인 장면은 1개였다
_lc_fail learn_check_analogy_limit_missing_fails "s.replace(LIMITS['concept'], '', 1)" analogy 'fig-concept-analogy · 깨지는 곳'
_lc_fail learn_check_analogy_kid_order_fails "s.replace(CAPS['principle'], caps('principle', ECHO['principle'][::-1]), 1)" analogy 'fig-principle-analogy · 쉬운 말 조각을 이으면 12살 단락과 다름'

# 같은 뼈대: 개념 층 장면을 큰 그림 장면 뼈대로 바꾸고 글 · 실제 이름만 다르게 두면 걸린다. 큰 그림을 콜백으로 다시 부른 그림은 비교에서 빠진다
_lc_same="s.replace(SCENES['concept'], SCENES['big'].replace('스레드', '캐시 항목').replace('요청 큐', 'DB 원본'), 1)"
_lc_fail learn_check_analogy_same_skeleton_fails "$_lc_same" analogy 'fig-analogy · fig-concept-analogy · 장면 뼈대가 같음'
_lc_make samecb "s.replace('<section id=\"final\">', '<div class=\"slide\" data-title=\"비유 다시\"><h2 class=\"slide-claim\">다시</h2><figure class=\"fig\" id=\"fig-analogy-again\" data-kind=\"analogy\" data-callback=\"fig-analogy\">' + SCENES['big'] + '</figure></div><section id=\"final\">', 1)"
_lc_run "$_lc_d/samecb.html"
if [ "$_lc_rc" = 0 ]; then
  ok "learn_check_analogy_callback_same_skeleton_ok — 큰 그림 비유를 콜백으로 다시 부른 그림은 뼈대가 같아도 통과"
else bad "learn_check_analogy_callback_same_skeleton_ok" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── terms: 용어 부록을 표로 그리면 걸리고, 카드 그리드면 지난다 (utc, 2026-12-10 UX 학습용 부록이 table.choose 였다) ──
_lc_apx() { printf "s.replace('<section id=\"sources\">', '<section id=\"appendix\"><div class=\"slide\" data-title=\"부록 · 용어 1\">%s</div></section><section id=\"sources\">', 1)" "$1"; }
_lc_make tcard "$(_lc_apx '<ul class=\"terms\"><li><svg viewBox=\"0 0 160 100\"><rect class=\"hi\" x=\"0\" y=\"0\" width=\"9\" height=\"9\"/></svg><b>토스트</b><p>잠깐 떴다 사라지는 알림</p></li></ul>')"
_lc_run "$_lc_d/tcard.html"; _lc_rccard="$_lc_rc"
_lc_make ttable "$(_lc_apx '<table class=\"choose\"><tr><td>토스트</td><td>잠깐 떴다 사라지는 알림</td></tr></table>')"
_lc_run "$_lc_d/ttable.html"
if [ "$_lc_rccard" = 0 ] && [ "$_lc_rc" = 1 ] && printf '%s\n' "$_lc_out" | grep '^terms: ' | grep -qF '부록 · 용어 1'; then
  ok "learn_check_terms_table_fails — 용어 부록 카드 그리드는 통과 · 표는 종료 1과 「terms: 부록 · 용어 1 · 표」"
else bad "learn_check_terms_table_fails" "rc_card=$_lc_rccard rc_table=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── 학습용 틀(채움 자리 그대로)은 비유 장면이 비어 analogy 줄과, 채움 글이 남은 제목의 title 줄만 나온다 (amf AC-7 · wrv AC-6). 그리지 않은 장면은 통과하지 못하고, 다른 갈래는 틀 그대로 지난다 ──
_lc_run "$_lc_tpl"
if [ "$_lc_rc" = 1 ] && [ -n "$_lc_out" ] && ! printf '%s\n' "$_lc_out" | grep -qvE '^(analogy|title): ' \
   && printf '%s\n' "$_lc_out" | grep -q '^title: ' && ! grep -qF '<title><!--' "$_lc_tpl" \
   && printf '%s\n' "$_lc_out" | grep -qF 'fig-analogy · 사물 0개' && printf '%s\n' "$_lc_out" | grep -qF 'fig-concept-analogy · 사물 0개' && printf '%s\n' "$_lc_out" | grep -qF 'fig-principle-analogy · 사물 0개' \
   && printf '%s\n' "$_lc_out" | grep -qF 'fig-concept-analogy · 깨지는 곳' && printf '%s\n' "$_lc_out" | grep -qF 'fig-principle-analogy · 쉬운 말 조각' \
   && ! printf '%s\n' "$_lc_out" | grep -qF '같은 칸에 12살 단락'; then
  ok "learn_check_template_only_analogy — 학습용 틀을 그대로 넘기면 종료 1과 analogy 줄(장면 사물 0개 · 깨지는 곳 · 쉬운 말 조각 빈 자리, 칸마다 12살 단락 자리는 있음) · title 줄만, 틀 제목 자리는 주석 꼴이 아님"
else bad "learn_check_template_only_analogy" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── title: 탭 제목에 채움 글이 남거나 비면 걸린다 (wrv AC-6, (바) 2026-12-13 W50 학습용 두 파일의 실제 꼴) · 채운 제목은 지난다 ──
_lc_fail learn_check_title_placeholder_fails "s.replace('<head>', '<head><title><!-- 채움: 제목 --></title>', 1)" title '채움'
_lc_fail learn_check_title_empty_fails "s.replace('<head>', '<head><title>  </title>', 1)" title '비었거나'
_lc_make title_ok "s.replace('<head>', '<head><title>NAT와 포트 포워딩</title>', 1)"; _lc_run "$_lc_d/title_ok.html"
if [ "$_lc_rc" = 0 ] && [ "$_lc_out" = "학습용 검사 통과" ]; then
  ok "learn_check_title_filled_passes — 채운 제목은 종료 0(제목 요소가 없는 견본은 learn_check_fixture_ok 가 본다)"
else bad "learn_check_title_filled_passes" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── 2x2 세로 축 이름: rotate(180deg) 꼼수는 text-orientation: sideways 가 있어야 한글이 뒤집히지 않는다(qya, 2026-12-11 스크린샷) ──
# 선언 블록 단위로 본다: 세로 쓰기(vertical-rl) .fg-quad-y 블록이 하나 이상이고, 그 블록마다 마지막 text-orientation 값이 sideways. 못 찾으면 실패
_lc_qy="$(python3 - "$_lc_tpl" <<'PYEOF'
import re, sys
css = open(sys.argv[1], encoding='utf-8').read()
blocks = [b for sel, b in re.findall(r'([^{}]+)\{([^{}]*)\}', css) if '.fg-quad-y' in sel and 'vertical-rl' in b]
last = [(re.findall(r'text-orientation\s*:\s*([a-z-]+)', b) or ['없음'])[-1] for b in blocks]
print('ok' if blocks and all(v == 'sideways' for v in last) else 'blocks=%d last=%s' % (len(blocks), last))
PYEOF
)"
if [ "$_lc_qy" = ok ]; then
  ok "learn_template_quad_y_sideways — 세로 쓰기 .fg-quad-y 블록마다 마지막 text-orientation 이 sideways"
else bad "learn_template_quad_y_sideways" "$_lc_qy"; fi

# ── 끝 입력칸 세 칸: 개념 · 원리 · 응용 차례로 있고, 결과 줄 꼬리는 「후(층) 글」로 잇는다(tri, 2026-12-12 한 칸 후설명을 층별로 나눔) ──
_lc_rf="$(python3 - "$_lc_tpl" <<'PYEOF'
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
layers = re.findall(r'<textarea[^>]*class="reflect-in"[^>]*data-layer="([^"]+)"', s)
errs = []
if layers != ['개념', '원리', '응용']: errs.append('layers=%s' % layers)
if "'후(' + t.getAttribute('data-layer') + ') '" not in s: errs.append('후(층) 꼬리 없음')
if '후설명:' in s: errs.append('옛 후설명: 꼬리 남음')
print('ok' if not errs else ' '.join(errs))
PYEOF
)"
if [ "$_lc_rf" = ok ]; then
  ok "learn_template_reflect_three_layers — 끝 입력칸은 개념 · 원리 · 응용 세 칸, 꼬리는 「후(층) 글」"
else bad "learn_template_reflect_three_layers" "$_lc_rf"; fi

# ── 파싱 · 검사 중 예외(깊은 중첩) → 종료 2와 stderr 한 줄 ──
_lc_make deep "s.replace('<p class=\"core-line\">핵심</p>', '<p class=\"core-line\">' + '<span>' * 3000 + '핵심' + '</span>' * 3000 + '</p>', 1)"
_lc_run "$_lc_d/deep.html"
if [ "$_lc_rc" = 2 ] && [ -z "$_lc_out" ] && [ "$(wc -l < "$_lc_d/err" | tr -d ' ')" = 1 ] && ! grep -q Traceback "$_lc_d/err"; then
  ok "learn_check_parse_error_exit_2 — 검사 중 예외는 종료 2와 stderr 한 줄(traceback 없음)"
else bad "learn_check_parse_error_exit_2" "rc=$_lc_rc out=[$_lc_out] err=[$(head -c 300 "$_lc_d/err")]"; fi
