# Step 3: todo-tab

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-6 · AC-5(전체 계획과 머지한 일이 한 탭에만 있는 몫)
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · R-5 · R-8 · 「상세 설계」의 「할 일 탭」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `render_panel` · `_panel_turn` · `_panel_recent` · `_panel_vault` · `progress_rows` · `_progress_band` · `_now_steps` · `track_groups` · `TrackGroup.names`(step 2가 더한 것) · `render_checklists`와 그 도움 함수 · `TABS`

## 의도

- 채우는 수용 조건: AC-6 · AC-5(전체 계획과 머지한 일이 한 탭에만 있는 몫). 전체 계획과 머지한 일이 할 일 탭 한 곳에만 있게 한다

## 작업

- 맡는 쪽: 구현 세션
- 첫 탭의 이름을 「할 일」로 바꾼다. 절 차례는 내 차례 → 진행 → 오늘 → 볼트와 릴리스다
- 「진행」은 제목과 `끝/전체` → 막대 → `▶` 지금 단계의 이름 → 그 아래 도는 트랙마다 한 줄(이름 · 체크리스트의 끝난 수/전체 · `PR n · 단계`. 대기 트랙은 「대기」) → 「남음」 → 뒤 단계들의 이름을 「→」로 이은 한 줄 → 순서 밖 일이다. 도는 트랙이 없으면 「도는 트랙 없음」이다
- 「남음」은 지금 단계의 하위 줄 가운데 ✅가 아니고 도는 트랙에 이어지지 않은 것의 이름이다. 상태를 모르는 것(❔)은 이름 뒤에 「모름」을 붙인다. 폭을 넘으면 다음 줄로 접는다
- 도는 트랙은 `track_groups`에서, 끝난 수/전체는 그 트랙에 이어진 체크리스트에서 온다. 체크리스트가 없으면 수를 비운다. step 2의 체크리스트 고르기를 같이 쓴다
- 칸이 모자라면 「오늘」의 옛 줄부터 뺀다. 「내 차례」와 「진행」은 남긴다
- 이 탭에서 체크리스트 절을 뺀다. `render_checklists`와, 이제 아무도 안 부르는 도움 함수는 지운다. `_step_lines` · `_checklist_count` · `_checklist_name` · `_gauge` · `_gauge_color`는 step 5가 쓰니 남긴다
- 순서 파일이 없으면 「진행」이 없고, 못 읽었으면 「순서 모름」과 까닭이다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 세 상황을 81칸 × 32줄에 그려 AC-6의 Then이 맞다. 잘린 줄이 없다
- 막대의 칸 수와 「진행」의 전체 수가 같다
- 세 상황과 저장된 값의 복사본에서, 위 상태판에는 막대와 머지한 일이 없다
- `git grep -n 'render_checklists\|_checklist_layout\|_checklist_partial' -- dotfiles/herdr/seat/seat.py`가 0줄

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
