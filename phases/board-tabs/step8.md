# Step 8: real-screen-check

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/board-tabs-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-20 · 「비기능」
- docs/plans/board-tabs-2026-12-24/ARCHITECTURE.md: 「불변 규칙」 · 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-1 · AC-19 · AC-20, 그리고 AC-2 ~ AC-18을 실제 화면에서 한 번 더 — 상태판이 실제로 값을 모으는 길로 화면을 띄워 본다

## 작업

- 측정 전용이다(`kind: "measure"`). 바꾸는 파일이 없다. 검증 세션이 돈다
- 시험용 herdr 세션에서 상태판(`seat.py board`)과 보는 칸(`seat.py view`)을 띄운다. 환경 변수로 상태 폴더 · 메모리 폴더 · 설정 파일 · 지휘 설정을 지어낸 폴더로 돌린다. 휴지통은 `SEAT_TRASH_CMD`로 가짜 명령(임시 폴더로 옮기는 스크립트)을 쓴다
- 보는 칸의 폭을 81 · 50 · 30으로 바꿔 탭 여섯을 넘기고, 칸에서 읽은 줄마다 폭을 넘는지 센다(AC-1)
- 고치기 전 커밋과 뒤 커밋의 코드로 같은 지어낸 `board.json`을 폭 81 · 50 · 30으로 그려 상태판 · 지휘 대기 · 실수노트 · 사용량 탭 본문을 `diff`로 견준다(AC-19)
- 상태판 한 바퀴를 20번 재 가운데 값을 낸다. 앞 값은 PRD 「비기능」의 값이다(AC-20)
- 돌린 명령과 출력을 `summary`에 남긴다. 실패를 찾으면 수정 step을 더한다
- 끝나면 시험용 herdr 세션을 멈춘다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `tdd: false`. 사유: 측정 전용 step이다

## 검증 절차

1. 검증 세션이 위 작업을 돌리고 `phases/board-tabs/index.json`의 이 step에 `summary`를 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록은 고치지 않는다.
- 실제 메모리 폴더와 실제 휴지통을 쓰지 않는다. 기본 herdr 세션과 남의 칸을 건드리지 않는다.
