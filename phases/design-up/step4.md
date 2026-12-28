# Step 4: critique-guide

시안 평가 글

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-9
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-9

## 작업

- `plugins/claude-harness/skills/sdd/references/design-critique.md`: 평가자 입력에서 지난 발견 · 체크포인트 · 결정 로그 · 코멘트 · 바꾸기 전 보드를 뺀다. 평가 뒤에 견준다. 접근성은 최종 회차에만. 승인 뒤 접근성을 안 봤으면 한 번 본다
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 「현행」 0건

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
