# explain 학습용 검사 learn_check.py — 저장한 학습용 결과의 셀 수 있는 규칙을 센다(ADR-054). test.sh 가 source 한다.
# 「필요한 테스트」 (바) 실제로 겪은 문제: 장 글자 1,118 · 1,280자(2026-12-10 학습용 결과)의 막을 입력 · 통과시킬 입력(AC-2).
# 나머지 갈래는 갈래마다 걸릴 입력으로 정상 작동을 본다(AC-3~8). 정상 견본은 모든 갈래를 지나는 최소 꼴이다.
printf '\n[explain-learn-check] 학습용 검사 — 장 설명 글 400자 · 콜백 · 앵커 · 배역 · 띠 · 한 장면 · 주장형 제목 · 실물 단계 그림 · 비유 이유 표시와 짝 · 깨지는 곳 · 용어 부록 표 금지\n'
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
# 실물 단계 그림(ADR-059): 왼쪽 줄 패널 + 오른쪽 이름 붙은 영역 상자 둘 + 단계로 켜지는 값 조각. 세 자리(큰 그림 · 개념 · 원리)에 꼭 둔다
def trace(fid, z1='Call Stack', z2='Web API', extra=''):
    return ('<figure class="fig" id="%s" data-kind="trace" data-steps="2"%s><div class="fig-body split"><div class="code">'
            '<span class="ln" data-n="1" data-hl="1"><span class="t">a()</span></span><span class="ln" data-n="2" data-hl="2-"><span class="t">b()</span></span></div>'
            '<div class="tr-zones"><div class="tr-zone" data-zone="%s"><p class="tr-zone-k">%s</p><span class="tr-tok grow" data-on="1" data-cast="1">a</span></div>'
            '<div class="tr-zone" data-zone="%s"><p class="tr-zone-k">%s</p><span class="tr-tok grow" data-on="2-" data-cast="1">a</span></div></div></div>'
            '<ol class="cap"><li data-on="1">하나</li><li data-on="2">둘</li></ol></figure>') % (fid, extra, z1, z1, z2, z2)
# 비유 장면(선택): 사물(g.fg-prop[data-real]) 둘 + 다리(ul.fg-bridge). 장면 뼈대(태그 · 클래스 차례)가 서로 다르다
SCENES = {
    'big': ('<svg class="fg-scene" viewBox="0 0 640 320"><g class="fg-prop" data-real="스레드" data-cast="1"><rect class="paper"/><path class="ink"/></g>'
            '<g class="fg-prop" data-real="요청 큐" data-cast="2"><circle class="soft"/></g></svg>'
            '<ul class="fg-bridge"><li><b>점원</b> → <code>스레드</code></li><li><b>줄</b> → <code>요청 큐</code></li></ul>'),
    'concept': ('<svg class="fg-scene" viewBox="0 0 640 320"><g class="fg-prop" data-real="캐시 항목"><polygon class="soft"/><text>가격표</text></g>'
                '<g class="fg-prop" data-real="DB 원본"><rect class="paper"/><rect class="ink"/></g></svg>'
                '<ul class="fg-bridge"><li><b>가격표</b> → <code>캐시 항목</code></li><li><b>주방</b> → <code>DB 원본</code></li></ul>'),
}
CAPS = '<ol class="cap"><li data-on="1">비유 문장 1</li><li data-on="2">비유 문장 2</li></ol>'
LIMIT = '<p class="fg-limit">비유는 여기서 실제와 다르다.</p>'
# 비유 그림 하나(선택). 쉬운 말 조각(span.kid-echo)은 없다(ADR-059 결정 5)
def analogy(fid, scene='concept', why='invisible', for_='fig-concept-trace', limit=True, extra=''):
    attrs = (' data-why="%s"' % why if why is not None else '') + (' data-for="%s"' % for_ if for_ is not None else '')
    return ('<figure class="fig" id="%s" data-kind="analogy"%s%s>' % (fid, attrs, extra)) + SCENES[scene] + CAPS + (LIMIT if limit else '') + '</figure>'
def with_analogy(s, fig):   # 개념 층 실물 그림 장 바로 뒤에 비유 장 하나를 끼운다
    tag = '<div class="slide" data-title="concept · 그림">'
    return s.replace(tag, '<div class="slide" data-title="concept · 비유"><h2 class="slide-claim">비유</h2>' + fig + '</div>' + tag, 1)
