# Step 5: rule-lines

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「코드 지도」의 `CLAUDE.md` · `dotfiles/CLAUDE.md` · 「테스트 전략」
- PRD 「결정」의 「규칙 글의 예외」 줄 · 「머지 전 실행」 줄

## 의도

- 채우는 수용 조건: AC-12. 규칙 글이 실제 검사와 같은 말을 하게 한다

## 작업

- 맡는 쪽: 검증 세션. 규칙 파일은 사용자가 이 세션에 직접 준 답으로만 고쳐서 구현 세션에 넘기지 않는다
- 시작 조건: 아래 둘째와 셋째 글에 사용자의 답이 와야 한다. 답이 없으면 `blocked`로 둔다. 다른 step은 기다리지 않는다. 답이 다른 글이면 그 글로 바꾼다
- 루트 `CLAUDE.md`(허락받음): 「sdd step은 모두 `tdd: false`(사유: ADR-072)다.」 뒤에 「 예외는 상태판이다. 밖을 바꾸는 곳(입력 줄에 글 넣기 · 폴더 신뢰 설정 · 메모리 노트 지우기)이나 그 앞의 판정을 고치면 `dotfiles/tests/test_seat.py`도 같이 고친다. 화면 모양은 시험하지 않는다.」를 붙인다
- 루트 `CLAUDE.md`(답 대기). 지금: 「이 스크립트는 훅 장면 모음(`scripts/hook-scenes.py`)과 PR 전 평소 검증을 차례로 돌리고, 둘 다 통과하면 머리 커밋에 `local-test` 체크를 올린다.」 새 글: 「이 스크립트는 훅 장면 모음(`scripts/hook-scenes.py`) · 상태판 시험(`dotfiles/tests/test_seat.py`, 상태판이 바뀐 PR만) · PR 전 평소 검증을 차례로 돌리고, 모두 통과하면 머리 커밋에 `local-test` 체크를 올린다.」
- `dotfiles/CLAUDE.md`(답 대기). 지금: 「(sync.sh 테스트 5개)」 새 글: 「(sync.sh 테스트와 상태판 테스트. 상태판이 바뀐 PR에서는 `scripts/local-verify.sh`도 상태판 테스트를 돌린다)」
- 판정하는 낱말: 「상태판이 바뀐 PR」은 step 3의 세 자리 가운데 하나라도 기준 브랜치와 다른 PR이다. 「밖을 바꾸는 곳」은 괄호 안의 셋이다
- `tdd: false` 사유: 글만 바뀐다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 바뀐 두 파일의 diff가 위 세 글자와 같다. 다른 줄은 그대로다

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
