# Step 5: real-run

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/plugin-gap-2026-12-28/PRD.md: AC-13 · AC-14 · AC-15

## 의도

- 채우는 수용 조건: AC-13 · AC-14 · AC-15. 실제 자료로 본다

## 작업

- 실제 지휘 자리의 `state --json`으로 두 화면을 여러 폭에서 그린다. 실제 글은 레포에 옮기지 않고 개수와 통과 여부만 적는다
- `tdd: false` 사유: ADR-072. 상태판의 화면 모양은 시험하지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'` 종료 0

## 검증 절차

1. 위 명령을 돌리고, 지어낸 자료로 화면을 그려 수용 조건과 견준다
2. 결과를 `index.json`의 이 step에 적는다

## 금지사항

- 훅 우회 · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(지난 설계 · 회고 · ADR)은 고치지 않는다
- 실제 원장의 글 · 사람 이름 · 홈 절대 경로를 레포에 넣지 않는다
