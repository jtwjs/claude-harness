# Step 4: global-guide

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · AC-16
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」 R-6

## 의도

- 채우는 수용 조건: AC-16. 사용자가 고른 글자 그대로 넣는다

## 작업

- `dotfiles/claude/CLAUDE.md` 「코딩 규율」 끝에 두 줄을 더한다. 글자는 사용자가 Inbox에서 고른 「다듬은 글」 그대로다
- `~/.claude/CLAUDE.md`는 고치지 않고 `dotfiles/sync.sh`도 돌리지 않는다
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
