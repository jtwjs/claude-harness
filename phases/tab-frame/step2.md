# Step 2: panel-first-tab

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/tab-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-26 · AC-27
- docs/plans/tab-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-8 · 「코드 지도」의 `dotfiles/herdr/seat/seat.py` (그리기 함수) · `dotfiles/herdr/seat/seat.py` (`Viewer` · `render_panel` · 키 처리) · 「상세 설계」의 「탭 틀과 키 (PR ①)」
- docs/plans/tab-2026-12-22/SCREENS.md: 「탭 1. 상태판 (아래 칸의 첫 탭)」 절만. 맨 위의 그림 읽는 법 몇 줄도 읽는다
- `dotfiles/herdr/seat/seat.py`: `render_panel` · `_panel_turn` · `render_checklists` · `_panel_recent` · `_panel_vault` · `_styled_head` · `_fit` · `_sgr` · `clip_ansi` · `safe_term`
- `.claude/rules/dotfiles-non-obvious-patterns.md`: 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-26 · AC-27 가운데 첫 탭의 「볼트와 릴리스」 묶음 — 첫 탭을 시안의 새 모양으로 바꾸고, 뒤 step의 탭들이 같이 쓸 그리기 함수를 만든다
- `tdd: false`. 사유: 이 레포에는 자동 테스트가 없다(하네스 레포 ADR-072). 새 테스트 파일을 만들지 않는다

## 작업

바꿀 파일은 `dotfiles/herdr/seat/seat.py` 하나다. 이 step은 탭 줄과 키를 만들지 않는다. 아래 칸은 아직 탭 없이 첫 탭만 그린다.

- 그리기 함수 한 벌을 `dotfiles/herdr/seat/seat.py` 안에 더한다. 입출력이 없는 함수다(글 → 글)
  - 묶음 제목 줄: 왼쪽에 제목과 수, 오른쪽에 덧붙는 글(지금 `_styled_head`를 쓰거나 넓힌다)
  - 막대: 값과 가장 큰 값을 받아 정한 폭의 막대 글을 낸다. 값이 0이면 빈 글이다
  - 칸 맞춤: 줄의 칸들을 폭에 맞춰 왼쪽 · 오른쪽으로 놓는다. 한글 폭은 지금 코드의 폭 세는 함수를 쓴다
  - 이름은 뒤 step(지휘 대기 · 실수노트 · 사용량 · 위 상태판)이 그대로 부를 수 있게 탭 이름을 넣지 않는다
- 첫 탭(`render_panel`)을 SCREENS.md 「탭 1. 상태판」의 모양으로 바꾼다
  - 묶음 차례: 「내 차례」 → 「체크리스트」 → 「오늘」 → (있을 때만) 「볼트와 릴리스」
  - 체크리스트: 막대와 「끝난 수/전체」, 끝난 줄 · 하는 중 줄 · 남은 것을 이은 한 줄
  - 「오늘」의 줄: 시각 · 종류 · 무슨 일 순이다. 트랙 이름 · PR 번호 · 걸린 시간은 오른쪽에 붙는다
  - 「볼트와 릴리스」(볼트에 올리지 않은 커밋 · 릴리스 대기 PR · 설정 자동 받기 줄 · gh 실패)는 지금처럼 「오늘」 아래에, 보일 것이 있을 때만 뜬다
- 지킬 것(지금 동작)
  - 칸보다 길 때 줄을 빼는 차례는 지금 `render_panel` 그대로다. 넘겨 보지 않는다
  - 숫자 키가 여는 줄과 스레드 id의 짝(`row_threads`)은 화면에 남은 줄만 돌려준다
  - 못 읽은 값은 0이나 「없음」이 아니라 지금처럼 `?` · 「모름」으로 보인다(R-4)
  - 바깥 글은 `Viewer.frame`의 거르는 한 곳(`clip_ansi(safe_term(…))`)을 지난다. 그 줄을 돌아가는 길을 만들지 않는다(R-8)
  - `render_panel`의 돌려주는 꼴 `(줄들, 숫자 키마다 스레드 id)`는 그대로 둔다

가린 샘플(`board.json`에서 이 step이 읽는 칸, 지어낸 것):

```json
{"at": 1798012800, "inbox": {"ok": true, "url": null}, "my_turn": [], "threads": [], "tracks": [],
 "checklists": null, "recent": [], "done_today": {"decisions": 4, "merges": 1},
 "vault": {"ahead": 2}, "harness": {"unreleased": 0, "installed": "0.0.0"},
 "dotfiles": {"behind": 0, "since": null}, "gh": {"ok": true, "last_ok": 1798012800}}
```

`checklists` · `recent` · `my_turn`의 안쪽 꼴은 `render_checklists` · `_panel_recent` · `_panel_turn`이 읽는 키를 코드에서 확인해 지어낸다.

확인하는 법: 파이썬에서 `dotfiles/herdr/seat/seat.py`를 모듈로 불러 `render_panel(model, 폭, 줄 수, now)`의 줄들을 찍어 본다(`python3 -c`로 `importlib`를 쓴다).

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. `verify.typecheck` · `verify.build`는 이 레포에 없다
- 새 테스트 파일이 없다(ADR-072)
- 체크리스트 하나(끝 1 · 하는 중 1 · 남은 것 3)와 오늘 일 셋이 든 `board.json`으로 그리면 「내 차례 → 체크리스트 → 오늘」 순서이고, 체크리스트에 막대와 「1/5」가 있다(AC-26)
- `vault.ahead`가 2인 `board.json`에서는 「오늘」 아래에 「볼트와 릴리스」 묶음이 있고, 0이고 다른 줄도 없으면 묶음이 없다(AC-27의 첫 탭 몫)
- 폭 100칸과 50칸에서 어느 줄도 폭을 넘지 않는다(줄마다 보이는 칸 수를 세어 확인)
- 줄 수를 6으로 줄여도 줄 수가 6을 넘지 않고, 숫자 키 안내 줄과 `row_threads`의 길이가 화면에 남은 스레드 줄 수와 같다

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
