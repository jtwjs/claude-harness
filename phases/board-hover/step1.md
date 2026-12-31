# Step 1: carry-band-tasks

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-hover-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3, AC-6, AC-7, AC-14
- docs/plans/board-hover-2026-12-31/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-2, R-6, R-7 · 「상세 설계」의 「작업 목록」 · 「모형에 느는 자료」 · 「줄 목록」
- .claude/rules/dotfiles-non-obvious-patterns.md: local-terminal-strip-c1, local-terminal-write-all. 첫 파일을 쓰기 전에 읽는다
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다
- dotfiles/herdr/seat/seat.py: `parse_phase` · `Row` · `_spaced` · `fit_rows` · `_track_stage` · `_progress_band` · `_track_states` · `_track_rows` · `render_board` · `board_frame` · `BoardLoop.once` · `BoardLoop._once` · `_board_run` · `track_phase`

## 의도

- 채우는 수용 조건: AC-3, AC-6, AC-7, AC-14의 자료 쪽 — 화면은 그대로 두고, 막대 줄이 자기 작업들의 이름 · 상태 · 때를 알게 한다
- `tdd: false`. 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(플러그인의 테스트를 지우고 다시 상의한다)). 고치는 곳은 입력 줄에 글 넣기 · 폴더 신뢰 · 노트 지우기가 아니다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py` 하나. 자료와 줄 만들기만 고친다. 마우스와 스레드는 다음 step들이 한다
- `Task(name, status, at)` 데이터클래스를 만든다. `_track_tasks(model, g) -> List[Task]`가 `_track_states`를 대신한다. `_track_states`는 지운다
- step 이름은 ARCHITECTURE 「작업 목록」의 세션 칸에서 읽고, 짝을 믿을 수 없는 네 경우는 모두 「이름 모름」으로 둔다. 막대에 그리는 상태의 차례는 지금 식과 같다
- `parse_phase` · `track_phase`의 결과와 모형 `tracks[]`에 `steps`를 더한다. 꼴은 ARCHITECTURE 「모형에 느는 자료」다. `track_phase`가 일찍 돌아가는 길에서도 `steps`는 `[]`다
- `Row.tasks`를 더하고, `_spaced` · `fit_rows` · `render_board` · `once` · `_once`가 `List[Row]`를 돌려주게 한다. `board_frame`은 줄의 글 목록을 받는다. `_board_run`은 부르는 꼴만 맞춘다
- 돌려주는 꼴을 바꾸는 함수가 쓰이는 곳(2026-12-31에 셈): `render_board(` 부르는 곳 3 · `fit_rows(` 1 · `_spaced(` 2 · `_track_states(` 1 · `board_frame(` 1 · `.once(` 1. 시험 파일은 `board._once`를 부르지만 돌려준 값을 보지 않는다. 고친 뒤 다시 grep 해 빠진 곳이 없는지 본다
- 🔴 CRITICAL(`dotfiles/CLAUDE.md`): 「**비밀값 · 회사 식별자를 레포에 넣지 않는다.**」 · 「**홈 절대 경로를 쓰지 않는다.** `__HOME__` 자리표시로 저장한다」
- 파이썬 3.9에서도 돌게 쓴다(`seat.py` 머리 글). 표준 라이브러리만 쓴다
- 주석은 이 파일의 꼴을 따른다: 한국어로, 코드만 봐서는 모르는 까닭만 쓴다. `phases/`와 step 번호를 주석에 쓰지 않는다. 마무리에서 지워진다
- 가린 샘플(step 파일): `{"steps": [{"step": 1, "name": "add-list", "status": "completed"}, {"step": 2, "name": "empty-view", "status": "pending"}]}`
- 가린 샘플(체크리스트의 단계): `{"step": "넘기는 단추", "status": "done", "at": 1798677000}`. `status`는 `done` · `doing` · `waiting` · `todo` · `dropped`다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 비어 있다
- 검증 세션: 고치기 전 코드와 새 코드로 같은 모형을 PRD AC-3의 폭과 높이마다 그려 `board_frame`의 글이 바이트까지 같다
- 검증 세션: AC-6 · AC-7 · AC-14의 자료로 막대 줄의 `tasks`가 막대에 그린 칸과 수 · 차례가 같다. 못 믿을 짝 네 경우가 모두 「이름 모름」이다
- 검증 세션: `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'` 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`의 시험과 상태판 띄우기는 검증 세션이 한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/board-hover-2026-12-31/ARCHITECTURE.md`의 「경계 · 의존 방향」과 「불변 규칙」, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 `phases/board-hover/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `.claude/rules/dotfiles-non-obvious-patterns.md`를 고치지 않는다. 다른 트랙이 고치고 있다.
- 지금 떠 있는 상태판 · herdr 세션 · herdr 설정을 띄우거나 끄거나 시험에 쓰지 않는다. `sync.sh`를 돌리지 않는다.
