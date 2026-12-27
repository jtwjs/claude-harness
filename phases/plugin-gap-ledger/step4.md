# Step 4: debugger-better-structure

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-12
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「상세 설계」
- plugins/claude-harness/agents/root-cause-debugger.md

## 의도

- 채우는 수용 조건: AC-12 — 더 나은 안이 말없이 빠지지 않게 한다

## 작업

- 출력 형식 3 「수정안」에서 「고칠 곳」 앞에 한 줄을 더한다. 새 글자: `- **구조로 더 나은 안**: 최소 변경안보다 이 원인을 더 제대로 없애는 구조가 있으면 한두 줄로 적는다. 무엇을 바꾸는지 · 최소 변경안이 남기는 문제 · 더 드는 일을 쓴다. 없으면 「없음」이다. 제안만 한다. 어느 안으로 고칠지는 나를 부른 세션이 고른다`
- 「온 김에 개선 금지」와 부딪히지 않는다: 최소 변경안은 그대로 두고, 같은 원인을 푸는 안만 적는다. 원인과 상관없는 개선은 적지 않는다는 말을 같은 줄에 넣는다
- `tdd: false` 사유: ADR-072. 이 레포에는 새 테스트 파일을 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 고친 줄이 「작업」의 글과 뜻이 같다

## 검증 절차

1. 위 명령을 돌린다
2. ARCHITECTURE.md의 불변 규칙과 견준다
3. 결과를 `phases/plugin-gap-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 실제 원장의 글 · 사람 이름 · 실제 경로를 쓰지 않는다. 시험 자료는 지어서 쓴다
