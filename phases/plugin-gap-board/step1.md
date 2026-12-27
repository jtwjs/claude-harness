# Step 1: miss-groups

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」의 「고칠 것」 행들 · AC-15
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」 R-4 · R-5

## 의도

- 채우는 수용 조건: AC-15. 실수를 묶음으로 가르는 규칙과 묶음 이름을 바꾼다. 화면이 옳은지는 이 갈림에서 정해진다

## 작업

- `dotfiles/herdr/seat/seat.py`의 이름표: 「재발 · 방법 못 정함」 · 「고칠 예정」 · 「고치고 확인 중」 · 「규칙만 적음」
- `_miss_groups`: `시험 중`으로 시작하면 「고치고 확인 중」. `프로그램으로 못 막음:`으로 시작하면 「규칙만 적음」. 그 칸에 `시험 중(`이 같이 있으면 「고치고 확인 중」이 앞선다. 다른 글이 있으면 「고칠 예정」. 비었으면 지금과 같다
- 오른쪽 날짜: 「고칠 예정」은 `MM-DD까지`, 「고치고 확인 중」은 `MM-DD 셈`. 「고칠 것」 머리말의 괄호 안 날짜만 쓴다. 날짜가 없으면 비운다. 다른 두 묶음은 지금처럼 마지막 날이다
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
