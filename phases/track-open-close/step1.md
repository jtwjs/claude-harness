# Step 1: ledger-names-and-cells

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1, AC-2, AC-8, AC-9, AC-10, AC-11
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-3, R-4 · 「상세 설계」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py
- scripts/hook-scenes.py

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-8, AC-9, AC-10, AC-11

## 작업

- `last_ended(rows, track)`: 그 이름으로 가장 늦게 닫힌 트랙이나 None. `cmd_add`가 트랙을 적기 전에 보고, 있으면 줄 번호와 닫은 날을 말하고 종료 2
- `running_tracks(rows)`: 열린 트랙을 도는 것과 멈춘 것으로 나눈다. 멈춘 것은 제목이 `대기: `로 시작하는 열린 부탁이 있는 트랙이다
- `build_state`에 「트랙 상한」 칸. `maxTracks`가 없으면 글에 줄이 없다
- 막힘은 `--track` 없이 적힌다. `_parse_row` · `check_track`도 받는다
- `retro_cells`: 「 · 막힌 지점」이 정확히 한 번이 아니면 종료 1
- `check_track`: 이름이 맞는 스레드가 있는데 트랙보다 먼저 연 것뿐이면 그 이름을 보인다
- 머리 글을 새 동작에 맞춘다
- 테스트: `tdd: false`(사유: ADR-072)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 위 수용 조건을 장면이나 직접 돌린 출력으로 확인

## 검증 절차

1. 위 명령을 돌린다
2. 불변 규칙과 견준다
3. `index.json`의 `status`와 `summary`를 적는다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 · `kits/**` 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래의 대화 기록 · 원장 · 설정을 읽지 않는다. 실제 장부의 글과 트랙 이름을 옮기지 않는다