def ASK(ly, n=2):   # 끝 입력칸 한 칸의 주제 질문 묶음(ana 범위 추가)
    return '<ul class="reflect-ask" data-layer="%s">%s</ul>' % (ly, ''.join('<li>%s 질문 %d?</li>' % (ly, i) for i in range(1, n + 1)))
REFLECT = ('<section id="result"><div class="slide" data-title="결과 줄"><p class="reflect-k">다 읽고 나서</p>'
           + ''.join('<label class="reflect-q" for="r-%d"><b>%s</b>안내</label>%s<textarea id="r-%d" class="reflect-in" data-layer="%s"></textarea>'
                     % (i, ly, ASK(ly), i, ly) for i, ly in enumerate(('개념', '원리', '응용')))
           + '</div></section>')
def layer(lid, cb):
    s = '<section id="%s" class="layer">' % lid
    s += ('<div class="slide" data-title="%s · 목적지에서 이 조각"><h2 class="slide-claim">조각</h2>'
          '<figure class="fig" id="fig-%s-anchor" data-callback="fig-anchor"><div class="code">%s</div></figure></div>') % (lid, lid, anchor_lines(1))
    if lid in ('concept', 'principle'):
        s += '<div class="slide" data-title="%s · 들어가기"><p class="kid">%s 12살 단락.</p></div>' % (lid, lid)
        s += ('<div class="slide" data-title="%s · 실물"><h2 class="slide-claim">실물 %s</h2>%s</div>') % (lid, lid, trace('fig-%s-trace' % lid))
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
     '<div class="slide" data-title="큰 그림 · 쉬운 말"><p class="kid">큰 그림 12살 단락.</p></div>'
     '<div class="slide" data-title="큰 그림 · 실물"><h2 class="slide-claim">한 줄</h2>' + trace('fig-trace') + '<p class="core-line">핵심</p></div>'
     '<div class="slide" data-title="배역과 장난감 입력"><ul class="cast"><li data-cast="1"><b class="who">요청 A</b></li><li data-cast="2"><b class="who">요청 B</b></li></ul></div>'
     '<div class="slide" data-title="목적지"><h2 class="slide-claim">목적지</h2>'
     '<figure class="fig" id="fig-anchor" data-kind="code"><div class="code">ANCHOR</div></figure></div>'
     '</section>'
     '<section id="map"><div class="slide" data-title="전체 지도"><ol class="map">'
     '<li><span class="map-q">질문</span> <span class="map-like">장면: 캐시 한 칸</span> <a href="#concept">개념</a></li></ol></div>'
     '<div class="slide" data-title="도착 표"><table class="arrive"><thead><tr><th>층</th><th>증상</th><th>더하는 것</th><th>새 대가</th><th>한 장면</th></tr></thead>'
     '<tbody><tr data-row="concept"><th>개념</th><td>a</td><td>b</td><td>c</td><td>d</td></tr></tbody></table></div></section>'
     + layer('concept', '') + layer('principle', 'fig-concept') + layer('application', 'fig-principle') +
     '<section id="final">' + final_anchor + '<div class="slide" data-title="종합 · 1"><div class="q" data-n="9" data-layer="종합">문항</div></div></section>'
     '<section id="sources"><div class="slide" data-title="출처"><p>' + '가' * 600 + '</p></div></section>'
     + REFLECT + '</main></div></body></html>').replace('ANCHOR', anchor_lines(3))
if edit:
    s = eval(edit, {'s': s, 'anchor_lines': anchor_lines, 'trace': trace, 'analogy': analogy, 'with_analogy': with_analogy, 'SCENES': SCENES, 'CAPS': CAPS, 'LIMIT': LIMIT, 'ASK': ASK})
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

