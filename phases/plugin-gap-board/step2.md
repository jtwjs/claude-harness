# Step 2: two-views

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · AC-13 · AC-14
- docs/plans/plugin-gap-2026-12-28/DESIGN-DOC.md: 「10. 상세 설계」의 그림(정한 화면이라 그림째로 본다)

## 의도

- 채우는 수용 조건: AC-13 · AC-14. `d`로 「고칠 것」과 「고친 것」을 바꾼다

## 작업

- 지휘 대기 탭의 `d` 방식(`_WaitingView` · `_waiting_pick`)을 두 탭이 같이 쓴다. 지휘 대기 탭의 화면은 바뀌지 않는다
- 「고친 것」: 고친 날이 늦은 것이 위다. 줄 아래에 「막는 것: <놓인 자리>」를 보인다
- 「막은 것」 칸이 없는 옛 출력이면 0이 아니라 「모름」이다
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
