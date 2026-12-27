# Step 9: track-legend

## 읽어야 할 파일

- CLAUDE.md
- dotfiles/CLAUDE.md
- .claude/rules/dotfiles-non-obvious-patterns.md: 첫 파일을 고치기 전에 읽는다
- docs/plans/dotfiles-board-view-2026-12-27/ARCHITECTURE.md: 「불변 규칙」만

## 의도

- 위 칸에서 트랙 줄의 맨 앞이 역할(워크트리의 역할)임을 처음 보는 사람도 안다. 화면만 읽힌 에이전트가 그 자리를 트랙 이름으로 읽었다(지휘 결정, 2026-12-27)

## 작업

- 바꿀 파일: dotfiles/herdr/seat/seat.py · dotfiles/README.md · dotfiles/herdr/seat/HERDR-CHECK.md
- 위 칸의 「일하는 트랙 N」 제목 줄에 흐린 글씨로 「역할 · 하는 일」을 더한다. 대기 수가 있으면 그 뒤에 온다
- 새 줄을 만들지 않는다. 폭이 모자라면 이 안내부터 뺀다. 「숨김: …」과 같이 못 들어가면 「숨김: …」을 남긴다. 안내는 잘라서 보이지 않는다
- 트랙이 없거나 모름이면 붙이지 않는다
- 트랙 탭에 트랙 수를 말하는 제목 줄이 있으면 같게 한다. 없으면 그대로 두고 없다고 알린다
- README와 HERDR-CHECK에서 그 제목 줄을 말하는 곳에 안내를 한 번씩 적는다

## Acceptance Criteria

- 폭 110 · 79 · 49에서 안내가 보인다. 안 들어가는 폭에서는 안내만 없고 제목의 수가 남는다. 폭 넘침 0
- 안내가 있을 때와 없을 때 위 칸의 줄 수가 같다
- 검증 세션이 새 에이전트에게 고친 화면을 같은 물음으로 한 번 읽힌다. 또 틀리면 고치지 않고 지휘에 보고한다
- `tdd: false`. 사유: ADR-072(화면 모양은 시험하지 않는다)

## 검증 절차

1. 검증 세션이 `bash scripts/syntax-check.sh`와 `dotfiles/tests/test_seat.py`를 돌리고 지어낸 자료로 그려 본다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/board-tabs/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(`dotfiles/tests/**`는 검증 세션이 고친다) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 깔린 `~/.config/herdr/seat/seat.py`를 고치지 않는다. 떠 있는 상태판을 끄거나 다시 띄우지 않는다. `~/.local/state/herdr-seat/`를 읽거나 쓰지 않는다. 그려 볼 때는 지어낸 자료로 그리는 함수를 바로 부른다.
- 이 레포는 공개다. 실제 할 일 이름 · 노트 이름 · 세션 이름 · 사람 이름 · 홈 경로를 코드, 주석, 커밋 메시지에 넣지 않는다.
- `plugins/**`를 고치지 않는다.
