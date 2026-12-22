# Step 3: real-pane-check

## 읽어야 할 파일

- phases/tab-doc-seat/step2.md의 「Acceptance Criteria」
- docs/plans/tab-2026-12-22/SCREENS.md의 「승인한 설계서의 자리」

## 의도

- 채우는 수용 조건: AC-33 · AC-35 — 실제 칸에서 「숫자 설계서」가 그림대로 보이는지 화면 글로 본다
- `kind: measure`. 코드를 바꾸지 않는다. 검증 세션이 돌린다

## 작업

- 임시 Inbox 폴더와 임시 상태 폴더의 지어낸 자료로 `seat.py board`가 `board.json`을 쓰게 하고, herdr 확인용 칸에 `seat.py view`를 띄운다
- 넓은 칸과 좁은 칸에서 화면 글을 읽는다
- 확인용 칸을 닫는다

## Acceptance Criteria

- 체크리스트가 있는 작업 줄 오른쪽에 「숫자 설계서」가 있고 막대 · 건수와 겹치지 않는다
- 체크리스트가 없는 작업은 이름과 「숫자 설계서」 한 줄이다
- 좁은 칸에서 줄이 접히지 않는다
- 상태 폴더에 `board.json` 말고 새 파일이 없다
- 못 본 것을 적는다(숫자 키로 실제 Inbox 창이 열리는지 · 색)

## 검증 절차

1. 결과와 못 본 것을 `phases/tab-doc-seat/index.json`의 이 step에 적는다.

## 금지사항

- 실제 Inbox 폴더 · 실제 지휘 자리의 상태 폴더를 읽거나 쓰지 않는다.
- 코드를 바꾸지 않는다.
