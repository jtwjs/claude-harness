# Step 3: view-tabs-keys

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/tab-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3
- docs/plans/tab-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-8 · 「코드 지도」의 `dotfiles/herdr/seat/seat.py` (`Viewer` · `render_panel` · 키 처리) · 「상세 설계」의 「탭 틀과 키 (PR ①)」
- docs/plans/tab-2026-12-22/PRD.md: 「상황별 동작」에서 「탭」 · 「급한 경고」가 든 줄(grep으로 찾는다)
- docs/plans/tab-2026-12-22/SCREENS.md: 「탭 1. 상태판 (아래 칸의 첫 탭)」 절의 탭 줄 그림과 맨 위의 그림 읽는 법
- `dotfiles/herdr/seat/seat.py`: `_VIEW_KEYS` · `parse_keys` · `Viewer`(`key` · `frame`) · `_view_run` · `sync_line` · `_panel_turn`의 「상태판 N분 전」 줄 · `BAR_STALE_S` · step 2가 더한 그리기 함수
- `.claude/rules/dotfiles-non-obvious-patterns.md`

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — 탭 줄과 키, 어느 탭에서든 보이는 급한 경고 한 줄
- `tdd: false`. 사유: 이 레포에는 자동 테스트가 없다(하네스 레포 ADR-072). 새 테스트 파일을 만들지 않는다

## 작업

바꿀 파일은 `dotfiles/herdr/seat/seat.py` 하나다. step 2가 끝난 코드 위에서 한다.

- 탭 목록은 코드의 한 곳에 차례대로 둔다. 이 PR에서는 「상태판」 · 「지휘 대기」 둘만 넣는다. 아직 만들지 않은 탭(실수노트 · 사용량)은 탭 줄에 보이지 않는다. 다음 PR이 목록에 한 줄을 더하면 탭이 늘게 짠다
- 지휘 대기 탭의 본문은 이 step에서는 「준비 중」 한 줄이다. step 4가 채운다
- 탭 줄: 아래 칸 맨 위 한 줄이다. 탭 이름 뒤에 수를 붙인다. 상태판은 내 차례 수(`my_turn`의 묶음 수), 지휘 대기는 안 끝낸 부탁 수(`board.json`의 `ledger.state`의 「남은 부탁」 줄 수)다. 장부 결과가 없거나 못 읽었으면 수 대신 `?`다(R-4). 고른 탭은 바탕을 뒤집고 굵게 그린다(시안의 대괄호는 그림에서만 쓰는 표시다). 좁으면 이름 사이 빈칸을 줄인다
- 키(`Viewer.key`)
  - `Tab` · `→`: 다음 탭. 마지막에서 처음으로 돈다
  - `Shift+Tab` · `←`: 앞 탭. `Shift+Tab`의 키 풀이(`ESC [ Z`)는 `_VIEW_KEYS`에 없어 더한다
  - 숫자 키: 첫 탭에서만 그 줄의 스레드를 연다. 다른 탭에서는 아무 일도 하지 않는다
  - `↑` `↓` `PgUp` `PgDn`: 이 step에서는 받는 자리만 만든다(탭마다 넘겨 본 자리를 기억하는 칸). 첫 탭에서는 아무 일도 하지 않는다
  - `q`는 지금 그대로다
- 급한 경고 한 줄: 탭 줄 바로 아래 한 줄이다. 어느 탭에서든 같다. 없으면 그 줄이 없다
  - 경고는 둘이다: `sync_line(board["dotfiles"], now)`이 낸 글 · `board["at"]`이 `BAR_STALE_S`보다 오래됐을 때의 「상태판 N분 전」
  - 둘 이상이면 「 · 」로 잇는다. 칸을 넘으면 앞의 것부터 보이고 끝에 「외 N」을 적는다
  - 첫 탭의 「볼트와 릴리스」 묶음은 설정 자동 받기 줄을 지금처럼 보인다(두 곳에 보여도 된다)
- 본문은 탭 줄과 경고 줄을 뺀 줄 수로 그린다. 맨 아래 문구(`message` · 옛 코드 알림)는 지금 그대로 맨 아래 줄이다
- `board.json`이 없을 때(`self.board is None`)도 탭 줄은 그린다. 수는 `?`다
- 아래 칸은 파일에 쓰지 않는다. 고른 탭과 넘겨 본 자리는 `Viewer` 안에만 둔다(R-1)
- 화면 줄은 모두 `Viewer.frame`의 거르는 한 곳을 지난다(R-8)

확인하는 법: 임시 폴더를 `SEAT_STATE_DIR`로 주고 `board.json`을 지어 넣은 뒤, 파이썬에서 `Viewer()`를 만들어 `reload()` → `key("tab")` → `frame(폭, 줄 수, now)`를 찍어 본다. `parse_keys(b"\x1b[Z")`가 새 키 이름을 내는지도 본다.

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 이 레포에 없다
- 새 테스트 파일이 없다(ADR-072)
- `key`에 `tab`을 두 번 넣으면 고른 탭이 상태판 → 지휘 대기 → 상태판으로 바뀌고, `left`를 넣으면 지휘 대기로 간다. 고른 탭 이름에만 뒤집기 · 굵게 신호가 있다(AC-1. 탭이 넷이 되는 것은 PR ③ 뒤에 본다)
- `parse_keys(b"\x1b[Z")`가 앞 탭으로 가는 키 이름을 낸다
- 첫 탭에서 `1`을 넣으면 스레드를 열려고 하고(스레드가 없으면 「열 스레드 없음」 문구), 지휘 대기 탭에서 `1`을 넣으면 문구가 안 바뀐다(AC-2)
- `dotfiles`에 멈춘 지 오래된 값을 넣은 `board.json`에서는 두 탭 모두 탭 줄 바로 아래에 「설정 자동 받기 멈춤 …」 한 줄이 있다. 값이 없으면 그 줄이 없다(AC-3)
- 폭 40칸에서도 탭 줄과 경고 줄이 폭을 넘지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`와 위 확인 명령을 돌려 봐도 된다(문법 검사이고, 이 레포에는 테스트 명령이 따로 없다).
2. 아키텍처 체크리스트 대조: `docs/plans/tab-2026-12-22/ARCHITECTURE.md`의 「경계·의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 `phases/tab-frame/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 전부 · `dotfiles/sync.sh` · `dotfiles/claude/**`를 고치지 않는다(R-12). 지휘 폴더의 실제 장부 · 원장을 읽지도 쓰지도 않는다. 확인은 임시 폴더의 지어낸 자료로만 한다.
- 이 레포는 공개돼 있다. 코드 주석 · 예시 · 커밋 글에 사람 이름 · 개인 컴퓨터의 실제 경로 · 실제 부탁 글을 쓰지 않는다. 예시는 지어낸다(예: 「쿠폰 만료 문구 고치기」).
- 이 step에 없는 탭(실수노트 · 사용량)과 위 상태판의 모양은 만들거나 바꾸지 않는다. 다음 PR이 한다.
