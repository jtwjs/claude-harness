# Step 3: template-text

## 읽어야 할 파일

- CLAUDE.md, docs/ana-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-059 결정 1 · 2 · 4 · 5 · 7. 조각 꼴은 DESIGN-DOC.md 「10. 상세 설계」)
- `plugins/claude-harness/skills/explain/assets/learn-template.html` (큰 그림 칸 `#fig-analogy` 장 · 개념 층 `#fig-concept-analogy` 장 · 원리 층 `#fig-principle-analogy` 장 · 지도 행 · 도착 표 · 비유 · 쉬운 말 조각 CSS · 좁은 폭 `.arrive td:nth-of-type(4)::before`)
- `plugins/claude-harness/skills/explain/assets/weekly-template.html` (그림 CSS 자리)
- `plugins/claude-harness/skills/explain/SKILL.md:79-135` · `references/figure-kinds.md` · `references/learn-look.md` · `references/area-map.md`
- `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json` · `docs/changes/0.71.1.md` (버전 · 바뀐 것 꼴)
- 테스트: `hooks/tests/explain-learn-check.sh` 끝의 학습용 틀 테스트 · `hooks/tests/explain-learn-shot.sh`(틀을 입력으로 쓴다) · `hooks/tests/explain-weekly.sh`(두 틀 `<script>` 같음)

## 의도

- 채우는 수용 조건: AC-11 — 학습용 틀이 세 자리 실물 그림 조각을 갖고 비유 · 쉬운 말 조각 자리를 갖지 않는다. AC-14의 전제 — 에이전트가 글만 읽고 새 규칙 학습용을 만들 수 있다

## 작업

- `learn-template.html`
  - 큰 그림 칸 둘째 장 `data-title="큰 그림 · 실물"`: 주장형 제목 · `#fig-trace`(`data-kind="trace"`, 3단계) 조각 · 핵심 한 줄 `p.core-line`. 개념 층 · 원리 층 그림 칸 첫 장은 `#fig-concept-trace` · `#fig-principle-trace` 조각(장 제목 「개념 · 실물」 · 「원리 · 실물」). 조각 꼴은 DESIGN-DOC 10이고 세 조각 모두 3단계(`data-steps="3"`, `.cap`에 `li[data-on="3"]`가 있다 — 렌더 점검 테스트가 큰 그림 조각의 이 단계 글을 길게 채운다)다. 틀의 영역 상자는 `data-zone=""`(빈 값)과 채움 주석으로 둔다(채우지 않은 틀은 검사 `trace` 갈래에 걸려야 한다). 채움 주석은 「왼쪽 코드(코드가 없는 대상은 한 줄에 동작 하나) · 오른쪽 실제 이름 영역 상자 · 값이 옮겨 가면 같은 글 조각을 두 상자에 다른 범위로」를 담는다
  - 비유 그림 조각 셋과 그 장은 틀에서 뺀다. 틀 안 실물 그림(콜백 제외)은 셋, 비유 그림은 0이다(렌더 점검 테스트가 이 수를 쓴다). 「비유는 선택 · 조각은 `figure-kinds.md` 「비유 그림」」 주석 한 줄을 개념 층 실물 장 뒤에 둔다
  - CSS: `.tr-zones` · `.tr-zone` · `.tr-zone-k` · `.tr-tok`(켜지면 새 상자 색, 배역 색 `data-cast` 받음, 좁은 폭에서 상자가 세로로 쌓임). `figure[data-why]`의 그림 제목 뒤 「비유를 둔 이유: 크기 감각 · 보이지 않는 성질 · 사용자 요청」(값 셋마다). `.kid-echo` · `.analogy` CSS 지움. 장면 · 다리 · 깨지는 곳 CSS는 남긴다
  - 지도 행 `span.map-like` 글 `장면: <!-- 채움 -->`, 도착 표 넷째 열 머리 「한 장면」, 좁은 폭 `::before` 글 「한 장면」, 안내 글 · 채움 주석의 「~같다」를 「한 장면」으로
  - 12살 단락 채움 주석에서 「비유 그림 단계 수만큼 조각낸다」를 지운다
  - `<script>`는 바꾸지 않는다
