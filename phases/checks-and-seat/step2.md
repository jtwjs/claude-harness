# Step 2: declined-ops-and-gaps

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-14, AC-16
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「상세 설계」
- plugins/claude-harness/skills/harness-doctor/scripts/doctor.py
- plugins/claude-harness/scripts/rule_index.py

## 의도

- 채우는 수용 조건: AC-14, AC-16

## 작업

- `ledgers`: 이번 버전에서 `operations.md`를 거절했으면 디자인 장부와 같은 글
- `gaps`: 장부의 `paths:`가 닿는 파일은 안 닿음으로 세지 않는다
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
