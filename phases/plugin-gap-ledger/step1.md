# Step 1: ledger-state-cells

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-gap-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-8, AC-9
- docs/plans/plugin-gap-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-3, R-4, R-5 · 「상세 설계」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py · scripts/hook-scenes.py(장부 장면) · plugins/claude-harness/skills/conductor/scripts/tracks_status.py(tracks_of)

## 의도

- 채우는 수용 조건: AC-1, AC-8, AC-9 — 상태판과 지휘가 읽을 자료를 낸다

## 작업

- `read_misses`의 「원인」에 장치 날짜 · 놓인 자리를 더하고, `build_state`의 「실수」에 `막은 것`(ID · 원인 · 장치 날짜 · 놓인 자리 · 횟수)을 더한다. `items`의 칸과 뜻은 그대로다
- `read_session_names() -> list[str]`: `claude agents --json`(명령은 `CLAUDE_CONDUCTOR_CLAUDE`로 바꿔 끼움)의 이름만. 실패 · 꼴이 다름은 Stop
- `unlisted_sessions(names, rows, repos) -> list[str]`: PRD 「상황별 동작」의 세션 줄 셋대로 가른다. 대상 레포가 없으면 명령을 부르지 않는다
- 새 칸 「장부에 없는 세션」. 글 출력에는 있을 때와 모름일 때만 보인다
- 머리 docstring을 맞춘다
- 장면: 막은 것이 나오고 items에는 없음 · 장부에 없는 세션만 보임(있는 트랙 · 상주 · 조사 · 1회용 · 닫은 지 며칠 된 트랙은 안 보임) · 명령 실패면 그 줄만 모름. 지금 있는 `hks-seat-lines`도 진짜 claude를 부르지 않게 바꿔 끼운다
- `tdd: false` 사유: ADR-072. 이 레포에는 새 테스트 파일을 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py` 통과

## 검증 절차

1. 위 명령을 돌린다
2. ARCHITECTURE.md의 불변 규칙과 견준다
3. 결과를 `phases/plugin-gap-ledger/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
- 실제 원장의 글 · 사람 이름 · 실제 경로를 쓰지 않는다. 시험 자료는 지어서 쓴다
