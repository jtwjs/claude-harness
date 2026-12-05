# Step 1: area-map

## 읽어야 할 파일

- CLAUDE.md, docs/exp-2026-12-06/PRD.md, docs/exp-2026-12-06/ARCHITECTURE.md, docs/exp-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」
- plugins/claude-harness/skills/explain/SKILL.md 「학습용」 절(특히 「틀과 층」)
- plugins/claude-harness/skills/explain/assets/learn-template.html(머리 `header` · 층 `section` 셋 · `<style>`)
- 글 꼴을 따를 예: plugins/claude-harness/skills/sdd/references/design.md (스킬 안 `references/` 파일 꼴. 읽기만, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-6 — 첫 화면 영역 지도와 층 끝 돌아가기 링크, 지도 규칙 한 곳. 틀 JS는 그대로

## 작업

1. 새 파일 `plugins/claude-harness/skills/explain/references/area-map.md`를 쓴다. 영역 지도 규칙 한 곳이다. 다른 스킬도 이 파일만 가리켜 쓸 수 있게, explain 층 이름 대신 「답하는 자리」라는 말로 쓴다. 담을 것:
   - 범위 한 줄: 설명 결과물의 첫 화면 지도 규칙. 지금 쓰는 곳은 explain 학습용이다
   - 다룰 것을 영역 3~5개로 나눈다. 5개를 넘으면 가까운 영역을 합친다. 모자라면 쪼갠다
   - 영역마다 질문 하나를 쓴다. 그 영역을 읽고 나면 답할 수 있는 질문이고, 용어보다 상황으로 묻는다. 답하는 자리의 본문이 실제로 답하지 않는 질문은 쓰지 않는다
   - 영역마다 답하는 자리 하나로 가는 링크를 단다
   - 행마다 사람이 누르는 체크 칸(`<input type="checkbox">`)을 둔다. 저장하지 않는다(다시 열면 지워진다)
   - 답하는 자리마다 끝에 「지도로 돌아가기」 링크(`href="#map"`)를 둔다
   - HTML 꼴 한 벌: `<section id="map">` 안 `<ol class="map">`, 행마다 `<li><label><input type="checkbox"> <span class="map-q">질문</span></label> <a href="#자리-id">자리 이름</a></li>`
   - 기본값: 영역 나누기가 애매하면 3개
2. `SKILL.md` 「틀과 층」 번호 목록에 줄을 더한다(기존 줄 1~4의 뜻은 바꾸지 않는다):
   - 첫 화면은 영역 지도다. 규칙은 `${CLAUDE_PLUGIN_ROOT}/skills/explain/references/area-map.md`를 읽고 따른다. 여기 다시 쓰지 않는다
   - 학습용에서 답하는 자리는 층이다. 영역마다 답하는 층 하나, 층마다 영역 1개 이상이라 영역은 3~5개다. 대상이 개념 하나여도 같다
   - 2번 줄의 「문항 · 단계 요소를 더하거나 빼는 일은 된다」에 지도 행을 더한다
3. `assets/learn-template.html`:
   - 머리의 목차 `<nav>…</nav>`를 지운다
   - `</header>` 바로 뒤에 `<section id="map">`을 둔다: `<h2>지도</h2>`, 안내 한 줄(층을 읽을 때마다 돌아와 답한 영역에 체크), 위 HTML 꼴의 `ol.map`에 행 셋(채움 주석: 질문 · 답하는 층 링크 `#concept` / `#principle` / `#application`), 그 아래 「끝까지 읽은 뒤: 출처 · 결과 줄」 링크 한 줄(`#sources` · `#result`). 행 수는 3~5로 더하거나 뺄 수 있다는 채움 주석을 단다
   - 층 `section` 셋마다 면접 칸 `div` 뒤, `</section>` 앞에 `<p class="back"><a href="#map">지도로 돌아가기</a> · 이 층에서 답한 영역에 체크하세요</p>`를 둔다
   - `<style>`에 `.map`(목록 · 체크 칸 행 간격) · `.map-q` · `.back` 모양을 더한다
   - 새 칸 id는 `map` 하나다. 층 · 칸의 순서와 id는 그대로 둔다
- 지키는 규칙: 틀 `<script>`부터 `</script>`까지는 한 글자도 바꾸지 않는다(PRD 비기능). 학습용이 아닌 절(대화 · 문서로 · 노션으로 · 학습 카드 재료)은 고치지 않는다
- 이 step은 흐름 · 칸 넷(장면 · 고르는 표 · 반론 · 단점 · 오답 끌림)을 넣지 않는다. step 2 몫이다

## Acceptance Criteria

- 타입 검사 · 빌드: 이 레포 `verify`에 없음
- `verify.$step.test` 통과(`bash hooks/test.sh --since {since}`) — 검증 세션이 판정한다
- 틀 JS 그대로: `diff <(git show c3d4fd7:plugins/claude-harness/skills/explain/assets/learn-template.html | sed -n '/<script>/,/<\/script>/p') <(sed -n '/<script>/,/<\/script>/p' plugins/claude-harness/skills/explain/assets/learn-template.html)` 출력이 비고 종료 0
- 지도 규칙 한 곳: `grep -c 'references/area-map.md' plugins/claude-harness/skills/explain/SKILL.md`가 1 이상
- tdd: false 이유: 바뀌는 것은 스킬 글과 틀의 정적 HTML · CSS이고, 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(설계서 트랙 결정 no-new-test). 동작은 step 3 실제 환경에서 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/exp-2026-12-06/ARCHITECTURE.md` 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/exp/index.json`의 step 1에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `plugins/claude-harness/skills/explain/**` 밖을 고쳐야 하면 고치지 않고 검증 세션에 이유를 보내고 멈춘다(특히 README · `skills/sdd/**` · `plugins/claude-harness/docs/**`).
