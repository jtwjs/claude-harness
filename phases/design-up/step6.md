# Step 6: ledger-template

디자인 장부 틀과 초기 설정 한 줄

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-5
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-7 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-5

## 작업

- 사용자의 허락을 질문함으로 받은 뒤에만 시작한다. 허락 전에는 blocked다
- `plugins/claude-harness/templates/stacks/design/ledger/design.md` 세 곳 · `checkpoints.md` 한 곳. 글자는 설계서 「장부 틀에서 바뀔 줄」 표 그대로다
- `plugins/claude-harness/skills/harness-init/SKILL.md` 한 줄에서 「접근성 · 」만 뺀다
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장부 틀에 「접근성」 0건. 다른 줄은 바뀌지 않는다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
