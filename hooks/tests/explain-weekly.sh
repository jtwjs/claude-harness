# explain 주간 복습 꼴 — learn_check.py 의 주간 갈래 · --topics 대조 (ADR-058). test.sh 가 source 한다.
# 「필요한 테스트」 (바) 실제로 겪은 문제: 2026-12-13 W50 주간 복습에서 받은 17개 주제 중 12개가 문항 없이 빠졌다(AC-2 · AC-3).
# 나머지는 갈래마다 걸릴 입력 하나와 정상 견본 하나(AC-1 · AC-4 · AC-5 · AC-6 · AC-8 · AC-12).
printf '\n[explain-weekly] 주간 복습 검사 — 주제 빠짐 · 주제당 문항 2 · 그림 0~1 · 후 줄 원문 · 순서 · 제목 · 목록 파일 오류\n'
_wk_py="$PLUGIN/skills/explain/scripts/learn_check.py"
_wk_d="$TMP/_wk_"
rm -rf "$_wk_d"; mkdir -p "$_wk_d"

# 주제 목록: FE 하나(후 줄 있음) · UX 하나(후 줄 없음, 틀린 기록 있음). 이름에 「 · 」와 따옴표가 든다(W50 실제 이름 꼴)
cat > "$_wk_d/topics.json" <<'JSONEOF'
{"week": "2000-W01", "topics": [
  {"area": "FE", "name": "Next.js App Router 큰 그림(RSC · 'use client' 경계)", "after": "서버 컴포넌트가 기본이고 'use client' 아래만 브라우저에서 돈다.", "confused": "", "wrong": []},
  {"area": "UX", "name": "폼 오류를 언제 보여 주나", "after": "", "confused": "onChange마다 띄웠다", "wrong": ["입력 중에 오류를 띄운다"]}
]}
JSONEOF

# 정상 견본 + 바꾼 견본. $1 이름 · $2 바꾸기(파이썬 식: s 를 받아 s 를 돌려줌, 빈 값이면 그대로)
_wk_make() {
  python3 - "$_wk_d/$1.html" "$2" <<'PYEOF'
import sys, html
out, edit = sys.argv[1], sys.argv[2]
A = "Next.js App Router 큰 그림(RSC · 'use client' 경계)"
B = "폼 오류를 언제 보여 주나"
def e(t): return html.escape(t, quote=True)
def q(n, area, topic, cid):
    return ('<div class="slide" data-title="퀴즈 %d"><div class="q" data-n="%d" data-layer="%s" data-topic="%s" data-answer="2">'
            '<p class="q-text">문항 %d</p><div class="opts"><button type="button" data-opt="1">a</button><button type="button" data-opt="2">b</button>'
            '<button type="button" data-opt="3">c</button><button type="button" data-opt="4">d</button></div>'
            '<div class="fb"><p data-for="2">해설 <a href="#%s">카드 보기</a></p></div></div></div>') % (n, n, area, e(topic), n, cid)
cards_fe = ('<section class="wk-area" data-area="FE"><div class="slide" data-title="FE"><h2>FE</h2></div>'
            '<div class="slide wk-card" data-topic="%s" id="topic-1"><h2>%s</h2>'
            '<p class="wk-core">%s</p><p class="wk-core">경계 위쪽은 서버에서 HTML로 온다.</p></div></section>') % (e(A), e(A), e("서버 컴포넌트가 기본이고 'use client' 아래만 브라우저에서 돈다."))
cards_ux = ('<section class="wk-area" data-area="UX"><div class="slide" data-title="UX"><h2>UX</h2></div>'
            '<div class="slide wk-card" data-topic="%s" id="topic-2"><h2>%s</h2>'
            '<p class="wk-core">칸을 떠날 때 검사한다.</p><p class="wk-confused">헷갈린 곳: onChange마다 띄웠다.</p>'
            '<figure class="fig" id="fig-topic-2" data-kind="flowchart"><div class="node">입력</div></figure></div></section>') % (e(B), e(B))
s = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>2000-W01 주간 복습</title></head>'
     '<body data-file="2000-01-07-weekly-review-2000-w01.html" data-area="복습" data-form="weekly"><main>'
     '<header><div class="slide" data-title="표지"><h1>2000-W01 주간 복습</h1></div></header>'
     '<section id="table"><div class="slide" data-title="이번 주 표"><table class="wk-table">'
     '<tr data-area="FE"><th>FE</th><td><a class="wk-t" data-topic="%s" href="#topic-1">%s</a></td></tr>'
     '<tr data-area="BE"><th>BE</th><td>이번 주 없음</td></tr>'
     '<tr data-area="UX"><th>UX</th><td><a class="wk-t" data-topic="%s" href="#topic-2">%s</a></td></tr>'
     '</table></div></section>' % (e(A), e(A), e(B), e(B))
     + cards_fe + cards_ux +
     '<section id="quiz">' + q(1, 'FE', A, 'topic-1') + q(2, 'FE', A, 'topic-1') + q(3, 'UX', B, 'topic-2') + q(4, 'UX', B, 'topic-2') + '</section>'
     '<section id="sources"><div class="slide" data-title="출처"><p>' + '가' * 600 + '</p></div></section>'
     '<section id="result"><div class="slide" data-title="결과 줄"><code id="result-line"></code>'
     '<p><button type="button" id="result-copy">복사</button> <button type="button" id="result-save">결과 저장</button> <span id="result-status"></span></p></div></section>'
     '</main></body></html>')
