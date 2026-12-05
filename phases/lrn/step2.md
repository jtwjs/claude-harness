# Step 2: learn-template-deck

## 읽어야 할 파일

- CLAUDE.md, docs/lrn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- docs/lrn-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」(틀 뼈대 · 그림 카드 꼴 · 틀 JS 표) · 「11. 공통 관심사」 · 「8. 상황별 동작」
- plugins/claude-harness/skills/explain/references/learn-look.md (step 1이 만든 모양 규칙 정본. 틀은 이 파일의 구현이다)
- plugins/claude-harness/skills/explain/references/area-map.md (지도 HTML 꼴. 고치지 않는다)
- plugins/claude-harness/skills/explain/assets/learn-template.html (지금 틀. 이 step이 다시 짠다)
- plugins/claude-harness/skills/explain/SKILL.md 「학습용」 절 (채우는 AI가 틀을 어떻게 쓰나. 이 step에서는 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-4 · AC-5 · AC-6 · AC-7 · AC-9 · AC-10 · AC-11 — 틀이 장 구조 · 그림 부품 · 틀 JS를 갖춰야 결과 HTML이 이 동작을 낸다(ADR-041 D1 · D3 · D4)

## 작업

- 바꿀 파일: `plugins/claude-harness/skills/explain/assets/learn-template.html` 하나. 파일 하나로 자기완결(외부 요청 0 · 외부 글꼴 · 라이브러리 없음)
- 지켜야 할 것(바꾸면 안 된다, ADR-041 D3 · 설계서 cell-ids-keep)
  - id: `map` · `concept` · `concept-explain` · `concept-figure` · `concept-quiz` · `concept-interview` · `principle` · `principle-explain` · `principle-figure` · `principle-quiz` · `principle-interview` · `application` · `application-explain` · `application-figure` · `application-quiz` · `application-interview` · `sources` · `result` · `result-line` · `result-copy` · `result-status`. 순서도 그대로
  - 문항 꼴: `.q[data-n][data-layer][data-answer]`, 보기 `.opts button[data-opt]`, 해설 `.feedback` 안 `[data-for]`
  - 결과 줄 꼴: `explain 학습용 결과 · <파일 이름> · <맞힌 수>/<전체> · 틀림 <번호(층)> …` 또는 `… · 틀림 없음`. 파일 이름은 `body[data-file]`, 없으면 주소의 파일 이름
  - 지도 꼴: `#map` 안 `ol.map > li`(`area-map.md` 꼴 그대로). 층 끝 「지도로 돌아가기」 줄(`p.back`)도 그대로 둔다
  - `<!-- 채움: ... -->` 자리 방식. 채우는 AI가 채울 자리는 이 주석으로 표시한다
- 뼈대: 설계서 「10. 상세 설계」의 틀 뼈대 그대로다
  - `.deck` 안에 `aside.rail`(빈 자리, 틀 JS가 채움) · `main.stage` · `nav.deck-ctrl`
  - `main.stage` 안 첫 장들: 머리 칸 안 `.slide`「표지」(제목 · 증상 그림 카드 · 약속 한 줄) → `#map` 안 `.slide`「전체 지도」(지도 그림 `.mapfig` + `ol.map`) → `#map` 안 `.slide`「도착 표」(`table.arrive`, `tr[data-row="concept"]` · `"principle"` · `"application"` 셋, 칸은 `.blank`)
  - 층마다 칸 넷 안에 `.slide`: 설명 칸(질문 · 고장 장면 · 쉬운 말) · 그림 칸(그림 카드 하나에 장 하나, 카드 사이 글은 같은 장) · 퀴즈 칸 · 면접 칸(면접 · 반론과 답 · 단점 한 문장 · `p.back` · `button.cp-btn`)
  - 응용 층 끝에 증상 회수 자리(표지 증상 그림을 다시 가리킴)
  - `#sources` · `#result` 안에도 `.slide`
- 그림 카드 예시: 채우는 AI가 복사할 꼴로, 부품마다 한 번은 나오게 둔다. 이름 · 글은 `<!-- 채움 -->` 자리로 둔다
  - 표지: 흐름 상자(`.flow > .node`) 증상 카드, 고장 단계에 `.xb[data-bad]` · `.zoom[data-on]`
  - 개념 층 그림 칸: 흐름 상자 카드(단계 2~3)
  - 원리 층 그림 칸: 코드 패널(`.code > .ln[data-n][data-hl][data-strike]`) + 표 줄(`.mdt > .mdt-row[data-on]`, `.idx`) + 계기판(`.meter` 안 `[data-vals]`)이 한 카드에 있고 단계마다 자라는 카드(단계 4 안팎, 마지막이 고장 단계: 빨간 X · 확대 창 · 취소선)
  - 응용 층 그림 칸: 같은 입력을 두 방법으로 되감는 카드(`.alt`로 바꿔 보이기) + 「언제 무엇을 고르나」 표
  - 카드 꼴 · 속성 뜻은 `learn-look.md` 「그림 카드」 그대로
- CSS
  - `<style>` 첫 블록은 `:root` 변수(`learn-look.md` 「색과 글꼴」 표의 이름 · 값 그대로)
  - 기본은 모든 장이 한 줄기. `html.deck-on`이면 지금 장(`.slide.active`)만 보이고 왼쪽 지도 칸(270px 안팎)이 늘 보인다. `html.deck-all`이면 다시 한 줄기(넘기기 막대는 남는다)
  - `@media print`는 한 줄기. `@media (max-width: 860px)`는 지도 칸을 위 띠로, 코드 패널과 그림을 위아래로. 폰 폭 390px에서 가로 넘침 0
  - `@media (prefers-reduced-motion: reduce)`면 전환 · 애니메이션 0
  - 퀴즈 보기 번호가 보인다(보기 앞 번호 글자). 「정답 N번」의 N과 같은 번호다
  - 칸 이름 대신 내용 제목이 보이게 한다(같은 회색 소제목 되풀이를 없앤다). 고장 장면 · 쉬운 말 상자에 이름표를 단다
- 틀 JS: `<script>` 하나. 설계서 「10. 상세 설계」 틀 JS 표의 기능 일곱(단계 엔진 · 장 넘기기 · 전체 보기 · 안쪽 링크 · 왼쪽 지도 칸 · 체크포인트 · 퀴즈와 결과 줄)
  - 기능마다 필요한 요소가 없으면 그 기능만 건너뛴다. 한 기능의 오류가 다른 기능을 멈추지 않게 기능마다 시작을 나눈다(예: 기능마다 `try` 하나). 퀴즈 · 결과 줄 · 지도 · 도착 표가 하나도 없는 문서에서도 콘솔 오류 0(ADR-041 D4)
  - 키 · 넘기기 규칙은 `learn-look.md` 「한 장씩 넘기기」 그대로. 다음은 지금 장의 덜 자란 `.fig`를 먼저 키우고, 다 자랐으면 다음 장
  - 문서 안 글은 `textContent`로만 옮긴다. 채움 글을 `innerHTML`로 다시 넣지 않는다. 외부 요청 · 저장(`localStorage` 등) 없음
  - 퀴즈 채점 · 해설 · 결과 줄 · 복사 단추 동작은 지금 틀 JS와 같다. 해설 안 그림 보기 링크(`a[href="#<그림 카드 id>"]`)를 누르면 그 장으로 가고 「퀴즈로 돌아가기」가 뜬다
  - `window.LRN`에 `setStep` · `go`(장 번호로 가기)를 열어 둔다(실제 환경 step이 화면을 찍을 때 쓴다)
- 참고: 검증 세션이 넘김 메시지로 시제품 파일 위치를 줄 수 있다. 시제품은 같은 동작을 예시 내용(관문 스크립트)으로 만든 것이다. 구조 · 동작만 참고하고, 예시 내용을 틀에 옮기지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 없음(이 레포에 타입 검사 명령이 없다)
- `verify."$step".test` 통과 — 검증 세션이 `bash hooks/test.sh --since <이 step 기준 sha>`로 판정한다
- id 보존: 위 id 21개마다 `grep -c 'id="<id>"' plugins/claude-harness/skills/explain/assets/learn-template.html` 가 1
- 외부 요청 0: `grep -c -E '(src|href)="https?:|@import|url\(https?:' plugins/claude-harness/skills/explain/assets/learn-template.html` 가 0
- 스크립트 구문: `<script>` 안을 뽑아 `node --check`가 통과(구현 세션도 돌려도 된다. 린트 · 구문 검사는 테스트가 아니다)
- tdd false 이유: 틀 HTML · CSS · 틀 JS의 동작은 「필요한 테스트」 (가)~(바)에 들지 않는다(트랙 결정). 동작 확인은 step 4 실제 환경 step이 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lrn-2026-12-06/ARCHITECTURE.md` 불변 규칙(id · 문항 꼴 · 결과 줄 꼴 · 지도 꼴 · 채우는 AI는 JS를 바꾸지 않음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lrn/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `learn-look.md`와 이 step 지시가 어긋나면 고치지 않고 blocked로 알린다. 시제품 파일을 레포에 넣지 않는다
