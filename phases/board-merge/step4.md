# Step 4: track-folders-and-folding

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-7 · AC-8(값과 목록 틀의 몫)
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-6 · R-8 · 「상태 관리」 · 「상세 설계」의 「트랙 탭」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `worktree_cell` · `_worktree_row` · `BoardLoop._once`의 `works` · `_Line` · `_Group` · `_ListView` · `_MemoryView`(`_ListView`를 쓰는 곳) · `Viewer.key` · `Viewer.frame`

## 의도

- 채우는 수용 조건: AC-7 · AC-8(값과 목록 틀의 몫). 트랙 탭이 쓸 값과 틀을 먼저 만든다. 화면은 step 5가 그린다

## 작업

- 맡는 쪽: 구현 세션
- `works`의 값을 (트랙 이름, 제목)으로 바꾸고, `worktree_cell`이 줄마다 그 폴더에서 도는 트랙 이름들을 `"tracks"` 목록으로 싣는다. 없으면 빈 목록이다. 제목을 모르는 트랙도 싣는다. 폴더 경로는 지금처럼 싣지 않는다
- `_ListView`가 여러 줄을 펼 수 있게 `opened`를 집합으로 바꾼다. 실수노트 · 메모리 · 지휘 대기 탭은 지금처럼 하나만 펴고, 다른 줄을 고르거나 고름을 풀 때의 동작도 그대로다
- `_Line`에 이미 그려 둔 편 줄들을 실을 자리를 더한다. 있으면 `body`를 접어 그리는 대신 그 줄들을 색까지 그대로 쓴다
- 트랙 탭이 쓸 목록 하나를 `_ListView`에서 만든다: 사용자가 → 나 ← 나 Enter로 바꾼 줄만 이름마다 기억하고, 나머지는 모두 폈을 때 칸에 다 들어가면 모두 펴고 아니면 맨 앞 줄만 편다. 값이 새로 와도 기억한 것은 그대로다. 줄이 없어지면 그 기억을 지운다
- 숫자 키는 지금 탭이 번호를 보였으면(`row_threads`가 비지 않았으면) 어느 탭에서나 듣는다. 탭을 바꾸면 `row_threads`를 바로 비워, 앞 탭의 번호로 스레드가 열리지 않게 한다. 메모리 탭의 키 처리는 그대로다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 지어낸 값으로 `worktree_cell`을 불러 트랙 폴더와 그 하위 폴더에서 도는 트랙이 모두 `tracks`에 있고, 다른 줄은 빈 목록이다
- 실수노트 · 메모리 · 지휘 대기 탭에 키(down · right · down · right · left · esc · pgdn)를 차례로 넣어 그린 화면이 바꾸기 전 `seat.py`와 같다. 검증 세션이 견준다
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