# ── 끝 입력칸 주제 질문(ana 범위 추가, PRD AC-15): 칸마다 ul.reflect-ask 묶음 · 글 있는 질문 2~3개 · 「채움」 글 없음 ──
_lc_fail reflect_ask_missing_fails "s.replace(ASK('원리'), '', 1)" reflect "원리 칸에 주제 질문(ul.reflect-ask) 없음"
_lc_fail reflect_ask_one_fails "s.replace(ASK('개념'), ASK('개념', 1), 1)" reflect "개념 칸 주제 질문 1개(2~3개)"
_lc_fail reflect_ask_four_fails "s.replace(ASK('응용'), ASK('응용', 4), 1)" reflect "응용 칸 주제 질문 4개(2~3개)"
_lc_fail reflect_ask_fill_left_fails "s.replace('<li>개념 질문 1?</li>', '<li>채움: 질문</li>', 1)" reflect "개념 칸 주제 질문에 채움 글이 남음"
_lc_fail reflect_ask_empty_item_fails "s.replace('<li>원리 질문 1?</li>', '<li><!-- 채움: 질문 --></li>', 1)" reflect "원리 칸 주제 질문 1개(2~3개)"
_lc_make reflect_ask_three "s.replace(ASK('원리'), ASK('원리', 3), 1)"; _lc_run "$_lc_d/reflect_ask_three.html"
if [ "$_lc_rc" = 0 ]; then ok "reflect_ask_three_ok — 질문 셋도 통과"
else bad "reflect_ask_three_ok" "rc=$_lc_rc out=[$_lc_out]"; fi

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
_lc_fail learn_check_like_map_missing_fails "s.replace(' <span class=\"map-like\">장면: 캐시 한 칸</span>', '')" like 지도
_lc_fail learn_check_like_arrive_missing_fails "s.replace('<th>한 장면</th>', '').replace('<td>d</td>', '')" like '도착 표'
# 옛 꼴 「~같다」가 남으면 걸린다(ADR-059 결정 7): 지도 행 글 · 도착 표 열 머리
_lc_fail learn_check_like_old_header_fails "s.replace('<th>한 장면</th>', '<th>~같다</th>')" like '한 장면'
_lc_fail learn_check_like_old_map_fails "s.replace('장면: 캐시 한 칸', '~같다: 점원')" like '지도 1번째 행'

# ── claim · analogy (AC-8) ──
_lc_fail learn_check_claim_missing_fails "s.replace('<h2 class=\"slide-claim\">주장 concept</h2>', '')" claim 'concept · 그림'
# ── trace: 실물 단계 그림 자리 · 꼴 (ana AC-2~5, ADR-059 결정 3) ──
# 실제로 겪은 문제: 2026-12-14 학습용 「서버 상태와 클라 상태 나누기」의 필수 그림 셋이 모두 비유였고, 둘이 핵심 동작에서 깨졌다
_lc_fail learn_check_trace_slot_big_fails "s.replace('id=\"fig-trace\" data-kind=\"trace\"', 'id=\"fig-trace\" data-kind=\"flowchart\"', 1)" trace '큰 그림 칸'
_lc_fail learn_check_trace_slot_concept_fails "s.replace('id=\"fig-concept-trace\" data-kind=\"trace\"', 'id=\"fig-concept-trace\" data-kind=\"flowchart\"', 1)" trace 'concept 층'
_lc_fail learn_check_trace_slot_principle_callback_fails "s.replace('id=\"fig-principle-trace\" data-kind=\"trace\"', 'id=\"fig-principle-trace\" data-kind=\"trace\" data-callback=\"fig-trace\"', 1)" trace 'principle 층'
_lc_fail learn_check_trace_one_zone_fails "s.replace(trace('fig-concept-trace'), trace('fig-concept-trace').replace('<div class=\"tr-zone\" data-zone=\"Web API\"><p class=\"tr-zone-k\">Web API</p><span class=\"tr-tok grow\" data-on=\"2-\" data-cast=\"1\">a</span></div>', ''), 1)" trace 'fig-concept-trace · 영역 상자(.tr-zone) 1개'
_lc_fail learn_check_trace_zone_name_empty_fails "s.replace(trace('fig-principle-trace'), trace('fig-principle-trace', z2=' '), 1)" trace 'fig-principle-trace · 이름 없는 영역 상자 1개'
_lc_fail learn_check_trace_zone_label_differs_fails "s.replace(trace('fig-trace'), trace('fig-trace').replace('<p class=\"tr-zone-k\">Web API</p>', '<p class=\"tr-zone-k\">웹 API</p>'), 1)" trace 'fig-trace · 이름 없는 영역 상자 1개'
_lc_fail learn_check_trace_step_line_missing_fails "s.replace(trace('fig-concept-trace'), trace('fig-concept-trace').replace(' data-hl=\"2-\"', ''), 1)" trace 'fig-concept-trace · 단계 2에 켜진 줄'
_lc_fail learn_check_trace_one_step_fails "s.replace(trace('fig-trace'), trace('fig-trace').replace('data-steps=\"2\"', 'data-steps=\"1\"'), 1)" trace 'fig-trace · 단계(data-steps) 1'
_lc_fail learn_check_trace_no_token_fails "s.replace(trace('fig-principle-trace'), trace('fig-principle-trace').replace(' data-on=\"1\" data-cast', ' data-cast').replace(' data-on=\"2-\" data-cast', ' data-cast'), 1)" trace 'fig-principle-trace · 단계로 켜지는 값'
# 콜백 실물 그림은 꼴을 세지 않는다(앞 그림 다시 부르기)
_lc_make trcb "s.replace('<section id=\"final\">', '<div class=\"slide\" data-title=\"실물 다시\"><h2 class=\"slide-claim\">다시</h2><figure class=\"fig\" id=\"fig-trace-again\" data-kind=\"trace\" data-callback=\"fig-trace\"><div class=\"tr-zones\"><div class=\"tr-zone\" data-zone=\"Call Stack\"><p class=\"tr-zone-k\">Call Stack</p></div></div></figure></div><section id=\"final\">', 1)"
_lc_run "$_lc_d/trcb.html"
if [ "$_lc_rc" = 0 ]; then
  ok "learn_check_trace_callback_skipped_ok — 콜백으로 다시 부른 실물 그림은 상자 하나 · 단계 없음이어도 통과"
