# Step 3: docs

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · AC-13

## 의도

- 채우는 수용 조건: AC-13. 글이 화면과 같은 이름을 쓴다

## 작업

- `dotfiles/README.md`와 `dotfiles/herdr/seat/HERDR-CHECK.md`는 실수노트 탭 설명만 고친다. 옛 이름(「대책」)이 레포의 지금 글에 0줄이어야 한다
- `plugins/claude-harness/skills/conductor/references/misses.md` 상태 표 4번에 「실수노트 탭의 「고친 것」 화면」을 적는다
- 플러그인 글이 바뀌므로 버전 셋(marketplace · plugin.json · harness.json의 버전 줄)을 1.7.1로 올린다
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
