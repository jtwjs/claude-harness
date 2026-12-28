# Step 1: capture-check

증거 검사 스크립트

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-1 ~ 4 · 11 · 14 ~ 17 · 19
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-1 ~ 4 · 11 · 14 ~ 17 · 19

## 작업

- `plugins/claude-harness/skills/sdd/scripts/capture_check.py`를 새로 만든다. `python3 capture_check.py <브리프> <증거 표>` · 종료 0 · 1 · 2
- 읽는 꼴과 종료 코드는 ARCHITECTURE 「상세 설계」대로다. 읽기만 한다
- 파일 머리에 쓰는 법 · 읽는 꼴 · 못 잡는 것을 적는다
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 임시 레포에서 장면마다 출력과 종료 코드를 본다. 테스트 파일은 만들지 않는다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
