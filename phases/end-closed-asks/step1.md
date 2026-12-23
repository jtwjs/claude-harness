# Step 1: ledger-ended-cell

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: `ended_tracks` · `build_state` · 머리 주석의 「끝난 트랙」 줄
- plugins/claude-harness/skills/conductor/references/ledger.md

## 의도

- 설계서 없음(지시문: 사용자가 모양을 골랐고 계획을 지휘가 승인, 2026-12-23). 상태판이 끝난 부탁 · 약속을 받을 자료를 낸다.

## 작업

- `ended_asks(rows, since) -> list`: since 뒤에 닫힌 부탁 · 약속. 항목은 번호 · 종류 · 글 · 시각 · 닫은 시각, 있을 때만 제목 · 닫는 글. 장부에 적힌 차례. 실수가 붙은 부탁도 넣는다.
- `build_state`에 칸 「끝난 것」(`_cell`)을 더한다. 기간은 `ENDED_DAYS`. `render_state`는 바꾸지 않는다.
- 머리 주석과 ledger.md에 새 칸을 한 줄씩 적는다.
- tdd: false — ADR-072(이 레포는 테스트를 두지 않는다).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 (`verify.test`)

## 검증 절차

1. `bash scripts/syntax-check.sh`를 돌린다.
2. 결과는 `phases/end-closed-asks/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 쓰기(ADR-072) 금지.
- 쌓기만 하는 기록은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 지휘 폴더의 장부와 실수 기록에 쓰지 않는다. 화면 자료와 시험 장부는 지어낸 글만 쓴다.
