# Step 7: docs-tabs

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-10 · AC-15 · AC-16 · AC-17
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-10 · AC-15 · AC-16 · AC-17. 바뀐 화면과 손 확인 목록이 맞는다

## 작업

- 바꿀 파일: dotfiles/README.md · dotfiles/herdr/seat/HERDR-CHECK.md
- 이름표의 말은 PRD 「상황별 동작」의 이름표 줄을 글자 그대로 쓴다. 화면의 글자만 바꾼다. board.json과 장부의 상태값 · 칸 이름은 바꾸지 않는다
- README 「상태판」의 지휘 대기 · 실수노트 · 메모리 · 사용량 탭 줄과 키 줄을 고친다. 한글 입력 상태에서도 글쇠가 먹는다고 적는다
- 위 칸의 「막힘」 줄에 역할이 붙는 것(넓은 칸만)을 README와 HERDR-CHECK 15번에 적는다. 좁은 칸의 키 안내와 탭 줄이 바뀐 것도 맞춘다
- HERDR-CHECK 16 · 17 · 18 · 20 · 21번의 통과 글을 바뀐 화면에 맞춘다
- HERDR-CHECK 5번의 준비 줄에 step 6의 `summary`에 적힌 순서를 옮긴다: 가짜 칸을 만드는 순서 · 입력창의 꼴 · 다시 깨우게 하는 법. `summary`에 없는 것은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- 검증 세션이 고친 글을 화면과 한 줄씩 견준다. 다른 줄이 0이다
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