if edit:
    s = eval(edit, {'s': s, 'A': A, 'B': B, 'e': e, 'q': q})
open(out, 'w', encoding='utf-8').write(s)
PYEOF
}
_wk_run() { # $1 HTML · 나머지 인자 → _wk_out · _wk_rc · _wk_err
  local f="$1"; shift
  _wk_out="$(python3 "$_wk_py" "$f" "$@" 2>"$_wk_d/err")"; _wk_rc=$?; _wk_err="$(cat "$_wk_d/err")"
}
_wk_fail() { # $1 테스트 이름 · $2 바꾸기 · $3 갈래 · $4 줄에 들어갈 글자
  _wk_make "$1" "$2"; _wk_run "$_wk_d/$1.html" --topics "$_wk_d/topics.json"
  if [ "$_wk_rc" = 1 ] && printf '%s\n' "$_wk_out" | grep "^$3: " | grep -qF -- "$4"; then
    ok "$1 — 종료 1과 「$3: …$4…」 줄"
  else bad "$1" "rc=$_wk_rc out=[$_wk_out] err=[$_wk_err] want=[$3: …$4…]"; fi
}
_wk_exit2() { # $1 테스트 이름 · $2 stderr 에 들어갈 글자 · $3 HTML · 나머지 인자 → 종료 2 · stdout 빈 값 · stderr 한 줄(traceback 없음)
  local name="$1" want="$2" f="$3"; shift 3
  _wk_run "$f" "$@"
  if [ "$_wk_rc" = 2 ] && [ -z "$_wk_out" ] && [ "$(printf '%s\n' "$_wk_err" | wc -l | tr -d ' ')" = 1 ] && [ -n "$_wk_err" ] && ! printf '%s' "$_wk_err" | grep -q Traceback && printf '%s' "$_wk_err" | grep -qF -- "$want"; then
    ok "$name — 종료 2와 stderr 한 줄 「${_wk_err}」"
  else bad "$name" "rc=$_wk_rc out=[$_wk_out] err=[$_wk_err] want=[$want]"; fi
}

# ── 정상 견본 → 종료 0 (AC-1). 학습용 갈래(배역 · 앵커 · 비유 등)는 주간 꼴에서 돌지 않는다 ──
_wk_make ok ""; _wk_run "$_wk_d/ok.html" --topics "$_wk_d/topics.json"
if [ "$_wk_rc" = 0 ] && [ "$_wk_out" = "학습용 검사 통과" ]; then
  ok "learn_check_weekly_fixture_ok — 목록대로 채운 주간 견본은 종료 0과 「학습용 검사 통과」"
else bad "learn_check_weekly_fixture_ok" "rc=$_wk_rc out=[$_wk_out] err=[$_wk_err]"; fi

