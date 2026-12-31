# Step 1: canvas-source

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 2」의 「1. `design-brief.md` §4」 · 「2. 다른 글」만

## 의도

- 캔버스의 원본을 발행한 캔버스 하나로 정하고, 다른 글은 `design-brief.md` §4만 가리키게 한다. 세션이 레포의 낡은 사본을 원본으로 읽거나 사람이 고친 캔버스를 덮는 일을 막는다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). 글만 바뀐다.

## 작업

- 설계서 1절과 2절의 표에 있는 새 글자를 그대로 넣는다. 고칠 파일: `plugins/claude-harness/skills/sdd/references/`의 `design-brief.md` · `design-critique.md` · `design-reconcile.md` · `design-reference.md` · `plan.md` · `review.md`, `plugins/claude-harness/skills/sdd/SKILL.md`, `plugins/claude-harness/templates/.gitignore.append`, `dotfiles/.gitignore`, 루트 `.gitignore`
- 같은 말을 하는 줄이라 한 step에 둔다. 찾은 글자: `레포 캔버스` · `design/canvas` · `캔버스 소스` · `원격` + `canvas.json`

## Acceptance Criteria

- `git grep -nE '레포 캔버스|\*\*정본은 레포|보관 탭은 두지|원격 .canvas.json|버전관리하는 자산이다|Ref-\*\.dc\.html' -- . ':!docs/plans' ':!phases'`가 0줄이다(고치기 전 15줄 이상)
- `git check-ignore -q .claude/design/canvas/x.dc.html`이 루트와 `dotfiles/`에서 종료 0이다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-canvas/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
