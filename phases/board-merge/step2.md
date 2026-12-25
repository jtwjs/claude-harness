# Step 2: top-board

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · R-5 · R-8 · R-9 · 「상세 설계」의 「위 상태판」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `ROW_*` · `Row` · `fit_rows` · `_shrink` · `ledger_rows` · `_ledger_rows` · `_blocked_rows` · `TrackGroup` · `track_groups` · `_track_rows` · `done_rows` · `_machine_rows` · `render_board` · `_board_rows` · `_turn_count` · `pick_checklists`(항목의 `track` · `steps` · `updated_at`)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4. 위 상태판은 「지금」만 보인다. 세 상황이 22줄에 들어가는지를 여기서 먼저 확인한다

## 작업

- 맡는 쪽: 구현 세션
- 차례: 첫 줄 → 경고와 장부 알림 → 도는 트랙이 없는 막힌 일 → 일하는 트랙(없으면 「일하는 트랙 없음」과 「다음에 열 일」) → 이 맥
- 첫 줄은 `막힘 n  내 차례 n  날짜 지남 n`이고 오른쪽 끝에 `HH:MM 기준`이다. 0은 흐리게, 막힘은 1부터 빨갛게, 나머지 둘은 1부터 노랗게다. 한 번도 못 읽은 수는 「?」, 일부만 아는 수는 뒤에 「?」를 붙인다. `herdr`에 못 닿은 바퀴에도 이 줄이 있다
- 막힘 = 급한 트랙(`kind == "urgent"`) 가운데 까닭이 답 기다림(`WORD_USER`)이 아닌 것 + 장부 「막힌 것」 가운데 뜬 트랙에 이어지지 않은 것. 잇는 데 쓰게 `TrackGroup`에 그 트랙의 이름들 `names`를 더한다. 같은 일을 두 번 세지 않는다
- 내 차례는 이미 있는 `_turn_count`를 쓴다. 날짜 지남은 장부 「날짜 지남」 항목 수다. 그 내용은 여기서 그리지 않는다
- 도는 트랙이 없는 막힌 일은 글 · 기다린 시간을 한 줄씩 두 줄까지 보이고, 더 있으면 「외 n개」 한 줄이다. 줄이 모자라도 남긴다
- 일하는 트랙과 대기 트랙은 지금 모양을 그대로 쓴다. 칸 줄이 있는 트랙마다, 그 트랙에 이어진 단계 있는 체크리스트 가운데 `updated_at`이 가장 늦은 것에서 「지금」(`doing`의 첫 줄, 여럿이면 「외 n개」)과 「다음」(첫 `todo`)을 한 줄씩 칸 줄 아래에 보인다. 체크리스트가 없으면 두 줄 다 없고, `doing`이 없으면 「다음」만 있다
- 이 두 줄은 줄이 모자랄 때 빈 줄 다음으로 가장 먼저 빠진다. 아래 트랙부터, 한 트랙의 두 줄이 같이 빠진다. 빠져도 「높이 모자라 숨김」에 적지 않는다. 빈자리가 된 `ROW_PAST` 값을 새 이름으로 쓴다
- 다음에 열 일: 순서 파일의 칸을 차례로 펴서(하위 줄이 있으면 하위 줄마다) 아직 ✅가 아닌 첫 칸의 이름과 `todo`, 그다음 칸의 이름을 보인다. 순서 파일이 없으면 이 묶음이 없고, 못 읽었으면 「순서 모름」과 까닭이다. 모두 끝났으면 「모두 끝남」이다
- 남는 줄은 「이 맥」 바로 앞에 둬서 「이 맥」이 칸의 맨 아래에 온다. 높이를 안 준 때(`None`)는 넣지 않는다
- 지운다: `done_rows` · 모형의 `merged` 칸 · `_board_rows`가 부르던 `progress_rows` · `_ledger_rows`의 날짜 지남 줄. `progress_rows`와 `_progress_band`는 다음 step이 쓰니 남긴다. `_ledger_rows`의 다른 알림(장부 못 읽음 · 볼트에 덜 적음 · 못 읽은 줄 · 「모름」 줄)은 그대로다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 지어낸 값의 세 상황(적을 때 · 많을 때 · 없을 때)을 81칸 × 22줄에 그려 AC-1 ~ AC-4의 Then이 맞다. 잘린 줄이 없고 맨 아랫줄이 「이 맥」이다
- 같은 값을 12줄 · 8줄 · 40칸 폭으로 그려도 예외가 없고 첫 줄과 「이 맥」이 남는다
- `git grep -n 'done_rows' -- dotfiles`가 0줄
- `python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py'` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 실행하고 화면을 그린다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. 문법 검사와, 넘기는 글이 알려 준 그림 도구는 돌려도 된다.
2. ARCHITECTURE의 경계 규칙과 `.claude/rules/`에 대 본다.
3. 결과는 검증 세션이 `phases/board-merge/index.json`에 적는다: 성공 `completed` + `summary` · 상한을 넘으면 `error` + `error_message` · 막히면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 세션) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 켜진 상태판 · 실제 상태 폴더 · `dotfiles/sync.sh`를 건드리지 않는다. `seat.py board`와 `seat.py view`를 실제 홈에서 띄우지 않는다.
- 밖을 바꾸는 곳(입력 줄에 글 넣기 · 폴더 신뢰 설정 · 메모리 노트 지우기)과 그 앞의 판정을 고치지 않는다. 고쳐야만 되면 멈추고 알린다.
- 사람 이름 · 홈 절대 경로 · 실제 순서 파일이나 장부의 글을 레포에 쓰지 않는다.
- 이 step만의 멈춤 조건: 세 상황 가운데 하나라도 22줄에 안 들어가면 더 만들지 않고, 그린 화면과 함께 검증 세션에 알린다
