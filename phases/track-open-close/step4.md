# Step 4: conductor-texts

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-4, AC-9
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「상세 설계」
- plugins/claude-harness/skills/conductor/references/ledger.md
- plugins/claude-harness/skills/conductor/references/dispatch.md

## 의도

- 채우는 수용 조건: AC-4, AC-9

## 작업

- `ledger.md`: 끝난 이름은 거절된다 · 트랙 없는 막힘 · 먼저 연 스레드 · 상한 줄
- `dispatch.md`: 종료 4 · `대기: ` 제목 · 다시 시작 전에 자리 보기 · 하나를 적은 뒤 다음을 열기 · `--over-limit`
- 같은 말을 하는 줄을 grep 해 같이 고친다: `이름은 다시` · `같은 이름의` · `종료 3` · `add 막힘` · `maxTracks`
- 테스트: `tdd: false`(사유: ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 위 수용 조건을 장면이나 직접 돌린 출력으로 확인

## 검증 절차

1. 위 명령을 돌린다
2. 불변 규칙과 견준다
3. `index.json`의 `status`와 `summary`를 적는다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 · `kits/**` 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래의 대화 기록 · 원장 · 설정을 읽지 않는다. 실제 장부의 글과 트랙 이름을 옮기지 않는다
