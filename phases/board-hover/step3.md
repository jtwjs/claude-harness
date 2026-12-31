# Step 3: read-mouse-in-board

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-hover-2026-12-31/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-2, AC-4, AC-5, AC-8, AC-11, AC-12, AC-13
- docs/plans/board-hover-2026-12-31/ARCHITECTURE.md: 「경계 · 의존 방향」 · 「불변 규칙」의 R-1, R-3, R-4, R-5 · 「상세 설계」의 「앞 스레드의 차례」 · 「끝낼 때의 차례」 · 「기술 결정」의 「읽기와 입력을 나누는 법」
- .claude/rules/dotfiles-non-obvious-patterns.md: local-terminal-strip-c1, local-terminal-write-all. 첫 파일을 쓰기 전에 읽는다
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다
- dotfiles/herdr/seat/seat.py: `cmd_board` · `_board_run` · `SelfReload` · `BoardLoop.once` · `Hover` · `_hover_line` · `board_frame` · `_write_all` · `_view_run`(터미널을 되돌리는 본보기. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-4, AC-5, AC-8, AC-11, AC-12, AC-13 — 실제 상태판에서 마우스에 답하고, 끝나는 길마다 터미널을 되돌린다
- `tdd: false`. 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(플러그인의 테스트를 지우고 다시 상의한다)). 고치는 곳은 입력 줄에 글 넣기 · 폴더 신뢰 · 노트 지우기가 아니다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py` 하나. `_board_run`과 그 둘레만 고친다
- `_board_run(loop, fresh, a) -> Optional[int]`의 약속은 그대로다: 종료 코드, 새 코드로 다시 떠야 하면 `None`(터미널은 되돌린 뒤다)
- ARCHITECTURE 「앞 스레드의 차례」 1 ~ 7과 「끝낼 때의 차례」를 그대로 따른다. Ctrl-Z로 멈출 때와 이어서 돌 때도 거기 적힌 대로 한다
- 뒤 스레드는 한 번에 하나만 돈다. `daemon`으로 띄워, 끝낼 때 도는 바퀴를 기다리지 않는다. 새 코드로 다시 뜰 때만 바퀴가 끝난 뒤다
- 뒤 스레드가 준 줄 목록은 통째로 바꿔 넣는다. 그 목록을 뒤에서 다시 고치지 않는다
- `Hover`가 Shift · Alt · Ctrl을 누른 채 움직인 신호도 움직임으로 읽게 고친다. 안 읽으면 막대를 벗어나도 이름이 바로 안 지워진다
- 마우스 받기는 `Hover.listening`의 답이 바뀔 때만 켜고 끄는 글을 쓴다
- 표준 입력이 닫히거나 읽기가 실패하면 입력 보기를 그만두고 상태판은 계속 돈다
- `SIGTERM` 처리를 더하고, 끝날 때 앞의 처리로 되돌린다
- 🔴 CRITICAL(`dotfiles/CLAUDE.md`): 「**비밀값 · 회사 식별자를 레포에 넣지 않는다.**」 · 「**홈 절대 경로를 쓰지 않는다.** `__HOME__` 자리표시로 저장한다」
- 파이썬 3.9에서도 돌게 쓴다(`seat.py` 머리 글). 표준 라이브러리만 쓴다
- 주석은 이 파일의 꼴을 따른다: 한국어로, 코드만 봐서는 모르는 까닭만 쓴다. `phases/`와 step 번호를 주석에 쓰지 않는다. 마무리에서 지워진다


## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 비어 있다
- 검증 세션: 가짜 터미널에 상태판을 띄워 AC-1 · AC-2 · AC-4 · AC-5 · AC-8 · AC-11 · AC-12 · AC-13을 잰다. 지어낸 홈과 가짜 herdr를 쓴다
- 검증 세션: 바퀴가 도는 중에 Ctrl-C와 SIGTERM으로 끝낸다. `board.json`이 온전한 JSON으로 남고, 끝나는 데 걸린 시간을 고치기 전 코드와 견준다
- 검증 세션: 표준 입력을 `/dev/null`로 두면 마우스 신호를 켜는 글이 나오지 않고 상태판이 그려진다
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
