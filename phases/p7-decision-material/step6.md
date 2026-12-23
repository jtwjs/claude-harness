# Step 6: procedure-docs

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/p7-decision-material-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12
- docs/plans/p7-decision-material-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 없음 · 「코드 지도」의 `plugins/claude-harness/docs/principles/ask-questions.md` · `plugins/claude-harness/docs/track-common.md` · `plugins/claude-harness/skills/sdd/references/review.md` · `plugins/claude-harness/agents/root-cause-debugger.md` · `plugins/claude-harness/skills/conductor/references/decisions.md` · `plugins/claude-harness/skills/conductor/references/dispatch.md` · `plugins/claude-harness/docs/terms.md` · 「상세 설계」
- docs/plans/p7-decision-material-2026-12-23/ADR.md: 없음
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step만)

## 의도

- 채우는 수용 조건: AC-12

## 작업

- 「나」 · 「아」 · 「자」 · 「차」 · 「카」 · 「타」 · 「파」의 글자는 설계서 「10. 상세 설계」 표의 그 행 「바꾼 뒤」다. 이 step은 그 표의 일곱 행만 연다
- 있는 줄에 더한다. 새 줄은 「자」와 「파」 둘뿐이다
- `terms.md`에는 새 낱말(닫힌 까닭 줄 · 뒤처짐)이 플러그인 글에 나오면 한 줄씩 더한다
- `track-common.md`의 「소유 경로 밖」 줄을 고친 뒤, 같은 말을 따로 적은 글을 `grep -rn '소유 경로 밖' plugins/`로 찾아 줄마다 어긋나는지 본다. 고칠 곳이 소유 경로 밖이면 멈추고 보고한다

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
