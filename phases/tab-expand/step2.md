# Step 2: real-pane-check

## 읽어야 할 파일

- phases/tab-expand/step1.md의 「Acceptance Criteria」
- docs/plans/tab-2026-12-22/SCREENS.md: 「탭 2. 지휘 대기」의 「줄을 골라 편 모양」

## 의도

- 채우는 수용 조건: AC-28 · AC-29 — 함수 호출이 아니라 실제 칸에 띄운 프로그램에 키를 넣어 본다
- `tdd: false` · `kind: "measure"`. 바꿀 파일이 없다. 검증 세션이 돈다

## 작업

1. 임시 상태 폴더(`SEAT_STATE_DIR`)에 지어낸 `board.json`을 둔다. 부탁 30건(제목 있는 것 · 없는 것 · 200자 글 · 터미널 신호가 든 글), 날짜 있는 약속 넷, 날짜 없는 약속 둘
2. 확인용 칸을 열어 `python3 dotfiles/herdr/seat/seat.py view`를 띄운다
3. 키를 넣고 화면 글을 읽는다: `tab` → `down` 여러 번 → `enter` → `down` → `enter` → `up`을 끝까지
4. 가짜 터미널(pty)에 키 바이트(`\x1b[B` · `\r` · `\x1b[6~`)를 넣는 길로도 한 번 본다. herdr 명령이 받지 않는 키(PgUp · PgDn)가 있어서다
5. 좁은 칸(50칸 안팎)에서 편 글이 폭을 넘지 않는지 본다
6. 확인용 칸을 닫는다

## Acceptance Criteria

- 실제 칸의 화면 글에 `▶`가 고른 줄 앞에 있고, `enter` 뒤 그 줄 아래에 글 전체가 있다
- `enter`를 다른 줄에서 누르면 앞의 것이 접힌다
- 좁은 칸에서 줄이 폭을 넘지 않는다
- 상태 폴더에 `board.json` 말고 새 파일이 없다

## 검증 절차

1. 검증 세션이 위를 돌리고 결과(넣은 키와 화면 글, 못 본 것)를 `phases/tab-expand/index.json`의 이 step `summary`에 적는다.

## 금지사항

- 실제 지휘 자리의 상태 폴더 · 장부를 읽거나 쓰지 않는다. 임시 폴더의 지어낸 자료만 쓴다.
- 확인용 칸은 쓴 뒤 닫는다. 다른 세션의 칸에 키를 넣지 않는다.
