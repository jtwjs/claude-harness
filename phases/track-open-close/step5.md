# Step 5: real-run

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-4, AC-12
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-4 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-1, AC-4, AC-12

## 작업

- 지은 지휘 자리에서 설계서 「8. 상황별 동작」의 첫째 PR 줄을 돌려 출력을 남긴다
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
