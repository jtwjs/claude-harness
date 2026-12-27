# Step 1: board-data

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3 · AC-4 · AC-8
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-8. 그리는 쪽이 쓸 역할을 싣고, 끝난 일이 지금 일로 나오지 않게 한다

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py
- `_scan_repo`: 줄마다 `role: Optional[str]`을 더한다. 정하는 법은 ARCHITECTURE 「상세 설계」의 「모으는 값」이다. 같은 레포의 줄을 다 모은 뒤 정한다. `_worktree_row`가 그 값을 board.json까지 넘기는지 본다
- `link_threads`가 돌려주는 값은 바꾸지 않는다. 오래 쉰 트랙을 깨울지의 판정이 같은 값을 쓴다. 폴더로만 이어진 스레드를 가를 때는 앞의 두 규칙(이름 · 브랜치)을 따로 물을 수 있게 규칙을 함수 밖으로 꺼내 같이 쓴다
- `pick_checklists`: 트랙에 폴더로만 이어졌고 단계가 하나 이상 있으며 모두 `_STEP_CLOSED`인 체크리스트를 뺀다. 이름이나 브랜치로 이어진 것과 단계가 없는 것은 지금처럼 둔다
- `_once`에서 `my_turn`에 `kind="doc"`를 더하는 두 곳(열린 화면에서 온 것, 스레드의 `doc`): 그 스레드가 끝났으면 더하지 않는다. 끝난 스레드의 뜻은 「모으는 값」에 있다. 판정은 함수 하나로 두고 두 곳이 같이 쓴다. `kind`가 `question` · `merge` · `blocked`인 것은 바꾸지 않는다. 스레드를 찾지 못한 열린 화면은 지금처럼 센다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- 지어낸 워크트리 줄(역할 · 임시 · phase · 이름 규칙에 안 맞는 폴더)에서 `role`이 역할 · 역할 · 역할 · `None`이다
- 단계가 모두 끝난 스레드 둘(하나만 열린 질문이 있음)에 설계서가 있을 때, 설계서가 세어지는 스레드는 질문이 있는 하나다
- 폴더로만 이어진 끝난 체크리스트는 빠지고, 이름으로 이어진 끝난 체크리스트는 남는다
- `link_threads`의 결과가 바꾸기 전과 같다. `test_seat.py`의 깨우기 시험이 통과한다(검증 세션이 돌린다)
- `tdd: false`. 사유: ADR-072(이 레포는 새 테스트를 쓰지 않는다. 상태판에서 밖을 바꾸는 곳과 그 앞의 판정만 예외)

## 검증 절차

1. 검증 세션이 위 명령을 실행하고, 위에 적은 확인을 지어낸 자료로 한다. 구현 세션은 테스트를 돌리지 않는다. `bash scripts/syntax-check.sh`와 직접 그려 보기는 해도 된다.
2. ARCHITECTURE 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/board-top/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`dotfiles/tests/**`는 검증 세션이 고친다) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 깔린 `~/.config/herdr/seat/seat.py`를 고치지 않는다. 떠 있는 상태판을 끄거나 다시 띄우지 않는다. `~/.local/state/herdr-seat/`를 읽거나 쓰지 않는다. 그려 볼 때는 지어낸 자료로 그리는 함수를 바로 부른다.
- 이 레포는 공개다. 실제 할 일 이름 · 노트 이름 · 세션 이름 · 사람 이름 · 홈 경로를 코드, 주석, 커밋 메시지에 넣지 않는다.
- `plugins/**`를 고치지 않는다.
