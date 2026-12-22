# Step 1: board-labels

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/sbd-board-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4 · 「상황별 동작」
- docs/plans/sbd-board-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-6 · 「코드 지도」 · 「상세 설계」의 「모형에 더하는 값」(`machine.memory.pressure`) · 「메모리 모자람 기준」 · 「이름표 낱말」 · 「트랙 칸 표의 열 머리」 · 「지휘 줄의 메모리」
- docs/plans/sbd-board-2026-12-22/screens.md: 「후」 화면(지어낸 자료로 그린 목표 꼴)
- .claude/rules/dotfiles-non-obvious-patterns.md: 「터미널 · 보안」 · 「터미널 화면」 줄. 첫 파일을 쓰기 전에 읽는다
- dotfiles/herdr/seat/seat.py: 「상태판의 줄」 · 「오른쪽 칸: 내 일과 지난 일」 절과 `bar_text`

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 — 탭 줄과 상태판(위 칸)의 글과 꼴을 바꾸는 묶음이다

## 작업

- 바꿀 파일: `dotfiles/herdr/seat/seat.py` 하나
- `read_memory() -> dict`: 돌려주는 값에 `pressure`(정수, 못 읽으면 `None`)를 더한다. `swap_mb`는 지우지 않는다
- `_bar_machine(model) -> List[str]` · `bar_text(model, now) -> str`: 「깨움」 · 「스왑」 조각을 빼고 메모리 모자람 글을 맨 앞 조각으로 둔다. `bar_text`는 `wakes`가 없어도 「seat -」로 떨어지지 않는다. 「내 차례 n」의 세는 법은 이 step에서 바꾸지 않는다(다음 step)
- `progress_rows(progress, width) -> List[Row]`: 「진행:」 줄과 「남은 단계:」 줄을 나누고 「순서 밖 일:」 이름표를 쓴다. 줄의 차례 값(`ROW_BAND` · `ROW_STEPS`)은 그대로다
- `_ledger_rows(...)`: 부탁 줄과 다시 재기로 한 것 줄을 따로 낸다. 못 읽은 칸의 「… 모름 (이유)」는 새 이름표로 쓴다
- `_pane_line(t, width) -> str`: 표 한 줄로 그린다. 열 머리 줄을 만드는 함수를 더하고 `_board_rows`가 트랙 칸이 있을 때 트랙들 맨 위에 한 번 넣는다. 승인 창 칸의 빨강은 그대로다
- `_hidden_text` · `fit_rows`: 이름이 빈 줄(열 머리)이 빠져도 「높이 모자라 숨김」에 빈 이름이나 빈 글이 나오지 않는다
- `_conductor_line(model, width) -> str`: 「메모리: 지휘 nG · 트랙 세션 n개 nG」. `week_text` · `USAGE_OLD_S` · `use_text`는 부르는 곳이 없어지면 지운다. `read_usage`와 모형의 `usage`는 둔다
- 이 파일의 다른 훅 · 깨움 판정 · 장부 읽기 · 사이드바 글(`sidebar_step`)은 건드리지 않는다
- 「알아 두지 않으면 어기게 되는 것」에서: 「커밋하기 전에 더한 줄을 확인하고, 사람 이름 · 개인 컴퓨터의 실제 경로 · 실제 지휘 자리나 세컨드브레인의 내용을 뺀다.」

## Acceptance Criteria

- `.claude/harness.json`의 `verify.typecheck`: 비어 있다(이 레포에는 타입 검사가 없다)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- tdd: false. 사유: 이 레포에는 테스트가 없다(ADR-072). 화면은 마지막 step(`real-screen`)이 지어낸 모형으로 그려 본다

## 검증 절차

1. 이 세션이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/sbd-board-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」, `.claude/rules/`의 판정.
3. 결과를 `phases/sbd-board/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: `plugins/**` · 버전 파일 · 훅 · 장부 스크립트를 고쳐야 하면 blocked로 적고 지휘에 보고한다