else bad "learn_check_trace_callback_skipped_ok" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── analogy: 비유는 선택 · 이유 표시 · 돕는 실물 그림 짝 · 다리 · 깨지는 곳 (ana AC-6~9, ADR-059 결정 5) ──
_lc_make anok "with_analogy(s, analogy('fig-concept-analogy'))"; _lc_run "$_lc_d/anok.html"
if [ "$_lc_rc" = 0 ] && [ "$_lc_out" = "학습용 검사 통과" ]; then
  ok "learn_check_analogy_ok — 이유 표시 · 앞 실물 그림 짝 · 다리 · 깨지는 곳을 갖춘 비유(쉬운 말 조각 없음)는 통과"
else bad "learn_check_analogy_ok" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi
_lc_fail learn_check_analogy_why_missing_fails "with_analogy(s, analogy('fig-concept-analogy', why=None))" analogy 'fig-concept-analogy · 이유 표시(data-why)'
_lc_fail learn_check_analogy_why_bad_fails "with_analogy(s, analogy('fig-concept-analogy', why='pretty'))" analogy 'fig-concept-analogy · 이유 표시(data-why)'
_lc_fail learn_check_analogy_for_missing_fails "with_analogy(s, analogy('fig-concept-analogy', for_=None))" analogy 'fig-concept-analogy · 돕는 실물 그림(data-for) 없음'
_lc_fail learn_check_analogy_for_not_trace_fails "with_analogy(s, analogy('fig-concept-analogy', for_='fig-concept'))" analogy 'fig-concept-analogy · data-for fig-concept'
_lc_fail learn_check_analogy_for_dangling_fails "with_analogy(s, analogy('fig-concept-analogy', for_='fig-nope'))" analogy 'fig-concept-analogy · data-for fig-nope'
_lc_fail learn_check_analogy_for_after_fails "with_analogy(s, analogy('fig-concept-analogy', for_='fig-principle-trace'))" analogy 'fig-concept-analogy · 돕는 실물 그림 fig-principle-trace이 뒤에 있음'
_lc_fail learn_check_analogy_limit_missing_fails "with_analogy(s, analogy('fig-concept-analogy', limit=False))" analogy 'fig-concept-analogy · 깨지는 곳'
_lc_fail learn_check_analogy_bridge_missing_name_fails "with_analogy(s, analogy('fig-concept-analogy').replace('<code>DB 원본</code>', '<code>DB</code>'))" analogy '다리(ul.fg-bridge)에 없는 실제 이름 DB 원본'