- `weekly-template.html`: `trace` CSS를 학습용과 같은 글자로 더한다. 다른 것은 바꾸지 않는다
- `figure-kinds.md`: 고르는 규칙(비유 필수 줄 → 세 자리 실물 그림 필수 · 실물 그림은 셈에 든다) · 종류 표에 `trace` · 「실물 단계 그림 (`trace`)」 절(언제 쓰나 · 조각 · 값 옮김 · 코드 없는 대상 · 렌더 뒤 점검: 코드 패널과 상자 겹침 · 값 조각이 상자 밖 · 단계 k의 켜진 줄과 움직인 값이 맞나) · 「비유 그림」 절(언제 쓰나 = ADR-059 결정 4의 기준 넷 · `data-why` 셋 · `data-for` · 쉬운 말 조각 줄 지움 · 단계 글은 비유 문장만 · 저장 전 자기 점검에 「실제 이름 상자로 다시 그려 봤나」 · 「깨지는 곳이 핵심 목록 어느 항목과 반대되나」)
- `learn-look.md`: 부품 표에 `trace` 줄 · `data-kind` 목록에 `trace` · 쉬운 말 조각 언급 지움
- `area-map.md`: 「~같다」 → 「한 장면」(`장면: <실제 이름 한 구절>`, 비유 없음 줄 지움, 칸은 비우지 않는다)
- `SKILL.md` 학습용 절: 칸 채우기의 12살 단락 줄(조각 · 비유 그림 첫 장 말 지움) · 「12살 비유」 줄 → 「실물 그림」 줄(세 자리 필수 · 꼴은 `figure-kinds.md`) + 「비유」 줄(선택 · 기준 넷 · 이유 셋 · 짝 · 학습용에만) · 큰 그림 칸 장 다섯(둘째 「큰 그림 · 실물」) · 「~같다」 줄 → 「한 장면」 · 그림 칸 줄(비유 셈 줄 · 실물 그림은 셈에 든다) · 저장 6(갈래 정본 줄에 `trace` · ADR-059) · 저장 7(찍는 대상 · 점검 목록 위치) · 기본값의 「~같다」 줄. 범위 · 보고 형식 · 재시도 상한 · 기본값 줄은 남긴다. 강조어 대신 평범한 문장. 하네스 레포 ADR을 가리킬 때 「하네스 레포」를 붙인다. ADR 값은 옮기지 않고 가리킨다
- 버전 0.71.1 → 0.72.0: `plugin.json` · `marketplace.json`의 플러그인 version 줄 · `.claude/harness.json`의 harness.version 줄. `docs/changes/0.72.0.md`를 `docs/changes/0.71.1.md` 꼴로(사람 이름 · 홈 경로 없음)

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다(`plugin.json`이 바뀌어 전체가 돈다)
- 엣지 5축:
  - 빈 값·경계: `learn_check_template_only_trace` (틀 그대로 → 종료 1, `trace:` · `title:` 줄만)
  - 비정상 입력: 해당 없음: 틀은 입력을 받지 않는다
  - 실패 경로: 해당 없음: 틀 글 · 규칙 글만 바뀐다
  - 상태 전이: `learn_template_trace_slots` (틀에 실물 그림 셋 · 비유 0 · `kid-echo` 0 · 「~같다」 0) · 기존 `explain-weekly.sh`의 두 틀 `<script>` 같음 테스트 · `explain-learn-shot.sh` 전부
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 검증 세션이 SKILL 학습용 절에 범위 · 보고 형식 · 재시도 상한 · 기본값 줄이 남았는지, ADR-059 결정 1~8이 글에 다 닿는지 대조한다. `grep -rn 'kid-echo\|~같다\|쉬운 말 조각' plugins/claude-harness/skills/explain/`이 비는지 본다(지운 것을 지웠다고 적는 줄은 예외).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ana/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/changes/`의 지난 파일)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 저장 폴더(학습 HTML이 쌓인 곳)의 파일을 열거나 고치지 않는다. `docs/glossary.md`는 검증 세션이 고친다.
