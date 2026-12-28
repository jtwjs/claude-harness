# Step 4: late-herdr-answer

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-fix-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-17, AC-18
- docs/plans/plugin-fix-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「상세 설계」
- dotfiles/herdr/seat/seat.py
- dotfiles/tests/test_seat.py

## 의도

- 채우는 수용 조건: AC-17, AC-18

## 작업

- 늦은 답이면 넣으려던 글 · 시각 · 확인되면 할 일을 들고, 다음 판정 앞에서 대화 기록을 본다
- 넣는 세 곳이 같은 함수를 쓴다
- 시험 머리 글의 「timeout은 시험하지 않는다」를 지운다
- 테스트: `tdd: false`(사유: ADR-072). 다만 상태판의 판정이라 `dotfiles/tests/test_seat.py`에 시험을 더한다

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
