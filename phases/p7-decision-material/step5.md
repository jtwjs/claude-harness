# Step 5: reviewer-docs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p7-decision-material-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-12
- docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · 「코드 지도」의 `plugins/claude-harness/agents/code-reviewer.md` · `plugins/claude-harness/agents/design-reviewer.md` · `plugins/claude-harness/skills/sdd/references/review-criteria.md` · 「상세 설계」
- docs/plans/p7-decision-material-2026-12-23/ADR.md: ADR-115의 「닫힌 까닭을 넘기는 길」 · 「닫힌 까닭의 종류」 행
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step만)

## 의도

- 채우는 수용 조건: AC-6 · AC-12

## 작업

- 세 파일만 고친다. 있는 줄에 더하고 새 줄은 닫힌 까닭 줄 설명 하나씩만 둔다
- 「다」 · 「라」의 글자는 `docs/plans/p7-decision-material-2026-12-23/DESIGN-DOC.md` 「10. 상세 설계」 표의 그 행 「바꾼 뒤」다. 이 step은 그 표의 두 행만 연다
- 결과 줄 설명 아래에 닫힌 까닭 줄을 쓰는 법을 더한다: 꼴 · 번호는 대괄호 없이 · 낱말 셋의 뜻(이미 고쳐진 것은 고침, 등급이 과장된 것은 반박됨) · 모르면 그 번호를 쓰지 않는다 · `resolved`가 `-`면 줄을 쓰지 않는다
- `code-reviewer.md`의 검증 역할 2번(틀렸거나 이미 고쳐졌으면 · 등급이 과장됐으면)에 어느 낱말을 쓰는지 잇는다
- 글 리뷰어는 결과 줄을 쓰는 모드에서만 까닭 줄을 쓴다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `python3 scripts/hook-scenes.py` 종료 0(훅이나 장면을 고친 step)
- tdd: false — 이 레포는 테스트 파일을 두지 않는다(ADR-072)

## 검증 절차

1. 이 세션이 위 AC 명령을 실행한다.
2. `docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md`의 경계 규칙과 불변 규칙을 대조한다.
3. 결과를 `phases/p7-decision-material/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 맥의 실제 리뷰 장부와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 소유 경로 밖을 고쳐야 하면 멈추고 지휘에 보고한다.