# ── topics: 목록 주제의 카드가 빠지면 그 주제 이름으로 걸린다 (AC-2, (바)) ──
_wk_fail learn_check_weekly_topic_missing_fails "s.replace(s[s.index('<section class=\"wk-area\" data-area=\"UX\">'):s.index('<section id=\"quiz\">')], '', 1)" topics '폼 오류를 언제 보여 주나'
_wk_fail learn_check_weekly_table_cell_missing_fails "s.replace('<a class=\"wk-t\" data-topic=\"' + e(B) + '\" href=\"#topic-2\">' + e(B) + '</a>', '이번 주 없음', 1)" topics '폼 오류를 언제 보여 주나 · 머리 표 칸 0개'

# ── quiz: 주제 문항이 2개가 아니면 걸린다 (AC-3, (바)) · 문항 data-layer 가 그 주제 갈래가 아니면 걸린다 (AC-12) ──
_wk_fail learn_check_weekly_quiz_count_fails "s.replace(q(4, 'UX', B, 'topic-2'), '', 1)" quiz '폼 오류를 언제 보여 주나'
_wk_fail learn_check_weekly_quiz_three_fails "s.replace(q(4, 'UX', B, 'topic-2'), q(4, 'UX', B, 'topic-2') + q(5, 'UX', B, 'topic-2'), 1)" quiz '폼 오류를 언제 보여 주나 · 문항 3개'
_wk_fail learn_check_weekly_quiz_layer_fails "s.replace('data-n=\"1\" data-layer=\"FE\"', 'data-n=\"1\" data-layer=\"개념\"', 1)" quiz 'Next.js App Router'

# ── core: 목록에 후 줄이 있는데 카드에 그 원문이 없으면 걸린다 (AC-5) ──
_wk_fail learn_check_weekly_after_missing_fails "s.replace(e(\"서버 컴포넌트가 기본이고 'use client' 아래만 브라우저에서 돈다.\"), '서버 컴포넌트가 기본이다.', 1)" core 'Next.js App Router'

# ── figs: 카드 하나에 그림 2장이면 걸린다 (AC-4) ──
_wk_fail learn_check_weekly_two_figs_fails "s.replace('<div class=\"node\">입력</div></figure>', '<div class=\"node\">입력</div></figure><figure class=\"fig\" id=\"fig-topic-2b\" data-kind=\"flowchart\"><div class=\"node\">둘째</div></figure>', 1)" figs '폼 오류를 언제 보여 주나'

# ── order: 퀴즈가 카드보다 앞이거나 끝 입력칸(reflect-in)이 있으면 걸린다 (AC-12) ──
_wk_fail learn_check_weekly_order_fails "s.replace('<section class=\"wk-area\" data-area=\"FE\">', q(9, 'FE', A, 'topic-1') + '<section class=\"wk-area\" data-area=\"FE\">', 1).replace(q(2, 'FE', A, 'topic-1'), '', 1)" order ''
_wk_fail learn_check_weekly_reflect_fails "s.replace('<code id=\"result-line\">', '<textarea class=\"reflect-in\" data-layer=\"주간\"></textarea><code id=\"result-line\">', 1)" order 'reflect-in'

# ── title: 주간 꼴도 탭 제목 채움 글을 잡는다 (AC-6) ──
_wk_fail learn_check_weekly_title_placeholder_fails "s.replace('<title>2000-W01 주간 복습</title>', '<title>채움: 2000-W01 주간 복습</title>', 1)" title '채움'

# ── chars: 이번 주 표 장은 세지 않는다. 표 길이는 목록 주제 수로 정해진다. 카드 장은 그대로 센다 (ADR-058 결정 4) ──
# 「필요한 테스트」 (바) 실제로 겪은 문제: 2026-12-14 W50 17개 주제 실측에서 표 장이 407자로 걸렸다. 주제 이름은 목록 그대로라 줄일 수 없다
_wk_make table_long "s.replace('</table></div></section>', '</table><p>' + '가' * 500 + '</p></div></section>', 1)"
_wk_run "$_wk_d/table_long.html" --topics "$_wk_d/topics.json"
if [ "$_wk_rc" = 0 ] && [ "$_wk_out" = "학습용 검사 통과" ]; then
  ok "learn_check_weekly_table_long_passes — 표 장이 400자를 넘어도 종료 0"
