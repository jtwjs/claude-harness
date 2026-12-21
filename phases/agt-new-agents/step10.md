# Step 10: fix-incident-judge-branches

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/agt-2026-12-21/PRD.md: 「수용 조건」의 AC-6
- `plugins/claude-harness/agents/incident-judge.md` 전체
- `phases/agt-new-agents/index.json`의 step 9 summary(AC-6 실측 결과)

## 의도

- 채우는 수용 조건: AC-6 — `paths:`가 맞지 않아 안 실린 사고를 「안 실림」으로 가르게 갈래 표를 고친다
- 실측(step 9) 3회의 첫 판정이 안 실림 · 흐림 · 규칙 없음으로 갈렸다. 갈래 표가 「실리는 범위(`paths:`)가 맞지 않아 안 실림」을 어느 갈래에 둘지 정하지 않아서다(3회 모두 이 자리에서 갈래를 골라야 했다)

## 작업

- `plugins/claude-harness/agents/incident-judge.md` 「갈래」 표만 고친다. 다른 절과 frontmatter는 고치지 않는다
- 「규칙 없음」 행: 사고를 막을 뜻의 규칙이 `RULES` 어디에도 없을 때만이라는 것이 드러나게 쓴다(있는데 범위가 안 맞으면 여기가 아니다)
- 「안 실림」 행: 규칙 파일의 실리는 범위(`paths:`)가 사고 난 파일에 걸리지 않아 안 실린 경우를 포함한다고 적는다
- 「흐림」 행: 규칙이 실렸거나 실릴 수 있었는데, 그 글의 뜻만으로 이 경우에 걸리는지 갈리지 않을 때라고 적는다. 실리는 범위 문제는 흐림이 아니다
- 표 아래에 한 줄: 갈래가 둘 걸려 보이면 사고에 가장 가까운 원인 하나를 첫 행에 둔다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `.claude/harness.json`의 `verify.test`). 이 레포에는 테스트가 없다(ADR-072). 이 step은 `tdd: false`다(사유: ADR-072)
- `grep -c 'paths:' plugins/claude-harness/agents/incident-judge.md` ≥ 1
- `git diff --numstat 50c637d3 -- plugins/claude-harness/agents/incident-judge.md`의 바뀐 파일이 이 하나이고, frontmatter 줄은 바뀌지 않는다
- AC-6 다시 재기(검증 세션 몫): 같은 재료로 haiku 3회, 3회 중 2회 이상 첫 행이 「안 실림」

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/agt-2026-12-21/ARCHITECTURE.md`의 불변 규칙, 바뀐 파일이 이 step의 파일뿐인지.
3. 결과는 검증 세션이 판정 뒤 `phases/agt-new-agents/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 기존 에이전트 일곱(code-reviewer · rule-judge · ledger-reviewer · root-cause-debugger · comment-hunter · test-writer · feature-builder) · 훅 · 머지 가드 · 버전 파일(`plugin.json` · `marketplace.json` · `.claude/harness.json`)을 고치지 않는다(ARCHITECTURE R-5). 고쳐야 할 것 같으면 blocked로 멈춘다
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 세컨드브레인 내용을 쓰지 않는다. 이 레포는 공개 레포다
