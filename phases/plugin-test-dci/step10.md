# Step 10: canvas-tab-text

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · 30
- docs/plans/plugin-test-dci-2026-12-31/DESIGN-DOC.md: 「10. 상세 설계」의 표 가운데 아래 파일의 행. 승인된 글자가 여기에만 있다
- docs/plans/plugin-test-dci-2026-12-31/ARCHITECTURE.md: 「불변 규칙」 R-6
- `plugins/claude-harness/skills/sdd/SKILL.md` · `plugins/claude-harness/skills/sdd/references/design-brief.md` · `design-critique.md` · `design-reconcile.md`
- `.claude/rules/non-obvious-patterns.md`: `local-docs-report-frame-same-pr`. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-12 · 30 — 페이지 여럿이 한 탭에 묶이면 대조할 원본을 찾기 어렵다

## 작업

- 글자는 DESIGN-DOC.md 「10. 상세 설계」의 표에서 「바꾼 뒤」를 줄째로 옮긴다. 승인된 글자라 고치지 않는다. 바꿔야 할 것이 보이면 멈추고 검증 세션에 알린다(R-6)
- `plugins/claude-harness/skills/sdd/SKILL.md`: ③ REVIEW 행
- `plugins/claude-harness/skills/sdd/references/design-brief.md`: 화면 행 · `전체 흐름` 행 · 레포 캔버스 줄 · 「탭을 정한다」 줄
- `plugins/claude-harness/skills/sdd/references/design-critique.md`: 대상 줄
- `plugins/claude-harness/skills/sdd/references/design-reconcile.md`: 「코드 → 디자인」 행 · §3의 1 · 2
- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `git grep -nE '화면: <영역>|`화면`|「화면」 탭 반영|화면 탭에서' -- plugins/claude-harness/skills/sdd`가 0줄
- 옮긴 줄이 표의 「바꾼 뒤」와 글자까지 같다. 검증 세션이 견준다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
