# Step 3: tutorial-template

## 읽어야 할 파일

- CLAUDE.md, docs/tv4-2026-12-07/PRD.md · ARCHITECTURE.md · ADR.md
- docs/tv4-2026-12-07/DESIGN-DOC.md 「10. 상세 설계」(화면 순서 정본)
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html (전체, 고칠 파일)
- plugins/claude-harness/skills/tutorial/SKILL.md (step 2 결과. 틀 자리 이름을 이 글과 맞춘다)
- plugins/claude-harness/skills/tutorial/references/arch-map.md (step 2 결과, 띠 셋)
- plugins/claude-harness/skills/explain/references/area-map.md 「HTML 꼴」(step 1 결과, 체크 칸 없는 행 꼴)
- plugins/claude-harness/skills/explain/references/learn-look.md 「그림 카드」(부품 · `data-steps` · `data-on` · `.grow`) · 「한 장씩 넘기기」(뼈대 넷)
- 이 동작을 단언하는 기존 자동 테스트: 없음(검증 세션 확인)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-7 · AC-11 · AC-12 — 튜토리얼 결과가 이 틀을 복사해 채우므로, 틀이 v4 꼴(1장 Why 열기 · 2장 멈춘 큰 지도 · 2단 화면 · 점선 한 줄 · 장 카드 · 끝 화면 둘)을 갖는다. 결과 확인은 step 4

## 작업

`plugins/claude-harness/skills/tutorial/assets/tutorial-template.html` 한 파일만 고친다. 채움 주석(`<!-- 채움: … -->`) 꼴 · 학습용 틀 `<style>` 첫 블록 · `<script>`를 넣는 채움 자리 둘 · 뼈대 넷(`.deck > aside.rail` · `main.stage` · `nav.deck-ctrl`)은 지금 그대로 둔다. 색은 `learn-look.md` CSS 변수만 쓴다.

1. 튜토리얼 부품 `<style>`(이 틀 자신의 블록)
   - 띠 · 연결 표 · 요청 추적 · 결정 카드 · 가리기 안내 CSS는 그대로 둔다
   - 아래 CSS를 더한다. 견본 v4에서 확인한 클래스 이름 그대로이고, 장 카드 열만 칸 너비에 맞춘다(ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」)

```css
/* 2단 · 큰 지도 · 장 카드 · 점선 한 줄 · 끝 화면 */
.slide.wide { max-width: 1280px; }
.two { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); gap: 20px; align-items: start; }
.two > .l, .two > .r { min-width: 0; }
.two .fig { margin: 0; }
.two .r > ol { margin-top: 0; padding-left: 1.2em; }
.two .r > ol > li + li { margin-top: 8px; }
.flow.col { flex-direction: column; }
.flow.col > .arr { transform: rotate(90deg); margin: 6px auto; }
.flow.col > .node { flex: none; }
.stack { display: grid; gap: 6px; }
.stack > .node { flex: none; padding: 9px 12px; }
.vs { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; }
.vs .node b { font-size: .84rem; }
.bigmap { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr); gap: 16px; align-items: start; }
.bigmap .links { margin-top: 0; font-size: .74rem; }
.bigmap .breaks { font-size: .8rem; }
.feat td:first-child { font-weight: 750; white-space: nowrap; }
#map ol.map { display: none; }
.story { margin: 18px 0 0; padding: 14px 16px; border-radius: 14px; background: var(--surface); border: 1px solid var(--line); }
.story-k { margin: 0 0 10px; font-size: .72rem; font-weight: 800; letter-spacing: .1em; color: var(--accent); }
.story .flow { flex-wrap: wrap; }
.story .node b { font-size: .82rem; }
.chap-grid { margin-top: 14px; display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 10px; }
.chap { display: flex; flex-direction: column; gap: 6px; padding: 12px; border-radius: 12px; background: var(--surface-2); border: 1px solid var(--line); color: var(--text); text-decoration: none; font-size: .8rem; line-height: 1.45; }
.chap:hover { border-color: var(--accent); }
.chap-n { font-size: .68rem; font-weight: 800; color: var(--accent); }
.chap b { font-size: .92rem; }
.chap-f, .chap-d { color: var(--muted); font-size: .74rem; }
.chap-d { margin-top: auto; padding-top: 6px; border-top: 1px dashed var(--line); }
.ch-foot { margin-top: 22px; padding-top: 10px; border-top: 1px dashed var(--line); display: flex; gap: 16px; align-items: baseline; justify-content: space-between; }
.ch-foot .hint { margin: 0; font-size: .74rem; }
.ch-foot .back { margin: 0; padding: 0; border: 0; white-space: nowrap; font-size: .8rem; }
.end-q, .nr-list { display: grid; gap: 8px; padding-left: 1.4em; }
.nr-at { display: block; font-size: .72rem; font-weight: 800; color: var(--muted); }
@media (max-width: 860px) {
  .two, .bigmap, .vs { grid-template-columns: minmax(0, 1fr); }
  .feat td:first-child { white-space: normal; }
  .ch-foot { flex-direction: column; gap: 6px; }
}
```

