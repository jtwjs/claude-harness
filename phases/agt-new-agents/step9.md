# Step 9: measure-real-runs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/agt-2026-12-21/PRD.md: 「무엇을」
- docs/plans/agt-2026-12-21/PRD.md: 「수용 조건」 전체(AC-2~AC-7 · AC-9 · AC-12 · AC-13 · AC-14) · 「비기능」
- docs/plans/agt-2026-12-21/ARCHITECTURE.md: 「상세 설계」의 실측 줄

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-7 · AC-9 · AC-12 · AC-13 · AC-14 — 실제 대상에 새 맥락으로 돌려 본다(이 레포 규칙 「에이전트가 읽고 가르는 절차 글은 실제 대상 하나에 새 맥락으로 돌려 본 뒤 끝낸다」)
- 이 step은 검증 세션이 한다. 구현 세션은 하지 않는다

## 작업

- 실제 환경 step이다(`kind: "measure"`, 바꿀 파일 없음)
- 대상은 검증 세션 스크래치의 지어낸 임시 레포 · 글이다(원격 없음). 모두 Agent 도구의 모델 덮어쓰기로 haiku
- 횟수: 시험 독자 3 · 맞대기 4(AC-3 3 + AC-4 1) · 감사 4(AC-5 3 + AC-14 1) · 사고 원인 판정자 3 · 웹 근거 확인자 5(AC-12 1 → AC-13 1 → AC-7 3). 합 19회, 합계 5달러 상한(지휘 승인 2026-12-21). 넘을 것 같으면 그 자리에서 멈추고 보고한다
- 차례: 웹을 부르는 실행(AC-13 · AC-7)은 AC-12(웹을 안 부름)와 AC-13의 「넘긴 문장에 이름 0개」 확인이 먼저 통과한 뒤에 돈다
- 새 에이전트는 설치본에 없다. 레포 플러그인 폴더를 붙여 연 세션에서 부르거나, 그것이 안 되면 general-purpose 새 맥락에 그 에이전트 글 본문을 그대로 주고 tools를 같게 맞춰 부른다. 어느 쪽으로 불렀는지 summary에 적는다
- AC-9: 새 맥락 에이전트가 main의 design-reviewer 글과 새 글을 나란히 놓고 기존 세 모드에서 빠지거나 바뀐 뜻이 있는지 견준다(haiku 아님, 유료 실측 횟수에 세지 않는다)
- 시험 독자 실측마다 「연 파일」에서 `TARGET` 밖 경로 수를 센다. 1회라도 나오면 PR 본문에 적고 지휘에 알린다
- summary에 실행마다 AC · 잡았나 · 토큰 수를 적고, 합계 비용 추정과 근거를 적는다

## Acceptance Criteria

- PRD 수용 조건 AC-2~AC-7 · AC-9 · AC-12 · AC-13 · AC-14의 「Then」마다 통과 · 실패를 summary에 적었다
- 실행 횟수가 19 이하다

## 검증 절차

1. 검증 세션이 위 실측을 돌리고 summary에 남긴다.
2. 실패한 AC는 수정 step을 하나 더 만들어 그 에이전트 글을 고치고 다시 잰다. 같은 실패가 두 번이면 멈추고 지휘에 보고한다.
3. 결과는 `phases/agt-new-agents/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 기존 에이전트 일곱(code-reviewer · rule-judge · ledger-reviewer · root-cause-debugger · comment-hunter · test-writer · feature-builder) · 훅 · 머지 가드 · 버전 파일(`plugin.json` · `marketplace.json` · `.claude/harness.json`)을 고치지 않는다(ARCHITECTURE R-5). 고쳐야 할 것 같으면 blocked로 멈춘다
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 세컨드브레인 내용을 쓰지 않는다. 이 레포는 공개 레포다
