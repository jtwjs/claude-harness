# Step 4: weekly-template

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-058 결정 3 · 4 · 5) · 설계서 `docs/wrv-2026-12-14/DESIGN-DOC.md` 「10. 상세 설계」의 주간 HTML 뼈대
- `plugins/claude-harness/skills/explain/assets/learn-template.html` (head CSS 변수 · 장 넘기기 · 문항 칸 `.q` · 결과 칸 `#result` · `<script>`)
- `plugins/claude-harness/skills/explain/references/learn-look.md` 「문항 칸」 (객관식 꼴)
- `phases/wrv/step3.md` 「작업」의 가린 샘플(검사가 읽는 클래스 · 속성 이름)
- 테스트: `hooks/tests/explain-weekly.sh`(검증 세션이 이 step 테스트를 더한다)

## 의도

- 채우는 수용 조건: AC-7 · AC-12 — 주간 복습 틀이 학습용과 같은 퀴즈 · 결과 저장 JS로 돌고, 검사가 읽는 뼈대(표 → 갈래 카드 → 퀴즈, 끝 칸 없음)를 갖는다

## 작업

- 새 파일 `plugins/claude-harness/skills/explain/assets/weekly-template.html`을 만든다
  - `<script>…</script>` 본문은 `learn-template.html`의 `<script>` 본문을 글자 그대로 복사한다(ADR-058 결정 5). 한 글자도 고치지 않는다
  - CSS는 학습용 틀에서 필요한 것(색 변수 · 글꼴 · 장 넘기기 · 문항 칸 · 결과 칸 · 그림 카드 기본)을 가져오고, 주간 칸(`table.wk-table` · `section.wk-area` · `.wk-card` · `p.wk-core` · `p.wk-confused`)만 더한다. 폰 폭 기본 반응형. 외부 주소(글꼴 · CDN)를 쓰지 않는다
  - 뼈대 차례: 표지 → `section#table` → `section.wk-area`(갈래마다, 주제 카드 예 하나) → `section#quiz`(문항 예 둘) → `section#sources` → `section#result`. 클래스 · 속성 이름은 step 3 가린 샘플과 같다
  - `<title>`: `채움: <week> 주간 복습` 꼴의 글(주석 꼴 아님). `<body data-file="" data-area="복습" data-form="weekly">`
  - 결과 칸에는 결과 줄 · 「복사」 · 「결과 저장」 · 상태 글을 학습용 틀과 같은 id(`result-line` · `result-copy` · `result-save` · `result-status`)로 둔다. `textarea.reflect-in`은 두지 않는다(ADR-058 결정 5)
  - 채움 자리는 학습용 틀처럼 `<!-- 채움: … -->` 주석으로 적는다(본문 안에서만). 주석에 규칙 정본(ADR-058 결정 4)을 옮겨 쓰지 않고, 무엇을 채우는지만 쓴다. 표에 갈래 다섯 줄(FE · BE · infra · UX · 내 프로젝트) 차례, 주제 없는 갈래는 「이번 주 없음」, 카드 그림은 0~1장이고 비유 그림은 쓰지 않는다는 것만 짧게
  - 문항 예: 객관식 보기 넷 · `data-layer`는 그 주제 갈래 값(공백 없이 `내프로젝트`) · `data-topic`은 주제 이름 · 해설 링크는 그 주제 카드 `#topic-N`

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 틀에는 입력 값이 없다
  - 비정상 입력: 해당 없음: 위와 같다
  - 실패 경로: `weekly_template_script_same` (두 틀 `<script>` 본문이 글자로 같다)
  - 상태 전이: `weekly_template_skeleton` (data-form · data-area 「복습」 · 표 → 갈래 칸 → 퀴즈 차례 · `reflect-in` 없음 · 결과 저장 id 넷 · `<title>`이 주석 꼴 아님)
  - 동시성: 해당 없음: 정적 파일이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/wrv-2026-12-14/ARCHITECTURE.md` 「불변 규칙」 첫째 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wrv/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `learn-template.html`을 고치지 않는다. JS가 주간 꼴에서 안 돈다고 보면 고치지 말고 멈추고 검증 세션에 보낸다(계약 경로).
