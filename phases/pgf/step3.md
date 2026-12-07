# Step 3: tutorial-template

## 읽어야 할 파일

- CLAUDE.md, docs/pgf-2026-12-07/PRD.md · ARCHITECTURE.md · ADR.md(ADR-050)
- docs/pgf-2026-12-07/DESIGN-DOC.md 「10. 상세 설계」(화면 순서 정본)
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html (전체, 고칠 파일)
- plugins/claude-harness/skills/tutorial/references/page-map.md (step 1 결과. 칸 이름 · 표 다섯 칸 · 정해진 빈칸 글)
- plugins/claude-harness/skills/tutorial/SKILL.md (step 2 결과. 장 꼴)
- plugins/claude-harness/skills/explain/references/learn-look.md (CSS 변수 · 그림 카드 규칙. 고치지 않는다)
- 이 동작을 단언하는 기존 자동 테스트: 없음(틀 HTML을 읽는 테스트 없음, 검증 세션 확인)

## 의도

- 채우는 수용 조건: AC-6(전체 지도 · 장 카드 · 지도 행에 페이지 지도 칸) · AC-8(폰 폭 한 단) · AC-9(있는 부품 이름 그대로) — 그리고 AC-2 · AC-3이 결과에 나올 틀 자리. 결과 확인은 step 4

## 작업

한 파일만 고친다: `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`. 있는 class 이름 · 칸 이름은 바꾸거나 지우지 않는다(rqm 트랙이 가리킨다, 하네스 레포 ADR-050 결정 5). 색 · 글꼴은 `learn-look.md`의 CSS 변수만 쓴다(색 값 직접 쓰기 0). 외부 주소 · `<script>` 추가 0.

장 칸 id는 장 번호다(SKILL.md 「틀과 저장」 1번: 장 칸 id `ch-N`, 그림 id에 장 번호). 페이지 지도 장을 3장 자리에 넣으면 지금 3장 What · 4장 How 칸의 id 번호가 하나씩 밀린다. 이 번호 밀림은 지휘에 미리 알렸다. class 이름은 그대로다.

1. 장 칸 순서를 다섯으로 한다: `ch-1` Why · `ch-2` 큰 그림 · `ch-3` 페이지 지도(새로) · `ch-4` What(지금 `ch-3` 칸) · `ch-5` How(지금 `ch-4` 칸)
   - 지금 What 칸 안의 `ch-3` 번호(section id · `layer-no`의 「3장」 · `data-title`의 「3장 · 」 · 그림 id `fig-ch-3` 등)를 4로, How 칸의 4를 5로 고친다. 그 칸 안 class · 채움 주석 글은 그대로다
   - 장 칸 앞 채움 주석(「장 칸은 넷(…)을 두고」)을 「장 칸은 다섯(ch-1 Why · ch-2 큰 그림 · ch-3 페이지 지도 · ch-4 What · ch-5 How)을 두고 장 수만큼 더하거나 뺀다. 페이지 지도 칸은 앱 화면이 있을 때만 두고, 없으면 지우고 뒤 장 번호를 당긴다」로 고친다. 그 주석의 나머지 줄은 그대로
