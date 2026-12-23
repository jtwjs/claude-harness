# Step 2: seat-ended-screen

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- dotfiles/herdr/seat/seat.py: `_ListView` · `_asks_group` · `_promises_group` · `_ledger_top` · `_draw_waiting_tab` · `TABS` · `_VIEW_KEYS` · `Viewer.key`

## 의도

- 지휘 대기 탭에서 키 하나로 「남은 것」과 「끝난 것」을 오가고, 끝난 줄을 펴면 맡긴 글 · 끝난 시각 · 어떻게 끝났는지가 보인다. 남은 것 화면은 고르는 줄만 더해진다.

## 작업

- 지휘 대기 탭의 view: 목록 둘(`_ListView`)과 지금 화면. 키 `d`로 바꾼다. 새로 켜면 남은 것.
- 고르는 줄은 목록 위에 따로 그려 넘겨도 남긴다. 좁으면 「d 바꾸기」부터 뺀다.
- 끝난 것: 늦게 닫은 것이 위. 날짜 칸은 닫은 날(오늘 · MM-DD). 약속은 제목 앞에 「약속」. 건수는 싣지 않는다.
- 0건은 「없음」, 새 칸이 없는 옛 결과는 「모름」과 까닭, 장부 못 읽음은 남은 것 화면과 같은 줄.
- 바깥 글은 지금처럼 `Viewer.frame`의 한 곳(`safe_term` · `clip_ansi`)을 지난다.
- tdd: false — ADR-072.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 (`verify.test`)

## 검증 절차

1. `bash scripts/syntax-check.sh`를 돌린다.
2. 결과는 `phases/end-closed-asks/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 쓰기(ADR-072) 금지.
- 쌓기만 하는 기록은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 지휘 폴더의 장부와 실수 기록에 쓰지 않는다. 화면 자료와 시험 장부는 지어낸 글만 쓴다.