else bad "learn_check_weekly_table_long_passes" "rc=$_wk_rc out=[$_wk_out] err=[$_wk_err]"; fi
_wk_fail learn_check_weekly_card_long_fails "s.replace('<p class=\"wk-core\">칸을 떠날 때 검사한다.</p>', '<p class=\"wk-core\">' + '가' * 500 + '</p>', 1)" chars '자(상한 400)'

# ── 이름 맞추기는 유니코드 정규화와 상관없다: NFD 목록(macOS 파일 이름에서 뽑은 한글) · NFC HTML → 종료 0 (ADR-058 결정 4) ──
# 「필요한 테스트」 (나) 실제 환경 깨짐: 정규화가 다르면 모든 주제가 「카드 0개」로 걸린다(wrv 새 맥락 리뷰 재현)
python3 - "$_wk_d/topics.json" "$_wk_d/nfd.json" <<'PYEOF2'
import json, sys, unicodedata
d = json.load(open(sys.argv[1], encoding='utf-8'))
for t in d['topics']:
    for k in ('name', 'after', 'confused'):
        t[k] = unicodedata.normalize('NFD', t[k])
assert any(unicodedata.normalize('NFC', t['name']) != t['name'] for t in d['topics'])
json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
PYEOF2
_wk_run "$_wk_d/ok.html" --topics "$_wk_d/nfd.json"
if [ "$_wk_rc" = 0 ] && [ "$_wk_out" = "학습용 검사 통과" ]; then
  ok "learn_check_weekly_nfd_topics_pass — NFD 목록과 NFC HTML 은 같은 주제로 맞춰 종료 0"
else bad "learn_check_weekly_nfd_topics_pass" "rc=$_wk_rc out=[$_wk_out] err=[$_wk_err]"; fi

# 갈래 값도 같다: NFD 목록의 「내프로젝트」 갈래 · NFC HTML → 종료 0 (ADR-058 결정 4, wrv 재리뷰 재현)
_wk_make nfd_area "s.replace('data-area=\"UX\"', 'data-area=\"내프로젝트\"').replace('data-layer=\"UX\"', 'data-layer=\"내프로젝트\"')"
python3 - "$_wk_d/topics.json" "$_wk_d/nfd_area.json" <<'PYEOF2'
import json, sys, unicodedata
d = json.load(open(sys.argv[1], encoding='utf-8'))
for t in d['topics']:
    if t['area'] == 'UX':
        t['area'] = '내프로젝트'
    t['area'] = unicodedata.normalize('NFD', t['area'])
