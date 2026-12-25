# Step 4: readme-guides

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · AC-13
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「코드 지도」의 `dotfiles/README.md` · 「배포와 롤백」

## 의도

- 채우는 수용 조건: AC-12 · AC-13. 사람이 언제 한 번 더 받고 언제 시험이 도는지 알게 한다. 수용 조건의 동작을 글로 맞추는 step이다

## 작업

- 바꿀 파일: `dotfiles/README.md`. 아래 두 줄만 줄째로 바꾼다
- 지금: 「- 동기화 목록(`sync.sh`의 `CONFIG_FILES`)을 바꾼 PR은 머지 뒤 `sync.sh`를 한 번 더 돌려야 깔린다. 처음 받는 동기화는 옛 목록으로 돌기 때문이다.」
- 새 글: 「- `sync.sh`가 바뀐 PR(동기화 목록 `CONFIG_FILES`를 바꾼 PR 포함)은 main에 다음 커밋이 올 때까지 옛 동작으로 남는다. 처음 받는 동기화는 옛 `sync.sh`로 돌고, 자동 받기는 새 커밋이 있을 때만 돌기 때문이다. 바로 받으려면 `sync.sh`를 한 번 더 돌린다.」
- 지금: 「- 테스트는 레포 최상위에서 `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'`로 돈다. sync.sh 테스트 5개다.」
- 새 글: 「- 테스트는 레포 최상위에서 `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'`로 돈다. sync.sh 테스트와 상태판 테스트(`test_seat.py`)다. 상태판이 바뀐 PR에서는 `scripts/local-verify.sh`도 상태판 테스트를 돌린다.」
- `tdd: false` 사유: 글만 바뀐다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- `git diff --numstat` 의 `dotfiles/README.md`가 더한 줄 2 · 지운 줄 2다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. ARCHITECTURE의 경계 규칙과 `.claude/rules/`에 대 본다.
3. 결과는 검증 세션이 `phases/seat-tests/index.json`에 적는다: 성공 `completed` + `summary` · 상한을 넘으면 `error` + `error_message` · 막히면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 세션) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `dotfiles/herdr/seat/seat.py`를 고치지 않는다. `dotfiles/sync.sh`를 실제 홈에 돌리지 않는다. 고쳐야만 되면 멈추고 알린다.
- 사람 이름 · 홈 절대 경로 · 실제 노트나 설정의 글을 레포에 쓰지 않는다.
