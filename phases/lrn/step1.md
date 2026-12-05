# Step 1: learn-look-doc

## 읽어야 할 파일

- CLAUDE.md, docs/lrn-2026-12-06/{PRD,ARCHITECTURE,ADR}.md
- docs/lrn-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 · 「튜토리얼이 따라갈 것」 · 「8. 상황별 동작」
- plugins/claude-harness/skills/explain/references/area-map.md (references 글의 꼴 · 지도 HTML 꼴. 이 파일은 고치지 않는다)
- plugins/claude-harness/skills/explain/assets/learn-template.html (지금 틀. 이 step에서는 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-8 — `SKILL.md`가 가리킬 그림 부품 쓰는 법 정본을 먼저 만든다. 튜토리얼 트랙이 따를 한 곳이기도 하다(ADR-041 D2)

## 작업

- 새 파일 `plugins/claude-harness/skills/explain/references/learn-look.md`를 쓴다. 절은 넷, 이 순서와 이 제목이다: `## 색과 글꼴` · `## 그림 카드` · `## 한 장씩 넘기기` · `## 지도 칸과 체크포인트`
- 첫머리 두세 줄: 이 파일이 학습용 틀(`assets/learn-template.html`)의 모양 규칙 정본이고, 틀 `<style>` 첫 블록 · `<script>`가 구현이며, 둘이 다르면 이 파일이 맞다(ADR-041 D2). 다른 스킬(튜토리얼)도 이 파일을 따른다. explain 층 이름(개념 · 원리 · 응용)에 묶이지 않는 말로 쓴다
- `## 색과 글꼴`: CSS 변수 이름 · 값 · 쓰는 곳을 표로 쓴다. 값은 아래 그대로다

  | 변수 | 값 | 쓰는 곳 |
  |---|---|---|
  | `--page` | `#0e1116` | 바탕 |
  | `--surface` | `#171b22` | 그림 카드 · 장 면 |
  | `--surface-2` | `#1f242d` | 카드 안 상자 · 표 머리 |
  | `--line` | `#2d3440` | 선 · 테두리 |
  | `--text` | `#e9ebf0` | 글자 |
  | `--muted` | `#9aa3b2` | 흐린 글자 · 단계 글 번호 |
  | `--accent` | `#f2b544` | 강조 · 지금 줄 · 새 상자 테두리 · 「지금」 표시 |
  | `--on-accent` | `#1a1406` | 강조색 위 글자 |
  | `--ok` | `#4ade80` | 맞음 · 체크 |
  | `--bad` | `#f87171` | 고장 · 빨간 X · 틀림 |
  | `--code-bg` | `#0a0d12` | 코드 패널 바탕 |
  | `--code-hl` | `rgba(242,181,68,.15)` | 코드 지금 줄 바탕 |

  글꼴 묶음 두 변수: `--sans: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Pretendard", "Noto Sans KR", "Segoe UI", sans-serif` · `--mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace`. 글꼴 파일을 싣지 않는다(외부 요청 0). 색만으로 맞음 · 고장을 가르지 않고 ✓ · ✗ 글자를 같이 둔다
- `## 그림 카드`: 카드 꼴과 부품, data 속성 뜻을 쓴다
  - 카드 꼴: `figure.fig[data-steps=N]` 안에 `figcaption.fig-title`(「<b>이름</b> · 하는 일」) · `.dash .meter`(계기판) · `.fig-body`(그림) · `ol.cap > li[data-on]`(단계 글) · `.fig-ctrl`(이전 · 점 · `n / N` · 다음, 점은 JS가 만든다). 단계가 하나면 `data-steps`를 빼고 `.fig-ctrl`도 뺀다
  - 부품 표(클래스 · 무엇 · 언제 쓰나): 흐름 상자 `.flow > .node`(+ 화살표 `.arr`) · 지도 그림 `.mapfig > .mnode`(+ `.badge`, 잇는 선 `.mlink`) · 표 줄 `.mdt > .mdt-row`(열은 `--tpl` 격자, 칸 `.c`, 칸 번호 `.idx`) · 코드 패널 `.code > .ln[data-n]`(줄 글은 `.t`) · 계기판 `.meter` · 빨간 X `.xb`(인라인 SVG) · 확대 창 `.zoom` · 단계 글 `.cap`
  - data 속성 표: `data-steps`(카드 단계 수) · `data-on`(그 단계에 보임. 범위 꼴 `3` · `2-4` · `4-` · `1,3`) · `data-hl`(그 단계에 켬, 코드 지금 줄) · `data-strike`(그 단계에 취소선, 닿지 않는 코드 줄) · `data-bad`(그 단계에 고장 표시) · `data-vals`(`a|b|c`, 단계마다 계기판 값)
  - 붙는 클래스: 보이지 않을 단계는 `is-off`(자리는 남는다), 그 단계에 처음 보이는 것은 `is-new`(새 상자만 밝다. `.grow`가 붙은 상자는 `is-new`가 아니면 흐려진다), `data-hl` → `is-hl`, `data-strike` → `is-strike`, `data-bad` → `is-bad`. 같은 자리를 다른 것으로 바꿔 보일 때는 `.alt`를 붙인다(`is-off`면 자리도 비운다)
  - 고장 단계 꼴: 그림에 빨간 X(`.xb[data-bad]`) + 확대 창(`.zoom[data-on]`), 코드 패널의 닿지 않는 줄에 `data-strike`
  - 작은 예 하나(흐름 상자 셋이 단계마다 하나씩 보이는 카드)를 HTML 코드 블록으로 둔다
  - 단계 엔진은 카드가 보일 때 단계 1로 맞추고, 단계가 바뀌면 문서에 `lrn:step` 이벤트를 보낸다
- `## 한 장씩 넘기기`: 장 규칙과 키 동작을 쓴다
  - 장은 `.slide`다. 칸(id가 있는 상자) 안에 장을 하나 이상 둔다. 한 장에 그림 카드 하나 또는 글 한 덩어리를 둔다. 장 제목은 `data-title`(없으면 장 안 첫 제목)
  - CSS 기본은 모든 장이 한 줄기다. 틀 JS가 `html.deck-on`을 켜야 한 장씩 보인다. 그래서 JS가 꺼진 보기 · 인쇄는 한 줄기다. `.slide`가 하나도 없으면 JS는 켜지 않는다
  - 키 표: 다음 단추 · → · PageDown · Space = 지금 장에 덜 자란 그림 카드가 있으면 한 단계 키우고, 다 자랐으면 다음 장 / 이전 단추 · ← · PageUp = 거꾸로(앞 장으로 가면 그 장 그림은 다 자란 채로) / Home · End = 첫 장 · 끝 장. 입력 칸 · 단추에 초점이 있으면 Space는 넘기지 않는다
  - 넘기기 막대(`nav.deck-ctrl`): 이전 · 장 위치(`n / N` + 장 제목) · 진행 막대 · 전체 보기 · 다음
  - 전체 보기: `html.deck-all`이면 모든 장을 한 줄기로 펼친다. 장 넘기기 키는 쉬고, 그림 카드 안 이전 · 다음 단추가 보인다. 다시 누르면 보던 장으로 돌아간다. 찾기(Ctrl+F) · 훑어보기는 여기서 한다
  - 안쪽 링크(`a[href^="#"]`): 대상이 든 장으로 간다. 퀴즈가 든 장에서 갔으면 「퀴즈로 돌아가기」 단추를 띄운다. 대상이 없으면 짧은 알림을 띄운다. 처음 열 때 주소에 `#id`가 있으면 그 장으로 연다
  - 폰 폭(860px 이하): 왼쪽 지도 칸이 위 띠(번호 · ✓)로 바뀐다. 코드 패널과 그림이 위아래로 선다. 가로 넘침이 없다
  - 움직임 줄이기 설정이면 전환 · 애니메이션이 없다
  - 장이 바뀌면 장 제목을 `aria-live` 자리에 알린다
- `## 지도 칸과 체크포인트`
  - 왼쪽 지도 칸(`aside.rail`)은 틀 JS가 만든다. `#map ol.map > li`(꼴은 `references/area-map.md`)마다 `.map-q` 글 · `a[href]` · 체크 칸을 읽어 한 행씩 둔다. 지도는 문서에 한 번만 쓴다
  - 행의 체크와 `#map` 체크 칸은 서로 맞춘다. 지금 장이 든 자리(행 `a[href]`의 대상)를 가리키는 행에 「지금」을 단다. 행을 누르면 그 자리의 첫 장으로 간다. 저장하지 않는다
  - 체크포인트: 답하는 자리(층 · 장 묶음) 끝 장에 `button.cp-btn`을 둔다. 누르면 그 단추가 든 자리 id를 가리키는 지도 행을 체크하고, 도착 표(`table.arrive`)의 `tr[data-row=<자리 id>]`를 채운다(`filled`)
  - 도착 표: 「증상 → 더하는 것 → 새 대가」 열. 처음에는 빈칸(`.blank`)이고 체크포인트마다 한 줄 채워진다
  - 없으면 건너뛴다: `#map`이 없으면 지도 칸에 제목 · 장 위치만, `table.arrive`가 없으면 채우기만, 퀴즈(`.q[data-n]`) · 결과 줄(`#result-line`)이 없으면 그 기능만 건너뛴다. 오류를 내지 않는다(ADR-041 D4)
- 말투: 한 문장에 사실 하나, 조건을 앞에. 사람 이름 · 개인 경로를 쓰지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 없음(이 레포에 타입 검사 명령이 없다)
- `verify."$step".test` 통과 — 검증 세션이 `bash hooks/test.sh --since <이 step 기준 sha>`로 판정한다
- `test -f plugins/claude-harness/skills/explain/references/learn-look.md`
- `grep -c '^## ' plugins/claude-harness/skills/explain/references/learn-look.md` 가 4
- tdd false 이유: 새 글 파일 하나뿐이라 「필요한 테스트」 (가)~(바)에 드는 동작이 없다(트랙 결정, 설계서 「테스트 계획」)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lrn-2026-12-06/ARCHITECTURE.md`의 경계 규칙(튜토리얼은 이 파일만 따른다 · explain 층 이름에 묶이지 않는다).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lrn/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `references/area-map.md`를 고쳐야 할 것 같으면 고치지 않고 blocked로 알린다(튜토리얼 트랙 몫)
