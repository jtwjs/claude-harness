# Step 6: doctor-sdd

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「8. 상황별 동작」의 `harness-doctor` · `sdd` 행과 「10. 상세 설계」 `sdd` 설계 줄이 정본이다)
- `plugins/claude-harness/skills/harness-doctor/SKILL.md` (고칠 파일. 2141362 기준 68-74줄 7-a)
- `plugins/claude-harness/skills/sdd/references/interview.md` (고칠 파일. 27줄 장부 불렛)
- `plugins/claude-harness/templates/stacks/README.md` (판정표 · 옮김표 · 장부 절)
- `plugins/claude-harness/templates/stacks/ledger-lenses.md` (step 4)

## 의도

- 채우는 수용 조건: AC-8(`harness-doctor` 7-a 두 층), AC-9(`sdd` 설계가 백엔드 장부의 건드리는 항목만 · 체크리스트로 관점을 고름)
- 이유: 깐 뒤 어긋남을 알리는 글과, 과제마다 장부를 읽게 하는 글이다.
- tdd: false — 스킬 글 변경이고 실행 코드가 없다.

## 작업

1. `harness-doctor/SKILL.md` 7-a:
   - 첫 문장의 「프론트 팩은 아래도 본다」 → 「층 팩(`fe/…` · `be/…`)은 아래도 본다」
   - 옛 팩 id 줄은 그대로(옮김표에 백엔드 행이 생겨 자동으로 걸린다). 공통 층 줄을 두 층으로: `be/…`인데 `be/rules/`의 규칙이 `.claude/rules/`에 없으면 ⚠️(빠진 파일 이름 목록, 조건 없이 다 센다)
   - 장부 없음 줄을 두 층으로: 백엔드 팩인데 `backend*.md`가 하나도 없으면 ⚠️ 「장부 없음」
   - 「미정」 개수 줄은 두 층 장부를 다 센다(층마다 숫자)
   - 린트 대조 줄은 그대로(프론트 eslint만. 백엔드 린트 절은 ADR-052 범위 밖)
2. `sdd/references/interview.md` 27줄 불렛을 두 층으로 바꾼다:
   - 프론트 · 백엔드 과제이고 레포에 장부(`.claude/rules/frontend*.md` · `backend*.md`)가 있으면, 설계를 시작할 때 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/ledger-lenses.md`를 훑어 이번 변경이 건드리는 관점을 고르고, 장부에서 그 관점의 묶음만 직접 읽어 건드리는 항목을 확인한다
   - 뒤 문장(「미정」이면 열린 질문 · 결정을 바꾸면 ADR과 장부를 같은 PR · 과제마다 장부를 만들지 않음 · 장부가 없으면 지금처럼)은 그대로 둔다
   - 한 불렛을 넘으면 두 줄로 나눠도 된다. 이 파일의 다른 줄은 고치지 않는다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다(`sdd-entry-size` 같은 글 크기 테스트가 걸리면 그 출력도 본다)
- 검증 세션 대조: 위 1 · 2가 글에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다). step 파일의 「ADR-052 Dn」은 줄인 표기다.
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- `harness-init` · 템플릿 파일은 이 step에서 고치지 않는다.
