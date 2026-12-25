# Step 1: progress-count

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-6(수를 맞추는 몫)
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-8 · 「상세 설계」의 「진행 숫자」 · 「기술 결정」의 「진행 숫자 세는 법」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `parse_progress` · `_link_titles` · `_table_cells` · `conductor_progress`

## 의도

- 채우는 수용 조건: AC-6(수를 맞추는 몫). 전체 수 · 막대 칸 수 · 끝난 수가 한 목록에서 나오게 한다

## 작업

- 맡는 쪽: 구현 세션
- 하위 줄로 읽는 꼴을 `6b`에서 `6b` · `6e-2`로 넓힌다. 둘 다 앞 숫자의 묶음에 들어간다
- step마다 두던 `count`를 없앤다. `total`은 `steps`의 개수, `done`은 모든 칸이 ✅인 step의 개수다. 숫자로 시작하지 않는 순서는 지금처럼 `side`다
- 이름 있는 `2~7`은 칸 하나라서 하나로 센다. 이름 없는 `2~7`은 지금처럼 칸 여섯이다
- 칸(`cell`)과 하위 줄(`parts`)에 `"todo"`를 더한다: 「할 일」 칸의 글에서 `[[노트|보일 글]]`은 보일 글로, `[[노트]]`는 노트 이름으로 바꾼 맨글이다. 다음 step이 쓴다
- `parse_progress`의 설명 글을 새 규칙에 맞춘다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 지어낸 순서 표(숫자 순서 · 이름 있는 `2~7` · 이름 없는 `3~5` · `6b` · `6e-2` · 같은 순서 값 둘 · `D1`)를 `parse_progress`에 넣으면 `total == len(steps)`이고, `done`이 모든 칸이 ✅인 step 수와 같다
- `6b`와 `6e-2`가 `parts` 두 개인 칸 하나가 된다
- `git grep -n '"count"' -- dotfiles/herdr/seat/seat.py`에 진행 숫자의 `count`가 없다(트랙 이름 줄의 열 폭 `count`는 다른 것이다)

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
