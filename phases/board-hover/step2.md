# Step 2: draw-hover-line

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/board-hover-2026-12-31/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-15, AC-17, AC-18
- docs/plans/board-hover-2026-12-31/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-5, R-6 · 「상태 관리 규약」 · 「상세 설계」의 「올린 줄 그리기」 · 「신호 읽기」
- .claude/rules/dotfiles-non-obvious-patterns.md: local-terminal-strip-c1, local-terminal-write-all. 첫 파일을 쓰기 전에 읽는다
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다
- dotfiles/herdr/seat/seat.py: `Task` · `_progress_band` · `_track_tasks` · `_plain` · `_fit` · `_sgr` · `display_width` · `parse_keys`(꼴만 참고한다. 고치거나 부르지 않는다)

## 의도

- 채우는 수용 조건: AC-15, AC-17, AC-18과 AC-1 · AC-5 · AC-11 · AC-13의 판단 쪽 — 입출력 없는 함수로 만들어 터미널 없이 값을 볼 수 있게 한다
- `tdd: false`. 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(플러그인의 테스트를 지우고 다시 상의한다)). 고치는 곳은 입력 줄에 글 넣기 · 폴더 신뢰 · 노트 지우기가 아니다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py` 하나. 입출력 · 스레드 · 시계를 부르지 않는 코드만 더한다. 아직 `_board_run`에 잇지 않는다
- `_band_at(tasks, column) -> Optional[int]` · `_progress_band(states, width, on=None)` · `_hover_line(tasks, on, width) -> str`을 ARCHITECTURE 「올린 줄 그리기」대로 만든다. 줄이는 차례 다섯을 그대로 따른다
- `Hover`를 ARCHITECTURE 「신호 읽기」대로 만든다
  - `feed(data: bytes, now: float) -> None`: 받은 바이트를 읽어 자리와 때를 적는다
  - `spot(now) -> Optional[Tuple[int, int]]`: 지금 보일 (줄, 열). 정한 시간이 지났거나 꺼져 있으면 `None`이다
  - `listening(now) -> bool`: 지금 마우스 받기를 켜 두어야 하나
  - `wake_at(now) -> Optional[float]`: 시간이 지나 위 둘의 답이 바뀌는 가장 이른 때
- 남는 시간과 다시 켜는 시간은 PRD 「결정」의 「이름이 보이는 자리와 시간」 · 「마우스를 받는 법」을 따른다. 상수 두 개로 이름을 붙이고 그 값을 다른 곳에 다시 쓰지 않는다
- 덜 온 신호는 이어 읽는다. 한 번에 온 바이트에 신호가 여럿 있으면 온 차례대로 모두 읽는다
- 🔴 CRITICAL(`dotfiles/CLAUDE.md`): 「**비밀값 · 회사 식별자를 레포에 넣지 않는다.**」 · 「**홈 절대 경로를 쓰지 않는다.** `__HOME__` 자리표시로 저장한다」
- 파이썬 3.9에서도 돌게 쓴다(`seat.py` 머리 글). 표준 라이브러리만 쓴다
- 주석은 이 파일의 꼴을 따른다: 한국어로, 코드만 봐서는 모르는 까닭만 쓴다. `phases/`와 step 번호를 주석에 쓰지 않는다. 마무리에서 지워진다


## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 비어 있다
- 검증 세션: 지어낸 작업으로 `_hover_line`을 불러 줄이는 차례 다섯이 하나씩 나오고, 모든 결과의 보이는 폭이 `width`를 넘지 않는다
- 검증 세션: `Hover`에 신호를 한 바이트씩 넣은 것과 한꺼번에 넣은 것의 답이 같다. 글자 키 · 화살표 · 휠 · 드래그 · 뗌 뒤에는 `spot`과 `listening`이 그대로다
- 검증 세션: `on` 없이 부른 `_progress_band`의 글이 고치기 전과 같다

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
