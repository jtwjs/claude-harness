# Step 1: front-kits-check

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-13
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「상세 설계」
- scripts/front-kits-check.py
- scripts/hook-scenes.py
- .github/workflows/kits.yml

## 의도

- 채우는 수용 조건: AC-13

## 작업

- `scripts/hook-scenes.py`의 웹 틀 견주기를 새 스크립트로 옮기고 거기서 불러 쓴다
- `kits.yml`에 잡을 더하고 `ci-gate`의 `needs`와 `on.push.paths`에 넣는다. PR 이벤트 이름은 쓰지 않는다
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
