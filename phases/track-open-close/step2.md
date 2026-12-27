# Step 2: open-gate

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3, AC-4, AC-5, AC-6, AC-7
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-2 · 「상세 설계」
- plugins/claude-harness/scripts/session_open.py
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py
- scripts/hook-scenes.py

## 의도

- 채우는 수용 조건: AC-3, AC-4, AC-5, AC-6, AC-7

## 작업

- `track_ledger.open_gate(name)`: 막는 까닭과 알릴 것을 돌려준다
- `render`가 명령을 내기 바로 앞에 부른다. 막히면 표준 출력이 비고 종료 4
- `--role impl`과 `--brief 없음`은 보지 않는다. `--over-limit <까닭>`은 수만 넘긴다. 빈 까닭은 종료 2
- 못 읽은 것은 표준 오류에 알리고 연다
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