assert any(unicodedata.normalize('NFC', t['area']) != t['area'] for t in d['topics'])
json.dump(d, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
PYEOF2
_wk_run "$_wk_d/nfd_area.html" --topics "$_wk_d/nfd_area.json"
if [ "$_wk_rc" = 0 ] && [ "$_wk_out" = "학습용 검사 통과" ]; then
  ok "learn_check_weekly_nfd_area_pass — NFD 목록의 한글 갈래 값도 NFC HTML 과 맞춰 종료 0"
else bad "learn_check_weekly_nfd_area_pass" "rc=$_wk_rc out=[$_wk_out] err=[$_wk_err]"; fi

# ── 목록 파일 오류 → 종료 2, stderr 에 목록 파일 이름 (AC-8) ──
printf '{"week": "2000-W01", "topics": [' > "$_wk_d/broken.json"
printf '{"week": "2000-W01", "topics": [{"area": "백엔드", "name": "x"}]}' > "$_wk_d/badarea.json"
_wk_exit2 learn_check_weekly_topics_bad_exit2 none.json "$_wk_d/ok.html" --topics "$_wk_d/none.json"
_wk_exit2 learn_check_weekly_topics_bad_exit2 broken.json "$_wk_d/ok.html" --topics "$_wk_d/broken.json"
_wk_exit2 learn_check_weekly_topics_bad_exit2 badarea.json "$_wk_d/ok.html" --topics "$_wk_d/badarea.json"

# ── 인자 꼴: 주간인데 --topics 없음 · 학습용에 --topics → 종료 2, stderr 에 --topics (ADR-058 결정 2) ──
printf '<!DOCTYPE html><html><head><title>학습용</title></head><body data-file="x.html" data-area="FE"><main></main></body></html>' > "$_wk_d/learn.html"
_wk_exit2 learn_check_weekly_args_exit2 --topics "$_wk_d/ok.html"
_wk_exit2 learn_check_weekly_args_exit2 --topics "$_wk_d/learn.html" --topics "$_wk_d/topics.json"

# ── 주간 틀(weekly-template.html): 퀴즈 · 결과 저장 JS 가 학습용 틀과 글자 그대로 같다 (ADR-058 결정 5, AC-7) ──
# 「필요한 테스트」 (마): 노트 쪽 루틴이 읽는 결과 줄 · .result.txt 이름이 두 틀에서 갈라지면 결과를 잃는다.
_wk_tpl="$PLUGIN/skills/explain/assets/weekly-template.html"
_wk_ltpl="$PLUGIN/skills/explain/assets/learn-template.html"
_wk_js="$(python3 - "$_wk_ltpl" "$_wk_tpl" <<'PYEOF'
import re, sys
def scripts(p):
    try:
        s = open(p, encoding='utf-8').read()
    except OSError as e:
        return None
    return re.findall(r'<script\b[^>]*>(.*?)</script>', s, re.S)
a, b = scripts(sys.argv[1]), scripts(sys.argv[2])
if b is None: print('주간 틀 없음')
elif not a: print('학습용 틀 script 없음')
elif a != b: print('script 다름(학습용 %d개 · 주간 %d개)' % (len(a), len(b)))
else: print('ok')
PYEOF
)"
if [ "$_wk_js" = ok ]; then
  ok "weekly_template_script_same — 주간 틀 <script> 본문이 학습용 틀과 글자 그대로 같다"
else bad "weekly_template_script_same" "$_wk_js"; fi

# ── 주간 틀 뼈대: 검사가 읽는 자리와 차례 · 끝 입력칸 없음 · 결과 저장 id 넷 · 제목 자리가 주석 꼴 아님 (AC-12) ──
_wk_sk="$(python3 - "$_wk_tpl" <<'PYEOF'
import re, sys
try:
    s = open(sys.argv[1], encoding='utf-8').read()
except OSError:
    print('주간 틀 없음'); sys.exit()
body = re.sub(r'<!--.*?-->', '', s, flags=re.S)   # 채움 주석 안 예시는 세지 않는다
body = re.sub(r'<(script|style)\b[^>]*>.*?</\1>', '', body, flags=re.S)   # 틀 JS · CSS 안 글자(학습용과 같은 JS 의 reflect-in 셀렉터)는 요소가 아니다
errs = []
m = re.search(r'<body\b[^>]*>', body)
tag = m.group(0) if m else ''
if 'data-form="weekly"' not in tag: errs.append('body data-form=weekly 없음')
if 'data-area="복습"' not in tag: errs.append('body data-area=복습 없음')
pos = [body.find(x) for x in ('class="wk-table"', 'class="wk-area"', 'id="quiz"', 'id="result"')]
if -1 in pos or pos != sorted(pos): errs.append('차례 표 → 갈래 칸 → 퀴즈 → 결과 아님 %s' % pos)
if re.search(r'<textarea\b[^>]*reflect-in', body): errs.append('끝 입력칸 textarea.reflect-in 있음')
for i in ('result-line', 'result-copy', 'result-save', 'result-status'):
    if 'id="%s"' % i not in body: errs.append('%s 없음' % i)
t = re.search(r'<title>(.*?)</title>', s, re.S)
if not t or '<!--' in t.group(1): errs.append('title 자리가 없거나 주석 꼴')
print('ok' if not errs else ' · '.join(errs))
PYEOF
)"
if [ "$_wk_sk" = ok ]; then
  ok "weekly_template_skeleton — data-form · data-area 복습 · 표 → 갈래 칸 → 퀴즈 → 결과 · reflect-in 없음 · 결과 저장 id 넷 · 제목 자리 글"
else bad "weekly_template_skeleton" "$_wk_sk"; fi
