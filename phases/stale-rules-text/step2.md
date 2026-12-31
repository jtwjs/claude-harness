# Step 2: glossary-rename

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「4. `docs/terms.md` → `docs/glossary.md`」만

## 의도

- 같은 것을 부르는 이름이 둘(낱말 장 · 용어집)인 것을 하나로 한다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- `git mv plugins/claude-harness/docs/terms.md plugins/claude-harness/docs/glossary.md`. 제목은 `# 플러그인 용어집`
- 옛 이름이 쓰이는 곳(찾은 글자 `terms\.md` 7줄, `낱말 장` 2줄): `CLAUDE.md` · `README.md` · `plugins/claude-harness/docs/principles/write-for-agents.md`(10번 · 11번) · `plugins/claude-harness/docs/track-common.md` · `plugins/claude-harness/docs/worktrees.md` · `plugins/claude-harness/skills/conductor/references/dispatch.md` · `plugins/claude-harness/skills/sdd/SKILL.md`
- 표의 뜻은 고치지 않는다

## Acceptance Criteria

- `git grep -nE 'terms\.md|낱말 장' -- . ':!docs/plans' ':!phases'`의 출력이 0줄(지금 8줄)
- `git diff -M --stat`에서 `terms.md`가 이름 바꾸기로 보이고, 바뀐 줄은 제목 하나다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-text/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
