# Step 7: version

버전 1.9.0

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 없음
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: 없음

## 작업

- `plugin.json` · `marketplace.json` · `.claude/harness.json`의 버전을 1.9.0으로 올린다
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 세 곳이 같다

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
