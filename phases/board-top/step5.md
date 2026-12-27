# Step 5: docs-top

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 · AC-2
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-1 · AC-2. 바뀐 화면과 글이 어긋나지 않게 한다

## 작업

- 바꿀 파일: dotfiles/README.md · dotfiles/herdr/seat/HERDR-CHECK.md · dotfiles/herdr/seat/seat.py(아래 작은 고침만)
- 먼저 작은 고침 하나(따로 커밋): `recent_lines`가 머지와 닫힘만 싣고, 마지막 여섯 줄이 아니라 마지막 40줄을 싣게 한다. 지금은 시작 · 깨움과 섞어 여섯 줄로 잘라서, 제목의 머지 수보다 줄이 적다. 시작 · 깨움 줄을 짓는 코드는 다른 곳이 안 쓰면 지운다. 시작 기록에서 트랙과 역할을 찾는 코드는 닫힘 줄이 쓰니 남긴다. `recent`의 꼴({at, text})은 그대로다. 그리는 쪽의 거름은 옛 board.json 때문에 남긴다
- 이름표의 말은 PRD 「상황별 동작」의 이름표 줄을 글자 그대로 쓴다. 화면의 글자만 바꾼다. board.json과 장부의 상태값 · 칸 이름은 바꾸지 않는다
- README 「상태판」: 위 칸의 차례 · 트랙의 차례 · 「칸 높이가 모자랄 때」 · 트랙 탭 · 할 일 탭 · 「내 차례」를 세는 법 · 별칭 표의 `sb` 줄을 앞 step의 화면대로 고친다. 빼는 차례는 PRD 「상황별 동작」 첫 줄과 같게 쓴다
- HERDR-CHECK: 위 칸 · 트랙 탭 · 할 일 탭의 통과 글(3 · 9 · 11 · 12 · 13 · 15 · 19 · 22 · 24 · 25번)을 읽고, 바뀐 화면과 다른 줄만 고친다. 안 고친 번호는 완료 메시지에 까닭을 적는다
- 옛 말(`다음에 열 일` · `높이 모자라 숨김` · `날짜 지남` · `답 기다림` · `일하는 중` · `쉬는 워크트리`)이 두 글과 `seat.py`에서 지금 화면과 다르게 남은 곳을 grep으로 찾는다

## Acceptance Criteria

- 오늘 머지 일곱과 닫힘 둘 사이에 시작과 깨움이 서른 줄 섞인 자료를 `recent_lines`에 넣고 할 일 탭을 그리면, 자리가 넉넉할 때 머지 일곱과 닫힘 둘이 다 보인다
- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- 검증 세션이 고친 글을 화면과 한 줄씩 견준다. 다른 줄이 0이다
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
