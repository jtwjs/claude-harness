# Step 4: memory-tab

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-16 · AC-19
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-16 · AC-19. 무엇을 기억하는지 제목으로 안다

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py
- 이름표의 말은 PRD 「상황별 동작」의 이름표 줄을 글자 그대로 쓴다. 화면의 글자만 바꾼다. board.json과 장부의 상태값 · 칸 이름은 바꾸지 않는다
- `note_head`: 머리의 `description`을 같이 읽는다. 바깥 글이라 제어 글자를 지우고 200자에서 자른다. 4096바이트 안에 머리가 안 닫히면 지금처럼 없는 것이다. `scan_memory`가 노트마다 싣는다
- 노트 줄의 이름: 설명 → 색인의 제목 → 파일 이름. 옛 board.json에 값이 없으면 지금 이름이다
- 프로젝트 칸의 ● 를 없애고, 오래된 노트가 있는 프로젝트 아래에 「60일 지남 N」 한 줄을 쓴다. 그 줄은 고를 수 없다
- 고른 노트의 머리: 첫 줄은 설명, 둘째 줄은 종류 · 고친 날 · 파일 이름이다. 지울 때 묻는 글에는 지금처럼 `title`을 쓴다
- 높이 6 ~ 8의 문서 층: 머리와 빈 줄을 줄여 내용을 한 줄 이상 보인다
- 지우기의 판정(`_ask` · `_trash` · `trash_note`)은 고치지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- 설명이 있는 노트 · 없는 노트 · 61일 된 노트로 AC-16을 확인한다. 높이 6 · 7 · 8에서 문서 층에 내용이 있다
- `test_seat.py` 통과(검증 세션이 돌린다)
- 설명에 `\x1b[2J`와 `\x9b2J`를 넣어도 그린 글에 없다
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