2. 새 `ch-3` 페이지 지도 칸(`<section id="ch-3" class="layer">`)을 2장 칸 바로 뒤에 더한다. 화면은 넷이다
   - 들어가기(`slide narrow`, 2장 들어가기와 같은 꼴): `layer-no` 「3장 / 장 수 · 페이지 지도」 · 장 제목 · 답하는 지도 칸 · 앞 장을 잇는 한 줄 · 문제 · 12살 단락(학습용만) · 「모든 페이지가 부르는 API: 이름」 한 줄(`<p class="hint">`, 없으면 지움)
   - 페이지 흐름 그림(`slide wide`, `data-title="3장 · 페이지 흐름 그림"`): 멈춘 그림(`data-steps` 없음). `<figure class="fig" id="fig-pages">` 안 `.bigmap` 두 칸. 왼쪽 `.pages`(페이지 · 묶음 상자 격자. 상자 `.pnode`, 묶음 상자 `.pnode.pgroup` 안에 페이지 이름 목록 `.pnode-list`), 오른쪽 이동 표 `table.links`(머리: 보내는 페이지 · 받는 페이지 · 증거. 설정에만 있는 행은 있는 `claim` class를 쓴다). 그림 아래 `.below`에 「뺀 페이지: 이름」 한 줄
   - 묶음 2단 화면(`slide`, `data-title="3장 · 페이지 묶음 1"`, 묶음 수만큼 되풀이한다는 채움 주석): `.two`의 `.l`에 묶음 그림 카드 하나(왼쪽 그림 고르는 표대로) · `.r`에 페이지 표 `table.links.ptable`(머리: 페이지 · 다루는 기능 · 이어지는 곳 · 불러 쓰는 코드 · 연관 페이지) · 표 아래 `.hint` 줄 자리(「이 묶음은 모두 같은 API: 이름」 · 「기능은 폴더 이름으로 한 추정」, 해당 없으면 지움). 채움 주석에 정해진 빈칸 글 셋(「코드에서 이동 못 찾음」 · 「같은 API를 부르는 페이지 없음」 · 「API 호출 못 찾음」)과 연관 페이지 칸 꼴(「페이지 · API 이름 · `파일:줄`」)을 적는다
   - 결정 카드(포트폴리오용만, 2장 결정 카드와 같은 꼴) · 장 마지막 화면 안 맨 아래 `.ch-foot`(출처 · `↑ 전체 지도`)
3. 전체 지도 화면(`#map`)에 페이지 지도 칸을 더한다
   - 장 흐름 그림 `.mapfig`: 2장 `.mnode` 뒤에 `.mlink` + `.mnode`(`badge` 3 · `node-k` 「페이지 지도」)를 넣고, What · How `.mnode`의 badge 번호와 `href`를 4 · 5로 밀린 칸에 맞춘다. 그림 제목을 「Why → 큰 그림 → 페이지 지도 → What → How」로, 채움 주석에 「앱 화면이 없으면 페이지 지도 칸을 지운다」를 더한다
   - 지도 행 `ol.map`: 2장 행 뒤에 `<li><span class="map-q">…</span> <a href="#ch-3">3장 · 페이지 지도</a></li>`, What · How 행 번호 · 링크를 4 · 5로
   - 한 줄 이야기 `.story .flow`: 2 · 큰 그림 뒤에 화살표 + 「3 · 페이지 지도」 노드, 뒤 번호를 밀기
   - 장 카드 `.chap-grid`: 2장 카드 뒤에 「3장 · 페이지 지도」 카드(`href="#ch-3"`), 뒤 카드 번호 · 링크를 밀기
4. 페이지 지도 칸은 덩어리째 지울 수 있게 둔다(지휘 2026-12-07: rqm 트랙이 틀을 복사할 때 페이지 지도 칸을 지운다). 칸 하나 = 감싸는 요소 하나다
   - 페이지 지도 장은 `<section id="ch-3" class="layer">` 하나 안에 모두 있다. 그 장의 화면 · 표 · 결정 카드를 section 밖에 두지 않는다
   - 전체 지도의 네 자리도 각각 요소 하나로 지워지게 둔다: 장 흐름 그림은 `.mlink` + `.mnode`를 감싼 요소 하나가 아니므로 둘을 연달아 두고 바로 앞에 `<!-- 페이지 지도 칸: 앱 화면이 없으면 이 줄부터 다음 .mnode 까지 지운다 -->` 주석을 단다. 지도 행 `<li>` 하나 · 장 카드 `<a class="chap">` 하나 · 한 줄 이야기는 화살표 `<svg>` + `.node` 둘이라 장 흐름 그림과 같은 주석을 단다
   - CSS(`.pages` 등)는 남겨도 된다(쓰지 않는 규칙은 화면에 영향이 없다)