# ── analogy 장면 (amf): 옛 틀 · 사물 수 · 같은 뼈대 — 비유를 둘 때 그대로 지킨다 ──
# 실제로 겪은 문제: 2026-12-10 학습용 4장의 비유 그림이 주제와 상관없이 모두 얼굴 줄 + 말풍선 꼴이었다
_lc_fail learn_check_analogy_face_frame_fails "with_analogy(s, analogy('fig-concept-analogy').replace('<svg class=\"fg-scene\"', '<div class=\"fg-cast-row\"><div class=\"fg-char\" data-cast=\"1\"><span class=\"fg-face\"></span></div></div><p class=\"fg-say\">말</p><svg class=\"fg-scene\"', 1))" analogy 'fig-concept-analogy · 옛 틀'
_lc_fail learn_check_analogy_one_prop_fails "with_analogy(s, analogy('fig-concept-analogy').replace('<g class=\"fg-prop\" data-real=\"DB 원본\"><rect class=\"paper\"/><rect class=\"ink\"/></g>', '', 1))" analogy 'fig-concept-analogy · 사물 1개'
# 같은 뼈대: 비유 둘이 같은 장면 뼈대면 걸린다. 콜백으로 다시 부른 비유는 비교에서 빠진다
_lc_two="with_analogy(with_analogy(s, analogy('fig-concept-analogy-2', scene='big')), analogy('fig-concept-analogy', scene='big').replace('스레드', '캐시 항목').replace('요청 큐', 'DB 원본'))"
_lc_fail learn_check_analogy_same_skeleton_fails "$_lc_two" analogy '장면 뼈대가 같음'
_lc_make samecb "with_analogy(s, analogy('fig-concept-analogy') + analogy('fig-concept-analogy-again', for_=None, why=None, extra=' data-callback=\"fig-concept-analogy\"'))"
_lc_run "$_lc_d/samecb.html"
if [ "$_lc_rc" = 0 ]; then
  ok "learn_check_analogy_callback_same_skeleton_ok — 비유를 콜백으로 다시 부른 그림은 뼈대가 같아도 · 이유 표시 · 짝이 없어도 통과"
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

# ── 학습용 틀(채움 자리 그대로)은 실물 그림 영역 상자 이름이 비어 trace 줄과, 채움 글이 남은 제목의 title 줄만 나온다 (ana AC-11 · wrv AC-6). 채우지 않은 틀은 통과하지 못하고, 다른 갈래는 틀 그대로 지난다 ──
_lc_run "$_lc_tpl"
if [ "$_lc_rc" = 1 ] && [ -n "$_lc_out" ] && ! printf '%s\n' "$_lc_out" | grep -qvE '^(trace|title|reflect): ' \
   && printf '%s\n' "$_lc_out" | grep -q '^reflect: 개념 칸' && printf '%s\n' "$_lc_out" | grep -q '^reflect: 원리 칸' && printf '%s\n' "$_lc_out" | grep -q '^reflect: 응용 칸' \
   && printf '%s\n' "$_lc_out" | grep -q '^title: ' && ! grep -qF '<title><!--' "$_lc_tpl" \
   && printf '%s\n' "$_lc_out" | grep -qF 'trace: fig-trace · ' && printf '%s\n' "$_lc_out" | grep -qF 'trace: fig-concept-trace · ' && printf '%s\n' "$_lc_out" | grep -qF 'trace: fig-principle-trace · '; then
  ok "learn_check_template_only_trace — 학습용 틀을 그대로 넘기면 종료 1과 세 자리 실물 그림의 trace 줄 · 세 칸 주제 질문의 reflect 줄 · title 줄만(비유 · 한 장면 · 다른 갈래 줄 없음)"
else bad "learn_check_template_only_trace" "rc=$_lc_rc out=[$_lc_out] err=[$(cat "$_lc_d/err")]"; fi

# ── 학습용 틀의 그림 자리: 실물 그림 셋(큰 그림 · 개념 · 원리, 콜백 아님) · 비유 0 · 쉬운 말 조각 · 「~같다」 0 · 두 틀에 실물 그림 CSS (ana AC-11, ADR-059 결정 1 · 5 · 7) ──
_lc_ts="$(python3 - "$_lc_tpl" "$PLUGIN/skills/explain/assets/weekly-template.html" <<'PYEOF'
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
w = open(sys.argv[2], encoding='utf-8').read()
body = s[s.index('<body'):]
errs = []
figs = re.findall(r'<figure\b[^>]*>', body)
def attr(tag, name):
    m = re.search(r'\s%s="([^"]*)"' % name, tag)
    return m.group(1) if m else None