2. 띠: `.band`의 `.band-k` 넷을 셋(클라이언트 · 서버 · 외부)으로 바꾼다. 띠 CSS는 그대로 쓴다
3. 전체 지도 화면(`section#map > .slide`)을 다시 짠다. 순서:
   - `p.slide-k` 전체 지도 · `h2` 읽는 순서 한 줄(채움)
   - 장 흐름 그림 `figure.fig#fig-map`(멈춘 그림, `data-steps` 없음): `.mapfig` 안에 장마다 `.mnode`(`a.badge href="#ch-N"` · `.node-k`(Why · 큰 그림 · What · How) · `b` 장 제목 · `.mq` 짧은 질문) + 사이 `.mlink`. 넷을 두고 장 수만큼 더하거나 뺀다는 채움 주석
   - `ol.map`(화면에서는 CSS로 숨김, 왼쪽 지도 칸 재료): 행마다 `<li><span class="map-q"><!-- 채움: 질문 --></span> <a href="#ch-N">N장 · 이름</a></li>`. 체크 칸 · `label` 없음. 채움 주석: 규칙은 `area-map.md`, 장 하나가 행 하나, 장 수만큼
   - `div.story`: `p.story-k` 한 줄 이야기 + `.flow` 안에 장마다 `.node`(`.node-k` 「N · 이름」 · `b` 장의 한 문장) + 사이 화살표 `svg.arr`
   - `div.chap-grid`: 장마다 `a.chap href="#ch-N"`(`.chap-n` 「N장 · 이름」 · `b` 제목 · `span` 한 줄 · `.chap-f` 「핵심 코드 · …」 · `.chap-d` 「결정 · …」(학습용이면 이 줄을 지운다는 주석))
   - 지금 있는 체크 안내 · 행 셋(`input type="checkbox"`)은 지운다
4. 장 칸을 넷으로 다시 짠다. 장 칸 위 주석: 장 칸은 장 수만큼(하한 3: Why · 큰 그림 · How) 더하거나 뺀다 · 순서 1장 Why → 2장 큰 그림 → What 0개 이상 → How 1개 이상 · 안쪽 동작 · 결정 카드는 화면 하나에 하나, 2단 · 오른쪽 글이 4줄을 넘으면 화면을 나눈다 · 그림이 전체를 보이면 `data-steps` 없음, 순서를 보이면 `data-steps` · 장 마지막 화면 아래에 `.ch-foot` 하나
   - 공통 2단 화면 꼴(안쪽 동작 · 결정 카드 · 누구의 어떤 문제):

```html
<div class="slide" data-title="N장 · 안쪽 동작">
  <p class="slide-k">안쪽 동작</p>
  <div class="two">
    <div class="l"><!-- 채움: 왼쪽 그림 카드 하나. 고르는 표는 SKILL.md 「장 꼴」 --></div>
    <div class="r"><!-- 채움: 오른쪽 글 4줄 이하(ol) 또는 결정 카드(.dcard 하나) --></div>
  </div>
</div>
```

   - 장 끝 점선 한 줄 꼴(장 마지막 화면 안 맨 아래):

