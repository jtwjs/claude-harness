# Step 9: break-each-spot

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 ~ AC-15
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-9 · 「테스트 전략」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py

## 의도

- 채우는 수용 조건: AC-1 ~ AC-15. 그림으로 한 확인이 정말 잡는지 본다. 만든 쪽이 자리를 고르면 빈 자리가 안 보인다

## 작업

- 맡는 쪽: 검증 세션
- `kind: "measure"`. 바꿀 파일이 없다
- 새 맥락의 에이전트가 PRD의 수용 조건과 `git diff`만 보고 망가뜨릴 자리를 고른다. 검증 세션은 자리를 더하거나 빼지 않는다
- 자리마다 `seat.py` 사본을 하나씩 바꿔 확인 도구(세 상황 · 저장된 값의 복사본 · 가짜 `plannotator` 한 바퀴)를 돌리고, 잡았는지 적는다. 못 잡은 자리는 확인 도구를 고치거나 까닭을 적는다
- `tdd: false` 사유: 재는 일이다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 그대로인 사본은 통과하고, 망가뜨린 사본의 수와 잡은 수가 `summary`에 있다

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
