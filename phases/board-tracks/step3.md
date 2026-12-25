# Step 3: draw-track-groups

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- .claude/rules/dotfiles-non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-tracks-2026-12-25/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-5, AC-15
- docs/plans/dotfiles-board-tracks-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-7 · R-8 · 「코드 지도」 · 「줄 세우기와 접기」
- docs/plans/dotfiles-board-tracks-2026-12-25/DESIGN-DOC.md의 「전체 구조」 그림 둘은 화면 모양의 기준이다(화면을 그리는 step만)
- 고칠 자리: `Row` · `_group_rows` · `ledger_rows` · `track_words` · `_pane_line` · `_track_head` · `_track_rows` · `_board_rows` · `progress_rows` · `recent_lines` · `gh_scan`의 `merged` (모두 `dotfiles/herdr/seat/seat.py`. 함수 이름을 grep으로 찾아 그 부분만 연다)

## 의도

- 채우는 수용 조건: AC-5, AC-15 — 급한 트랙이 맨 위에 온다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072). 검증 세션이 지어낸 값으로 직접 돌려 확인한다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py`
- `TrackGroup`(dataclass)과 `track_groups(model) -> List[TrackGroup]`를 새로 만든다. `kind`는 `"urgent"` · `"run"` · `"away"` · `"held"`이고 그 차례로 준다. 같은 종류 안에서는 지금 차례다
- 급한지는 PRD 「상황별 동작」의 막힘 · 답 기다림 · 멈춤 줄대로 정한다. 대기 트랙은 막힘이나 답 기다림일 때만 급하다
- 이름 줄을 「이름 · PR n · 단계 · k/n」 열로 그린다. 칸 줄은 네 칸 들여 쓴다. 열의 자리와 좁을 때 빼는 차례는 설계서 그림과 PRD 「폭이 좁다」 줄대로다
- 한 줄로 접은 글을 만드는 함수도 여기서 만든다(대기와 칸 없는 트랙이 쓴다). 대표 칸은 PRD 「접은 줄」대로 고른다
- 제목은 「일하는 트랙 n · 대기 m」이다. m이 0이면 뒤를 뺀다. 급한 것으로 올린 대기 트랙은 n에 센다. 칸 없는 트랙은 셋까지만 보이던 상한을 없애고 다 만든다. 줄이는 일은 다음 step이 한다
- `WORD_USER`의 글을 「답 기다림」으로 바꾼다. 옛 글자를 읽는 곳은 `dotfiles/`에서 이 상수 한 줄과 HERDR-CHECK 한 줄뿐이다(HERDR-CHECK는 step 9가 고친다). 「멈춤」은 `timed_out`이고 상태말이 「쉼」이나 「?」인 칸에만 쓴다
- `progress_rows`에서 지금 단계의 일 목록을 뺀다. 제목 줄 · 띠 · 띠 밑 이름 · 순서 밖 일은 남긴다. 이것 때문에 아무도 안 부르게 된 함수와 차례값은 지운다
- 모형에 `merged`(`gh_scan` 머지 목록의 앞 셋)를 싣고 「진행」과 「이 맥」 사이에 「끝난 일」 묶음을 그린다. 칸이 없거나 비면 묶음이 없다

고정할 규칙

- 자료를 못 읽었으면 「없음」이나 빈 줄이 아니라 「모름」으로 보인다(지휘, 2026-12-25)
- 「비밀값 · 회사 식별자를 레포에 넣지 않는다.」 「홈 절대 경로를 쓰지 않는다.」(dotfiles/CLAUDE.md)
- 바깥 글을 터미널에 그릴 때 C0만 지우지 않고 C1도 지운다. 이 파일의 `_plain`을 거치면 된다
- 떠 있는 상태판 · 보는 칸 · 다른 세션의 칸을 끄거나 다시 띄우지 않는다. `seat.py`를 실제 상태 폴더로 돌리지 않는다. 돌려 볼 때는 `SEAT_STATE_DIR` · `SEAT_CONDUCTOR_CONF` · `SEAT_INBOX_DIR` · `SEAT_NOTIFY_LOG`를 임시 자리로 준다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck`는 이 레포에 없다
- 검증 세션이 레포 밖 임시 스크립트로 AC-5, AC-15의 Given을 만들어 돌리고, 출력이 Then과 같다
- `git diff --name-only`에 위 「바꿀 파일」 밖의 파일이 없다

## 검증 절차

1. 검증 세션이 위 AC를 돌린다. 나눔 모드의 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다
2. 검증 세션이 docs/plans/dotfiles-board-tracks-2026-12-25/ARCHITECTURE.md의 「불변 규칙」과 「경계와 의존 방향」에 대조한다
3. 결과는 검증 세션이 `phases/board-tracks/index.json`의 해당 step에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정과 새 테스트 파일 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다
- 이 step만의 멈춤 조건: `dotfiles/` 밖을 고쳐야 하면 멈추고 검증 세션에 알린다
