# Step 5: tracks-tab

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-7 · AC-8 · AC-9 · AC-5(체크리스트 단계가 한 탭에만 있는 몫)
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · R-5 · R-8 · 「상세 설계」의 「트랙 탭」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `_draw_tracks_tab` · `_away_unknown` · `_tracks_count` · `_track_head` · `_pane_line` · `_reasons` · `_step_lines` · `_checklist_count` · `_checklist_name` · `_worktree_cells` · `_worktree_body` · `_fetched_text` · `_worktree_groups` · `_draw_worktree_tab` · `pick_checklists` · `TABS` · step 4가 만든 목록 틀

## 의도

- 채우는 수용 조건: AC-7 · AC-8 · AC-9 · AC-5(체크리스트 단계가 한 탭에만 있는 몫). 트랙마다 단계 · 세션 · 폴더를 한 묶음으로 보고, 워크트리 탭을 없앤다

## 작업

- 맡는 쪽: 구현 세션
- `TABS`를 할 일 · 트랙 · 지휘 대기 · 실수노트 · 메모리 · 사용량 여섯으로 한다. 워크트리 탭과, 이제 아무도 안 부르는 함수를 지운다
- 트랙 묶음의 이름 줄: 펴짐 표시(`▾` · `▸`) · 이름 · `PR n · 단계` · 막대 · 끝난 수/전체 · 오른쪽 끝에 짧은 이름. 대기 트랙은 짧은 이름 자리에 「대기 n시간」, 급한 트랙은 급한 까닭이다. 체크리스트가 없으면 막대와 수를 비운다. `_track_head`의 끝 글(칸 없음 · 장부 이름 못 찾음 · 머지 안 된 PR · 할 일 모름)이 있으면 편 줄의 맨 위에 둔다
- 편 줄의 차례: 단계 줄들(`_step_lines`. 그만둔 줄도 지금처럼 보인다) → 승인한 설계서가 있으면 `n 설계서` 한 줄 → 「세션」 줄(칸마다 하나) → 막힌 까닭 → 「폴더」 줄. 이어진 체크리스트가 여럿이면 늦게 바뀐 것부터 모두 보이고, 둘째부터는 이름 줄을 앞에 둔다
- 설계서의 번호는 보이는 순서대로 1부터 9까지다. 화면 밖에 있는 줄의 번호로는 열리지 않게, `row_threads`의 그 자리를 `None`으로 둔다
- 「폴더」 줄: 폴더 이름 · 뒤처짐 n · 안 올림 n · 변경 n · 환경 파일이 다르면 파일 이름과 함께 · 서버 포트. 노란 값은 `_worktree_cells`가 준 색을 그대로 쓴다. 0과 「같음」은 빼도 된다(뒤처짐과 안 올림은 늘 보인다). 트랙의 폴더를 못 찾았으면 「폴더 모름」이다
- 트랙들 아래에 트랙 없는 체크리스트를 같은 틀의 줄로 둔다. 묶음 제목은 「트랙 없는 체크리스트」이고, 하나도 없으면 묶음이 없다. 하루 넘게 멈춘 것은 수만, 못 읽은 줄과 파일 수도 여기 적는다
- 맨 아래 「쉬는 워크트리 n」: `tracks`가 빈 워크트리의 줄이다. 이름 · 하는 일 · 뒤처짐 · 안 올림 · 환경 파일 · 서버를 지금 표의 열 폭 규칙(`_worktree_groups`)으로 그리고, 펴면 `_worktree_body`다. 지워도 되는 것은 흐리게 맨 아래에 둔다. 레포마다 이름과 받은 때를 한 번 적고 하루가 넘었으면 노랗다. 쉬는 것이 없는 레포도 받은 때가 하루를 넘었으면 적는다. 못 읽은 레포는 「모름」과 까닭이다. GitHub 조회가 실패했으면 「지워도 되는지 모름」을 적는다. 하나도 없으면 「없음」이다
- 저절로 펴는 것은 트랙과 트랙 없는 체크리스트의 줄뿐이다. 쉬는 워크트리는 사용자가 펼 때만 펴진다. 칸에 다 들어가는지도 트랙과 체크리스트만 편 모양으로 센다
- 두 트랙이 같은 폴더에서 돌아도 둘 다 그 폴더에 이어진다. `worktree_cell`이 받는 `works`의 열쇠를 폴더가 아니라 트랙으로 둔다
- `_away_unknown`의 알림은 지금처럼 맨 위에 둔다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 세 상황을 81칸 × 32줄에 그려 AC-7 · AC-8 · AC-9의 Then이 맞다
- 트랙 다섯에서 맨 앞만 펴져 있고, 둘째를 펴고 맨 앞을 접은 뒤 값을 새로 넣어도 그대로다
- 바꾸기 전 워크트리 탭에서 노란 값(뒤처짐 · 환경 파일 · 받은 때)마다 새 트랙 탭에 노란 값이 있다. 색 신호까지 견준다
- 저장된 값의 복사본과 40칸 폭에서도 예외가 없다
- `git grep -n '_draw_worktree_tab' -- dotfiles`가 0줄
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
- 이 step만의 멈춤 조건: 없음
