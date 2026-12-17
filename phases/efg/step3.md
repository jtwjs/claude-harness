# Step 3: skill-text

## 읽어야 할 파일

- CLAUDE.md, `docs/efg-2026-12-10/PRD.md`(AC-9 · 결정 절) · `ARCHITECTURE.md`(코드 지도 · ADR 문턱을 못 넘은 결정) · `ADR.md`(ADR-054) · `DESIGN-DOC.md` 「4. 고른 안과 버린 안」 · 「8. 상황별 동작」 · 「10. 상세 설계」의 「규칙 글」 절
- 고칠 파일: `plugins/claude-harness/skills/explain/SKILL.md` · `references/learn-look.md` · `references/figure-kinds.md` · `references/area-map.md`
- 바뀐 틀(step 2 결과): `plugins/claude-harness/skills/explain/assets/learn-template.html` — 글이 가리키는 이름 · 장이 틀과 같아야 한다
- 검사(step 1 결과): `plugins/claude-harness/skills/explain/scripts/learn_check.py` 독스트링
- 쓰는 법: 레포 `CLAUDE.md` · 이 스킬의 지금 말투(한 문장 한 사실, 조건 앞, 강조 단어 대신 평이한 문장). 하네스 레포 파일을 가리킬 때는 「하네스 레포」를 붙인다

## 의도

- 채우는 수용 조건: AC-9 — 에이전트가 틀을 채울 때 일곱 가지 규칙 · 세는 법 · 검사 부르기와 실패 동작 · 새 그림 조각을 글에서 찾게 한다
- tdd: false — 바뀌는 것이 스킬 · 참고 글뿐이다. 레포 문서 검사 묶음(`@docs`)이 돌고, 글 내용은 검증 세션이 grep으로 본다

## 작업

1. `SKILL.md`: 「10. 상세 설계」 「규칙 글」 첫 줄대로 「틀과 층」 · 「칸 채우기」 · 「저장과 결과 줄」 · 재시도 상한 · 기본값을 고친다. 세는 법 · 실패 동작은 하네스 레포 ADR-054 결정 2 · 3을 가리키고(플러그인 글에서 ADR 번호 앞에는 늘 「하네스 레포」) 값을 다시 풀어 쓰지 않는다(400자 숫자 하나는 쓴다). 면접 칸 줄에 「면접용 설명」 · 「예상 반론 · 단점」 두 장을 쓴다. 큰 그림 장 줄을 비유 그림 · 핵심 · 배역표 · 목적지 네 장으로 고친다. 「12살 비유」 줄의 꼴 셋 중 「괄호에 실제 이름」을 「이름표(`.fg-tag`)에 실제 이름」으로 바꾼다.
2. `learn-look.md`: 색 표에 `--cast-1~4`(값과 쓰는 곳), 부품 표에 새 부품(배역표 · `.who` · `slide-claim` · `.lb` · 비유 · 격자 칸 · 띠 · 두 축 · `map-like`), data 속성 표에 `data-cast` · `data-callback`, 도착 표 열을 「증상 → 더하는 것 → 새 대가 → ~같다」로. SVG `g[data-on]`에도 단계 엔진이 먹는다는 줄 하나.
3. `figure-kinds.md`: 종류 표에 `analogy` · `grid` · `stack` · `axes`(셈에 든다), 종류마다 「언제 쓰나 · 쓰지 않을 때 · 조각」 꼴로 넷. 띠는 칸 `--w` 합이 100이어야 하고 숫자에 출처가 없으면 그림 제목에 「예시 숫자」. 「콜백」 절(복사 · id 바꿈 · `data-callback` · 배치 그대로 · 바뀐 상자만 단계). 조각의 클래스 · 속성은 바뀐 틀 첫 `<style>`에 있는 것만 쓴다.
4. `area-map.md` 「HTML 꼴」: `<span class="map-like">~같다: …</span>` 한 줄과 「explain 학습용만 둔다. 튜토리얼 · request-map은 두지 않는다」. 기존 규칙 줄 · 꼴은 바꾸지 않는다.
5. 끝나면 끝 메시지에 고친 파일과 파일마다 바뀐 줄 수(`git diff --numstat`)를 쓴다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 3 시작 sha>` 통과 — 검증 세션이 판정한다(`tests_unchanged.py` · `tests_pass.py`)
- 검증 세션 grep(AC-9): SKILL에 `learn_check.py` · 「학습용 검사 남음」 · `ADR-054` · `data-callback` · `fig-anchor` · 「예상 반론 · 단점」 · 400 · `data-cast` · `map-like` 각 1 이상, 「괄호에 실제 이름」 0 · learn-look에 `--cast-1` · `data-callback` · `~같다` 각 1 이상 · figure-kinds에 `data-kind="analogy"` · `"grid"` · `"stack"` · `"axes"` 조각 각 1 · area-map에 `map-like`와 「explain 학습용만」 각 1
- 조각 대조: figure-kinds의 새 조각 클래스가 모두 바뀐 틀 첫 `<style>`에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령 · grep과 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. 「8. 상황별 동작」 행마다 글 자리가 있는지 대조한다.
3. 결과는 검증 세션이 `phases/efg/index.json` step 3에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- tutorial · request-map 글은 고치지 않는다. 고쳐야 한다고 보면 멈추고 이유를 검증 세션에 보낸다. 틀 · 검사 스크립트도 고치지 않는다.
