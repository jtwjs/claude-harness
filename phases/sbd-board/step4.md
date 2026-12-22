# Step 4: real-screen

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/sbd-board-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-7 · 「상황별 동작」
- docs/plans/sbd-board-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-6 · 「코드 지도」 · 「테스트 전략」
- docs/plans/sbd-board-2026-12-22/screens.md: 「후」 화면(지어낸 자료로 그린 목표 꼴)
- .claude/rules/dotfiles-non-obvious-patterns.md: 「터미널 · 보안」 · 「터미널 화면」 줄. 첫 파일을 쓰기 전에 읽는다
- dotfiles/herdr/seat/seat.py: 「상태판의 줄」 · 「오른쪽 칸: 내 일과 지난 일」 절과 `bar_text`

## 의도

- 채우는 수용 조건: AC-1 ~ AC-7 — 고친 코드를 지어낸 모형과 실제 칸에서 돌려 화면으로 본다

## 작업

- 바꿀 파일: 없음(측정 전용)
- 지어낸 모형(트랙 둘 · 세션 셋 · 스레드 셋 · 같은 이름 체크리스트 둘 · 메모리 압박 단계 2)으로 기준 브랜치의 `seat.py`와 고친 `seat.py`의 `bar_text` · `render_board` · `render_panel`을 폭 110칸과 79칸에서 그려 견준다. 그리는 스크립트는 레포 밖 임시 폴더에 둔다
- 줄마다 `display_width`가 폭을 넘지 않는지 센다(색 신호를 뗀 글로). 메모리 압박 단계 1 · 4 · 없음, 트랙 칸 없음, 폭 40칸도 한 번씩 그린다
- 실제 환경: 임시 상태 폴더(`SEAT_STATE_DIR=$(mktemp -d)`)에서 `seat.py bar`를 부르고, 이 맥의 `read_memory()`가 `pressure`를 읽는지 본다. 실제 지휘 자리의 칸은 건드리지 않는다. 실제 칸의 화면은 머지 뒤 사용자가 본다(「사람이 볼 것」)
- `bash scripts/syntax-check.sh` 출력을 남긴다
- `summary`에 실행한 명령과 결과를 적는다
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