5. 끝 회수 화면 `#recall`은 고치지 않는다(지도 질문마다 한 줄이라 장 수만큼 채운다)
6. CSS: 튜토리얼 `<style>` 안 「2단 · 큰 지도 …」 묶음 뒤에 「페이지 지도」 묶음을 더한다
   - `.pages`: 상자 격자(`display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap`)
   - `.pnode`: `.tnode`와 같은 결(배경 · 테두리 · 둥근 모서리 · 고정폭 글꼴), 경로 글씨는 `.pnode b`
   - `.pnode.pgroup`: 점선 테두리 · `.pnode-list`(작은 글씨 목록)
   - `.ptable`: `.links`를 그대로 쓰고 첫 칸 굵게 · 연관 페이지 칸 `code` 줄바꿈 허용
   - 폰 폭(`@media (max-width: 860px)`): `.pages`가 한 열(`grid-template-columns: minmax(0, 1fr)`). `.bigmap` · `.two`는 이미 한 단이 된다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 장 칸 다섯: `grep -cE '<section id="ch-[1-5]" class="layer">'` 가 5 · `grep -c '<section id="ch-3" class="layer">'` 가 1이고 그 칸 `layer-no`에 「페이지 지도」
- 페이지 지도 부품: `grep -c 'id="fig-pages"'` 1 · `grep -c 'class="pages"'` ≥ 1 · `grep -c 'pnode'` ≥ 2 · `grep -c 'ptable'` ≥ 2(CSS + 표) · fig-pages 그림에 `data-steps` 0
- 전체 지도: `grep -c 'href="#ch-3">3장 · 페이지 지도'` 1 · `grep -c 'href="#ch-5"'` 가 3(장 흐름 그림 · 지도 행 · 장 카드)
- 정해진 빈칸 글: `코드에서 이동 못 찾음` · `같은 API를 부르는 페이지 없음` · `API 호출 못 찾음` 각 ≥ 1
- 있는 부품 그대로(AC-9): 시작 sha 틀과 지금 틀에서 `grep -oE 'class="[^"]+"'`의 class 이름 집합을 견주면 지운 이름이 0개다. 지금 틀에만 있는 이름은 `pages` · `pnode` · `pgroup` · `pnode-list` · `ptable`뿐이다. id는 장 번호 `ch-N` · `fig-ch-N` 밀림과 새 `fig-pages`만 다르다
- 색 값 · 외부 주소 · 스크립트: 더한 줄(`git diff <시작 sha> | grep '^+'`)에 `#[0-9a-fA-F]{3,6}\b` · `rgb(` · `http` · `<script` 가 0
- 태그 짝: `<section` 수 = `</section>` 수 · `<div` 수 = `</div>` 수
- 덩어리: 새 `ch-3` section 하나를 지우면(시작 태그부터 짝 닫는 태그까지) 「페이지 지도」 글자가 그 section 밖에는 전체 지도 네 자리와 앞 주석 · CSS에만 남는다. 「페이지 지도 칸:」 주석이 ≥ 2
- 범위: `git diff --name-only <step 3 시작 sha>` 가 틀 하나뿐
- tdd: false 이유: HTML 틀이고 「필요한 테스트」에 드는 동작이 없다. 화면은 step 4 브라우저에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/pgf-2026-12-07/ARCHITECTURE.md` 「코드 지도」 틀 줄 · 「불변 규칙」(부품 이름 그대로 · 장 순서). 화면 순서가 설계서 「10. 상세 설계」와 같은지.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/pgf/index.json`의 step 3에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 있는 class 이름을 바꾸거나 지워야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다(지휘에 먼저 보고할 일). `learn-look.md` · 학습용 틀 · 스킬 글을 고쳐야 하면 멈춘다.
