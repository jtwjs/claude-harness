# Step 8: guides

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-14(글의 몫)
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「코드 지도」 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/README.md: 상태판을 설명하는 절 · 높이가 모자랄 때의 차례 · 「진행과 끝난 일」 · 진행 숫자 표 · `sb` · `sv` 줄
- dotfiles/docs/glossary.md: 「상태판」 · 「보는 칸」 행
- dotfiles/herdr/seat/HERDR-CHECK.md: 전체
- dotfiles/herdr/seat/seat.py: step 1 ~ 7이 바꾼 함수(글은 코드가 실제로 하는 것에 맞춘다)

## 의도

- 채우는 수용 조건: AC-14(글의 몫). 새 화면을 설명하는 글이 옛 탭과 옛 칸을 말하지 않게 한다

## 작업

- 맡는 쪽: 구현 세션
- 세 글에서 옛 탭 이름 · 옛 칸 · 옛 차례를 새 화면에 맞춘다. 찾을 글자: `상태판 탭` · `워크트리 탭` · `탭 일곱` · `첫 탭` · `끝난 일` · `체크리스트` · `날짜 지남` · `진행` · `2+` · `2~7`. 새 화면에도 맞는 줄은 고치지 않는다
- README의 진행 숫자 표는 막대 한 칸이 하나라는 규칙으로 고치고 `6e-2`꼴을 더한다
- 손 확인 목록은 없어진 화면의 항목을 지우고, 남은 확인(예: 뒤처짐과 환경 파일의 노란색)은 새 자리의 항목으로 옮긴다. 열린 설계서를 세는 항목을 하나 더한다. 항목 번호를 가리키는 다른 글이 있으면 같이 맞춘다
- 플러그인 쪽 글(`plugins/**`)은 다른 작업의 파일이라 고치지 않는다. 옛 탭 이름이 있으면 경로와 줄을 보고한다
- `tdd: false` 사유: 글만 고친다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- `git grep -nE '워크트리 탭|탭 일곱|상태판 탭|끝난 일' -- dotfiles/README.md dotfiles/docs/glossary.md dotfiles/herdr`가 0줄
- 글에 적힌 탭 차례와 이름이 `TABS`와 같다
- 사람 이름 · 홈 절대 경로 · 실제 순서 파일의 글이 더해지지 않았다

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