```html
<div class="ch-foot"><p class="hint">출처: <!-- 채움: 레포 기준 상대 경로 · 커밋 · PR. 제품 재료는 파일 이름과 「레포 밖」만 --></p><p class="back"><a href="#map">↑ 전체 지도</a></p></div>
```

   - `section#ch-1`(Why): 들어가기(`slide narrow`: `layer-no` 「1장 / <!-- 채움: 장 수 --> · Why」 · `layer-h` · `ch-meta` 답하는 지도 칸 · `ch-link` 레포 한 줄 소개 · `problem` · `kid` 학습용만) → 누구의 어떤 문제(`.two`, 왼쪽 `.vs` 전후 그림 카드 멈춘 그림 — 왼쪽 `.node.is-bad` 지금 · 오른쪽 `.node.ok` 이 서비스, 오른쪽 `p` 셋: 누구 · 어떤 문제 · 한 줄 정의 + `p.hint` 출처(제품 재료면 파일 이름 · 「레포 밖」, 없으면 「레포 안 기록만 읽었다」)) → 주요 기능과 코드 자리(`table.links.feat`: 기능 · 사용자가 하는 일 · 코드 자리, 아래 `p.hint` 「짝은 폴더 이름으로 한 추정」 채움) → 중심 사례(지금 꼴 그대로) → 안쪽 동작(`.two`, 왼쪽은 자라는 흐름 예시: `figure.fig[data-steps="3"]` 안 `.flow.col`에 `.node.grow[data-on]` 셋 · `ol.cap` · `.fig-ctrl`. 오른쪽 `ol` — 제품 의도 · git 역사(git 아니면 「git 역사 없음」)) → 결정 카드(`.two`, 오른쪽 `.dcard` 하나, 포트폴리오용만) + `.ch-foot`
   - `section#ch-2`(큰 그림, `layer-no` 「2장 / … · 큰 그림」): 들어가기 → 아키텍처 지도(`div.slide.wide`, `figure.fig#fig-arch`에 `data-steps` 없음, `.fig-ctrl` · `ol.cap` 없음. `.fig-body > .bigmap` 안 왼쪽 `div`에 `.bands`(띠 셋) + `ol.breaks`(끊기면 보이는 연결 1~2줄, `li.is-hl`), 오른쪽에 `table.links`(행 `data-on` · `data-hl` 없음, 끊기면 보이는 연결 행은 `class="is-hl"`, 설정에만 있으면 `class="claim"`, 동기/비동기 칸 「동기 | 비동기 | 모름」). 지도 아래 `div.below` 한 문장) → 결정 카드(`.two`) + `.ch-foot`
   - `section#ch-3`(What): 들어가기 → 중심 사례 → 안쪽 동작(`.two`, 왼쪽 `.stack` 멈춘 그림 예시) → 결정 카드(`.two`) + `.ch-foot`
   - `section#ch-4`(How): 들어가기 → 요청 추적(지금 `fig-trace` 꼴 그대로, `data-steps` 있음) → 안쪽 동작(`.two`) → 결정 카드(`.two`) + `.ch-foot`
   - 학습용이면 결정 카드 화면을 지우고 `.ch-foot`을 그 장 마지막 화면으로 옮긴다는 채움 주석
   - 지금 있는 장 끝 화면 셋(`data-title="N장 · 끝"`, `.checkpoint` · `button.cp-btn` · `p.back`)은 지운다
5. 끝 화면 둘을 장 칸 뒤 · `section#unread` 앞에 더한다

