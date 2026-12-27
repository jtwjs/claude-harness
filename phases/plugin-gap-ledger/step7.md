# Step 7: real-environment

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-8, AC-12
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「상세 설계」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py · plugins/claude-harness/agents/root-cause-debugger.md

## 의도

- 채우는 수용 조건: AC-1, AC-8, AC-12 — 실제 자료에서 돌아야 한다

## 작업

- 실제 지휘 자리에 `state`와 `state --json`을 읽기만 한다. summary에는 개수와 걸린 시간, 종료 코드만 적는다. 글은 옮기지 않는다
- `done plugin-gap --check`를 읽기로 돌려 실수 막음이 걸리는지 본다
- 지어낸 버그 하나에 고친 에이전트 글을 따르게 해 새 칸이 나오는지 본다
- 릴리스 스크립트의 연습 실행은 main에서만 돌아 머지 뒤에 본다
- `tdd: false` 사유: ADR-072. 이 레포에는 새 테스트 파일을 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 아래 작업의 명령과 결과를 summary에 적는다

## 검증 절차

1. 위 명령을 돌린다
2. ARCHITECTURE.md의 불변 규칙과 견준다
3. 결과를 `phases/plugin-gap-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 실제 원장의 글 · 사람 이름 · 실제 경로를 쓰지 않는다. 시험 자료는 지어서 쓴다