traces = [attr(t, 'id') for t in figs if attr(t, 'data-kind') == 'trace' and attr(t, 'data-callback') is None]
if traces != ['fig-trace', 'fig-concept-trace', 'fig-principle-trace']: errs.append('traces=%s' % traces)
if any(attr(t, 'data-kind') == 'analogy' for t in figs): errs.append('비유 그림 남음')
for sid, fid in (('big', 'fig-trace'), ('concept', 'fig-concept-trace'), ('principle', 'fig-principle-trace')):
    a = body.find('<section id="%s"' % sid); b = body.find('id="%s"' % fid)
    nxt = body.find('<section', a + 1)
    if not (0 <= a < b and (nxt < 0 or b < nxt)): errs.append('%s 자리 밖' % fid)
for word in ('kid-echo', '~같다'):
    if word in s: errs.append('%s 남음' % word)
for name, t in (('learn', s), ('weekly', w)):
    css = t[:t.index('</style>')]
    for sel in ('.tr-zones', '.tr-zone', '.tr-zone-k', '.tr-tok'):
        if not re.search(re.escape(sel) + r'[\s{,:.]', css): errs.append('%s CSS에 %s 없음' % (name, sel))
print('ok' if not errs else ' '.join(errs))
PYEOF
)"
if [ "$_lc_ts" = ok ]; then
  ok "learn_template_trace_slots — 틀에 실물 그림 셋(큰 그림 · 개념 · 원리) · 비유 0 · 쉬운 말 조각 · 「~같다」 없음 · 두 틀에 실물 그림 CSS"
else bad "learn_template_trace_slots" "$_lc_ts"; fi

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
body = s[s.index('<body'):]
for ly, guide in (('개념', '무엇이고 왜?'), ('원리', '어떻게 도나?'), ('응용', '이 조건이면 무엇을 고르나?')):
    m = re.search(r'<label class="reflect-q"[^>]*><b>%s</b>([^<]*)</label>\s*(?:<!--.*?-->\s*)*<ul class="reflect-ask" data-layer="%s">(.*?)</ul>\s*<textarea[^>]*data-layer="%s"' % (ly, ly, ly), body, re.S)
    if not m: errs.append('%s 칸 주제 질문 묶음 자리 없음' % ly)
    elif m.group(1) != guide: errs.append('%s 칸 안내 바뀜' % ly)
    elif len(re.findall(r'<li>', m.group(2))) not in (2, 3): errs.append('%s 칸 질문 자리 수' % ly)
print('ok' if not errs else ' '.join(errs))
PYEOF
)"
if [ "$_lc_rf" = ok ]; then
  ok "learn_template_reflect_three_layers — 끝 입력칸은 개념 · 원리 · 응용 세 칸, 꼬리는 「후(층) 글」, 칸마다 안내 그대로 · 그 아래 주제 질문 묶음 자리(ul.reflect-ask) 2~3개"
else bad "learn_template_reflect_three_layers" "$_lc_rf"; fi

# ── 파싱 · 검사 중 예외(깊은 중첩) → 종료 2와 stderr 한 줄 ──
_lc_make deep "s.replace('<p class=\"core-line\">핵심</p>', '<p class=\"core-line\">' + '<span>' * 3000 + '핵심' + '</span>' * 3000 + '</p>', 1)"
_lc_run "$_lc_d/deep.html"
if [ "$_lc_rc" = 2 ] && [ -z "$_lc_out" ] && [ "$(wc -l < "$_lc_d/err" | tr -d ' ')" = 1 ] && ! grep -q Traceback "$_lc_d/err"; then
  ok "learn_check_parse_error_exit_2 — 검사 중 예외는 종료 2와 stderr 한 줄(traceback 없음)"
else bad "learn_check_parse_error_exit_2" "rc=$_lc_rc out=[$_lc_out] err=[$(head -c 300 "$_lc_d/err")]"; fi
