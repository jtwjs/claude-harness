# Step 5: usage-tab

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-17
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-17. 무엇을 바꾸면 덜 쓰는지 먼저 본다

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py
- 이름표의 말은 PRD 「상황별 동작」의 이름표 줄을 글자 그대로 쓴다. 화면의 글자만 바꾼다. board.json과 장부의 상태값 · 칸 이름은 바꾸지 않는다
- 묶음 차례: 살펴볼 것 → 얼마나 썼나 → 어디에 썼나 → 문제없는 것 → 못 읽은 것
- 살펴볼 것 하나는 세 줄이다: 해 볼 것(굵게) · 까닭과 두 기간의 값(「그 전 → 최근 7일」) · 많은 세션
- 많은 세션: 이름이 같으면 횟수를 더해 한 번만 쓰고 「(대화 N개)」를 붙인다. 많은 것이 앞이다. 플러그인이 준 것만 더한다
- 견줄 그 전 기간이 없을 때와 살펴볼 것이 없을 때의 글은 지금 것을 쓴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- 같은 이름의 대화가 둘 있는 자료를 79x30과 50x20으로 그리면 AC-17과 같다
- 그 전 기간이 없는 자료와 살펴볼 것이 없는 자료에서 예외가 없다
- `tdd: false`. 사유: ADR-072(이 레포는 새 테스트를 쓰지 않는다. 상태판에서 밖을 바꾸는 곳과 그 앞의 판정만 예외)

## 검증 절차

1. 검증 세션이 위 명령을 실행하고, 위에 적은 확인을 지어낸 자료로 한다. 구현 세션은 테스트를 돌리지 않는다. `bash scripts/syntax-check.sh`와 직접 그려 보기는 해도 된다.
2. ARCHITECTURE 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/board-tabs/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`dotfiles/tests/**`는 검증 세션이 고친다) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 깔린 `~/.config/herdr/seat/seat.py`를 고치지 않는다. 떠 있는 상태판을 끄거나 다시 띄우지 않는다. `~/.local/state/herdr-seat/`를 읽거나 쓰지 않는다. 그려 볼 때는 지어낸 자료로 그리는 함수를 바로 부른다.
- 이 레포는 공개다. 실제 할 일 이름 · 노트 이름 · 세션 이름 · 사람 이름 · 홈 경로를 코드, 주석, 커밋 메시지에 넣지 않는다.
- `plugins/**`를 고치지 않는다.
