# Step 2: reconcile-guide

화면 대조 글

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-3 · 14 · 18
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-3 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-3 · 14 · 18

## 작업

- `plugins/claude-harness/skills/sdd/references/design-reconcile.md`를 증거 → 판정 → 채점으로 고친다. 증거 표 · 판정 표 · 결과의 꼴은 스크립트가 읽는 꼴과 글자까지 같게 쓴다. 넘침을 재는 식을 한 줄로 적는다. 「현행」 탭을 「화면」 탭으로 바꾼다
- `plugins/claude-harness/skills/sdd/references/review.md`: 「미확인」을 마무리 보고로 넘기는 말
- `plugins/claude-harness/skills/sdd/SKILL.md`: 「현행 반영」의 이름
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 스크립트가 글에 적힌 틀을 그대로 읽는다 · `「현행」`이 이 글들에 0건

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
