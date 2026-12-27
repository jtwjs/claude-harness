# Step 4: todo-tab

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/dotfiles-board-view-2026-12-27/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-8 · AC-14
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」 전부 · 「코드 지도」의 이 step 함수 · 「상세 설계」
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-8 · AC-14. 내가 답할 것과 남은 순서만 본다

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py
- 이름표의 말은 PRD 「상황별 동작」의 이름표 줄을 글자 그대로 쓴다. 화면의 글자만 바꾼다. board.json과 장부의 상태값 · 칸 이름은 바꾸지 않는다
- 차례: 내 차례 → 남은 순서 → 오늘 한 일 → 볼트와 릴리스(지금 있는 것. 0이면 없다)
- 내 차례: 지금의 줄과 숫자 키를 그대로 쓴다. 없으면 「없음」이다
- 남은 순서: `progress`에서 안 끝난 단계. 단계마다 표시(● 지금 · ○ 남음 · ❔ 모름)와 이름, 지금 단계는 끝/전체와 안 끝난 하위 줄을 들여 쓴다. 넓은 칸은 이름 뒤에 할 일을 흐리게 쓴다. 순서 밖 일은 「그 밖」 한 줄로 맨 뒤에 쓴다. 막대와 도는 트랙 줄은 위 칸에 있으니 뺀다
- 오늘 한 일: `recent`에서 머지와 끝낸 일만 쓴다. 시작 · 깨움을 빼는 일은 그리는 쪽에서 한다. 넓은 칸은 PR 번호를 오른쪽에 둔다
- 안 쓰게 된 `_panel_progress`의 막대와 `_progress_tracks`는 지운다. 위 칸이 쓰는 `_progress_band`는 남긴다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`.claude/harness.json`의 `verify.test`)
- 내 차례 하나 · 남은 단계 둘 · 오늘 머지 · 시작 · 깨움이 있는 자료를 79x30과 50x20으로 그리면 차례가 위와 같고 막대 · 시작 · 깨움 줄이 없다
- 위 칸 · 할 일 탭 · 탭 줄의 「내 차례」 수가 같다
- 숫자 키가 여는 스레드가 화면의 번호와 맞는다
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