```html
<section id="recall">
  <div class="slide narrow" data-title="끝 회수">
    <p class="slide-k">이제 답할 수 있나</p>
    <p class="promise"><b>다 읽으면</b><span><!-- 채움: 표지 약속 그대로 --></span></p>
    <!-- 채움: 지도 질문마다 한 줄. 질문은 #map ol.map 과 같게, 링크는 그 장. 퀴즈가 아니다 -->
    <ol class="end-q">
      <li><span><!-- 채움: 질문 --></span> <a href="#ch-1">1장</a></li>
    </ol>
  </div>
</section>

<!-- 채움: 포트폴리오용만 아래 화면을 둔다. 학습용이면 지운다 -->
<section id="no-record">
  <div class="slide narrow" data-title="기록 없음 질문 모음">
    <p class="slide-k">기억으로 채울 것</p>
    <h2>기록 없음 질문 모음</h2>
    <!-- 채움: 결정 카드의 .no-record 질문을 모두, 장 · 카드 이름과 함께. 개수가 카드 안 .no-record 수와 같다. 하나도 없으면 「없음 — 결정 카드 칸이 모두 기록에서 채워졌다」 한 줄 -->
    <ol class="nr-list">
      <li><span class="nr-at"><!-- 채움: N장 · 결정 카드 M · 칸 이름 --></span><!-- 채움: 질문 --></li>
    </ol>
  </div>
</section>
```

6. 표지 가리기 안내 주석: 「포트폴리오용만 둔다. 제품 재료를 썼으면 글 끝에 「레포 밖 재료도 들어 있다.」를 더한다」

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 아래 `T=plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`
- 체크 · 장 끝 화면 없음: `grep -cE 'type="checkbox"|cp-btn|· 끝"' $T` 가 0
- 2단 · 점선 한 줄: `grep -c 'class="two"' $T` ≥ 6 · `grep -c 'class="ch-foot"' $T` 가 4 · `grep -c 'href="#map">↑ 전체 지도' $T` 가 4
- 큰 지도 멈춤 · 추적 자람: `grep -c 'id="fig-arch" data-steps' $T` 가 0 · `grep -c 'id="fig-trace" data-steps' $T` 가 1 · `grep -c 'class="slide wide"' $T` 가 1 · `grep -c 'class="bigmap"' $T` 가 1
- 띠 셋: `grep -cE 'band-k">(클라이언트|서버|외부)<' $T` 가 3 · `grep -cE '들어오는 문|저장과 바깥|사용자 쪽' $T` 가 0
- 전체 지도: `grep -c 'class="chap-grid"' $T` 가 1 · `grep -c 'class="story"' $T` 가 1 · `grep -c 'auto-fill' $T` ≥ 1
- 끝 화면: `grep -c 'id="recall"' $T` 가 1 · `grep -c 'id="no-record"' $T` 가 1 · `grep -c 'class="feat' $T` ≥ 1
- 장 칸 넷: `grep -cE '<section id="ch-[1-4]"' $T` 가 4
- 태그 짝: `python3 -c "import re,sys;t=open(sys.argv[1]).read();t=re.sub(r'<!--.*?-->','',t,flags=re.S);[print(k,t.count('<'+k),t.count('</'+k+'>')) for k in ('div','section','figure','ol','table')]" $T` 출력 줄마다 두 수가 같다
- 사본 없음 · 외부 요청 없음 · 색 값 없음(지금 기준 그대로): 주석 밖 `<script` 0(`grep -v '<!--' $T | grep -c '<script'`) · `grep -c 'learn-template.html' $T` ≥ 2 · `grep -cE '(src|href)="https?:' $T` 0 · `grep -cE '#[0-9a-fA-F]{3,6}\b' $T` 0
- 범위: `git diff --name-only <step 3 시작 sha>` 가 이 파일 하나뿐
- tdd: false 이유: HTML 틀이고 「필요한 테스트」 (가)~(바)에 드는 동작이 없다. 화면 · 넘기기 · 폰 폭은 step 4 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/tv4-2026-12-07/ARCHITECTURE.md` 「불변 규칙」 · 「ADR 문턱을 못 넘은 기술 결정」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/tv4/index.json`의 step 3에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 틀에 실제 서비스 · 회사 이름 · 코드 이름을 넣지 않는다. 채움 주석과 일반 이름만 둔다(공개 레포).
- 이 step만의 멈춤 조건: 이 파일 밖(SKILL.md · explain 파일 포함)을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다.
