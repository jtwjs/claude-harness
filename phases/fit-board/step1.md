# Step 1: draw-board

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/fit-2026-12-20/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-2 · AC-6 · AC-7 · AC-8 · AC-9
- docs/plans/fit-2026-12-20/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-7 · 「코드 지도」 · 「상세 설계」
- docs/plans/fit-2026-12-20/DESIGN-DOC.md: 「10. 상세 설계」의 「화면」(화면은 여기에만 있다)
- dotfiles/herdr/seat/seat.py: 455~1090줄(그리기) · 2294~2307줄(`once` · `_bare_model`)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-6 · AC-7 · AC-8 · AC-9. 모형을 받아 새 꼴로 그리는 일이 전부 여기에 있다

## 작업

`dotfiles/herdr/seat/seat.py`의 상태판 그리기만 바꾼다.

- `render_board(model: dict, width: int, rows: Optional[int] = None) -> str`의 이름과 인자는 그대로다. 안에서 (차례, 글, 숨김에 쓸 이름)의 목록을 만들고, 높이를 맞춘 뒤 잇는다
- 높이 맞추기는 줄 목록 · 폭 · 높이만 받는 함수로 가른다. 차례는 ARCHITECTURE 「상세 설계」의 「줄의 차례」 표다
- 줄의 글자는 PRD 「상황별 동작」의 표와 설계서의 화면을 따른다. 「막힘」 · 「지남」 · 「🔴 승인 창」 · 지휘의 「승인 창」은 빨강(31), 트랙 이름은 굵게(1), PR 글과 시각은 흐리게(2)다
- 줄 차례는 위에서부터: 경고 → 화면 전체 모름 · 장부 못 읽음 → 막힘 → 지남 → 빈 줄 → 묶음 · 곁 → 부탁 · 약속 → 놓친 것 등 → 빈 줄 → 트랙마다(사이에 빈 줄) → 칸 없는 트랙 → 빈 줄 → 지울 폴더 · 검사 → 지휘
- 다음 step이 채울 값도 이 step에서 읽을 줄 알아야 한다. 값이 없으면 지금 모형으로 그린다: `progress`의 `{"why": 글}` · `blind` · `conductor_unknown` · `gh.skipped` · `cleanup.verify`의 `None`(뜻은 ARCHITECTURE 「모형에 더하는 값」)
- `cleanup`이 `None`이고 `blind`가 아니면 「지휘 설정 못 읽음 · 순서 · 장부 · 지울 폴더 모름」이다
- 묶음 줄의 폭 상한 60(`_PROGRESS_WIDTH`)은 없애고 받은 `width`를 쓴다
- 이름은 긴 제목부터 줄이고 트랙의 짧은 이름과 PR 글은 남긴다. 사유(⏸)와 막힘 · 지남의 글은 폭을 넘으면 글을 줄이고 번호는 남긴다
- 새 꼴에서 안 쓰게 된 함수 · 상수는 지운다. 지우기 전에 `grep -n`으로 다른 곳이 안 쓰는지 본다. ARCHITECTURE 「코드 지도」의 고치지 않는 공용 함수는 그대로 둔다
- 깨움 · 헛깨움 · 출력을 세는 코드(`_conductor_day` · `wake_verdicts`)는 지우지 않는다. 화면에서만 뺀다

가린 샘플(장부 한 칸의 꼴, 이름과 값은 지어냄):

```json
{"도는 트랙": {"ok": true, "why": null, "items": [{"트랙": "refund", "번호": 9, "글": "환불 화면", "PR": {"ok": true, "why": null, "items": [{"레포": "shop-app", "번호": 291, "상태": "OPEN"}]}, "할 일": {"ok": true, "why": null, "items": [{"노트": "todo/refund", "상태": "🔥 fire"}]}}]},
 "다음 약속": {"ok": true, "why": null, "items": [{"번호": 31, "글": "정산 값 다시 재기", "날짜": "2026-12-22"}, {"번호": 7, "글": "언젠가 보기"}]}}
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (이 레포의 `verify.test`다. `verify.typecheck` · `verify.build`는 비어 있다)
- tdd: false 사유: ADR-072(이 레포는 지금 새 테스트를 쓰지 않는다)
- 지어낸 모형으로 그렸을 때 모든 줄의 폭이 `width` 이하이고 줄 수가 `rows` 이하다(폭 20 · 44 · 78, 높이 3 · 8 · 12 · 20)
- 같은 `board.json`으로 그린 보는 칸과 탭 줄이 고치기 전과 글자까지 같다

## 검증 절차

1. 검증 세션이 위 명령과 아래를 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`만 돌려도 된다
2. 검증 세션이 고치기 전 `seat.py`와 새 `seat.py`에 같은 모형을 넣어 화면을 견준다
3. 결과는 검증 세션이 `phases/fit-board/index.json`에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 만들기 금지
- 쌓기만 하는 기록(로그 · 회고 · ADR 본문 · `phases/*/` · `docs/plans/`)을 고치지 않는다
- `~/.claude` 아래와 실제 지휘 자리의 칸 · 파일 · 상태 폴더(`~/.local/state/herdr-seat`)를 읽거나 쓰지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 공개 레포다. 사람 이름 · 실제 컴퓨터 경로 · 실제 장부 내용을 코드 · 주석 · 커밋에 쓰지 않는다
