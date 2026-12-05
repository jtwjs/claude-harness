# Step 5: review-fix-mobile-arrive

## 읽어야 할 파일

- CLAUDE.md, docs/lrn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- plugins/claude-harness/skills/explain/references/learn-look.md 「한 장씩 넘기기」 화면 조건 · 「지도 칸과 체크포인트」 도착 표
- plugins/claude-harness/skills/explain/assets/learn-template.html (도착 표 `table.arrive` · `.arrive-wrap` CSS, `@media (max-width: 860px)` 블록)

## 의도

- 채우는 수용 조건: AC-7(폰 폭 390px에서 읽힌다) · AC-10(전체 보기에서 Ctrl+F로 찾는다) — 리뷰 1회차 code-reviewer 🟡 셋(검증 세션이 다시 돌려 확인함)과 실제 환경 step 발견 하나를 한 step으로 고친다. 실제 환경 step에서 폰 폭 도착 표가 상자 안 가로 밀기라 「새 대가」 열이 처음에 안 보였다. 사용자가 「폰에서 표를 줄마다 세로 카드로」를 골랐다(2026-12-06, AI 추천 수용, 지휘 전달)

## 작업

- 바꿀 파일: `assets/learn-template.html`의 CSS(필요하면 `learn-look.md` 「한 장씩 넘기기」 화면 조건에 한 줄)
- 폰 폭(`@media (max-width: 860px)`)에서 `table.arrive`를 줄마다 세로 카드로 보인다
  - 한 줄(`tr[data-row]`)이 카드 하나다. 카드 머리는 층 이름(`th`)이다
  - 칸마다 열 이름(증상 · 더하는 것 · 새 대가)이 칸 앞에 보인다. 열 이름은 CSS로 붙인다(예: `td:nth-of-type(n)::before { content: "증상" }`). 틀 JS는 바꾸지 않는다
  - 머리 줄(`thead`)은 폰 폭에서 숨긴다
  - 채워지지 않은 칸은 지금처럼 `.blank`(?)가 보이고, 체크포인트 뒤 채워진 줄(`filled`)은 데스크톱과 같은 색으로 보인다
  - 폰 폭에서 도착 표 안 가로 밀기가 없다(상자 밖으로 나가는 요소 0)
- 데스크톱(861px 이상) 도착 표 모양은 바꾸지 않는다
- 체크포인트가 도착 표 사본을 그 장에 붙이는 곳이 있으면 그 사본도 같은 규칙을 받는다
- 🟡 전체 보기 · 인쇄에서 단계 숨김을 되돌린다(리뷰 1회차, 확인함: 전체 보기에서 `.cap li` 14개 중 10개가 `display:none`, 단계 2 뒤 글을 `window.find`가 못 찾음. `@media print`에 단계 되돌림 규칙 없음)
  - `html.deck-all` 아래와 `@media print` 안에서 `.is-off`(보임) · `.cap > li.is-off`(보임) · `.alt.is-off`(보임)를 되돌리는 CSS를 둔다. 그림은 모든 단계가 한꺼번에 보이는 꼴이 된다(JS 꺼진 보기와 같은 꼴)
  - 같은 자리에서 `.grow:not(.is-new)` 흐림도 끈다(펼친 보기에서 다 같은 밝기)
  - JS는 바꾸지 않아도 된다. 바꾸면 이유를 끝 메시지에 쓴다
- 🟡 learn-look.md에 필수 뼈대를 적는다(리뷰 1회차: 정본에 없어서, 튜토리얼이 `.slide`만 두면 `html, body`가 `overflow:hidden`인데 `main.stage`가 없어 긴 장을 스크롤하지 못한다)
  - 「한 장씩 넘기기」 절에 뼈대 꼴(`.deck > aside.rail + main.stage + nav.deck-ctrl`(안에 `.prev` · `.pos` · `.pbar > span` · `.all` · `.next`))을 코드 블록으로 적고, 넷이 다 있어야 한 장씩 넘기기가 맞게 돈다고 쓴다
  - 「지도 칸과 체크포인트」의 「`aside.rail`은 틀 JS가 만든다」를 「문서에 빈 `aside.rail`을 두면 틀 JS가 채운다」로 맞춘다
  - 「그림 카드」의 「점은 JS가 만든다」를 「`.fig-ctrl`은 빈 상자로 두면 JS가 이전 · 점 · n / N · 다음을 만든다」로 맞춘다
  - `data-on` 등 범위 꼴에 공백을 쓰지 않는다고 한 줄
- 🟢(같이 고친다, 작다)
  - 체크포인트가 누를 때 다른 줄의 `.just`(방금 채움 표시)를 지운다. 방금 채운 줄 하나만 강조된다
  - 틀 `:root`의 `--code-muted` · `--rail-bg`를 learn-look.md 색 표에 더한다. 변수를 거치지 않는 색(`.below` 글자색 · `.xb path` 색)은 표의 변수나 새로 더한 변수로 바꾼다. 「새 색을 더하지 않는다」 주석과 표가 맞게 한다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 없음
- `verify."$step".test` 통과 — 검증 세션이 `bash hooks/test.sh --since <이 step 기준 sha>`로 판정한다
- `<script>` 안 `node --check` 통과
- 검증 세션이 채운 예시 HTML에서 전체 보기를 켜고 `.cap li` 숨김 0 · 단계 마지막 글 `window.find` 참을 본다
- 검증 세션이 390 폭 실제 화면으로 도착 표 장을 다시 찍어 「새 대가」 열이 보이고 넘침 요소 0을 본다
- tdd false 이유: CSS 모양 수정이라 「필요한 테스트」 (가)~(바)에 들지 않는다(트랙 결정)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lrn-2026-12-06/ARCHITECTURE.md` 불변 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lrn/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 그림 카드 1단계 빈자리는 고치지 않는다(사용자가 그대로 두기로 골랐다)
