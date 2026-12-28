# Step 3: brief-guide

시안 그리기 글과 레퍼런스 글

## 읽어야 할 파일

- CLAUDE.md · .claude/rules/non-obvious-patterns.md
- docs/plans/design-up-2026-12-28/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」의 AC-5 · 8 · 12 · 13 · 20
- docs/plans/design-up-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-6 · 「코드 지도」 · 「상세 설계」

## 의도

- 채우는 수용 조건: AC-5 · 8 · 12 · 13 · 20

## 작업

- `plugins/claude-harness/skills/sdd/references/design-brief.md`: 배치 그림 · 화면 종류 · 값을 믿을 수 있는지 네 행 · 한계 데이터 · 탭 다섯 · 넣을 자리 · `화면 크기:` 줄 · 전이표의 꼴
- `plugins/claude-harness/skills/sdd/references/design-reference.md`를 새로 만든다. 여는 조건은 시안 그리기 글에 한 줄로 둔다
- `plugins/claude-harness/templates/.gitignore.append`에 `.claude/design/canvas/Ref-*.dc.html` 한 줄
- `plugins/claude-harness/skills/sdd/references/nielsen-heuristics.md` 빠른 진단에서 버튼 이름과 대비를 빼고 「10문」을 고친다
- `tdd: false` 사유: ADR-072(플러그인에 테스트를 새로 쓰지 않는다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 「접근성」 · 「a11y」 · 「현행」이 두 글에 0건

## 금지사항

- hook 우회 · 요청 범위 밖 수정 금지. 소유 경로 밖은 허락받은 두 줄뿐이다
- 공개 레포에 사람 이름 · 개인 프로젝트 이름 · 고른 까닭의 출처를 쓰지 않는다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
