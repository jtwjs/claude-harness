# Step 6: late-promises-first

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-10 · AC-5(날짜 지난 약속이 한 탭에만 있는 몫)
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-4 · R-8 · 「상세 설계」의 「지휘 대기 탭」
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[터미널 · 보안]」 줄
- dotfiles/herdr/seat/seat.py: `_promises_group` · `_asks_group` · `_draw_waiting_tab` · `_fold_groups`

## 의도

- 채우는 수용 조건: AC-10 · AC-5(날짜 지난 약속이 한 탭에만 있는 몫). 날짜 지난 약속의 내용을 지휘 대기 탭 맨 위에서만 본다

## 작업

- 맡는 쪽: 구현 세션
- 장부 「날짜 지남」 항목을 「날짜 지남 n」 묶음으로 떼어 「남은 것」 화면의 맨 위에 둔다. 1부터 제목이 노랗다. 하나도 없으면 묶음이 없고, 그 칸을 못 읽었으면 묶음에 「모름」과 까닭이 있다
- 날짜 · 오늘 표시 · 색 · 편 글은 지금 그대로다. 「다시 확인하기로 한 것」에는 앞으로의 것과 날짜 없는 것의 수만 남는다
- 탭 이름의 수(남은 부탁)와 「끝난 것」 화면은 그대로다
- `tdd: false` 사유: 화면 모양은 시험하지 않는다(ADR-072 · CLAUDE.md 「검증」). 그린 화면으로 판정한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 지난 약속 둘 · 오늘 약속 하나 · 앞으로의 약속 둘 · 부탁 셋을 그리면 AC-10의 Then이 맞고, 약속마다 한 번씩만 나온다
- 저장된 값의 복사본에서 바꾸기 전 탭에 있던 줄이 모두 있다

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
