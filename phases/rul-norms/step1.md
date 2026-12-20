# Step 1: merge-guard-rule-scope

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/rul-2026-12-20/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/rul-2026-12-20/ARCHITECTURE.md: 「상세 설계」의 「머지 가드가 규칙 파일로 보는 것」
- docs/plans/rul-2026-12-20/ADR.md: D16
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/pr_merge_ok.py
- `.claude/rules/non-obvious-patterns.md`의 「머지 조건을 바꾸면」 줄

## 의도

- 채우는 수용 조건: AC-1. 지금은 스택 규칙만 바뀐 PR이 규칙 변경으로 안 잡혀, 사용자가 안 본 규칙이 깐 프로젝트에 퍼질 수 있다

## 작업

- `pr_merge_ok.py`의 `RULE_FILE`이 아래도 규칙 파일로 보게 한다. 지금 잡는 것은 그대로 둔다
  - `templates/stacks/` 아래 어느 깊이든 `rules/` 또는 `ledger/` 폴더에 있는 `.md`
  - `CLAUDE.md.tmpl`
- 같은 파일 머리 글의 조건 1에 넓힌 범위를 적는다. 다른 조건과 동작은 바꾸지 않는다
- 머지 조건을 따로 적은 글을 `grep -rnE '규칙 파일 변경 0|규칙 diff 없음|규칙 파일\(' plugins/claude-harness`로 찾는다. 「규칙 파일」이 무엇인지 풀어 쓴 줄만 새 범위에 맞춘다. 범위를 풀어 쓰지 않은 줄은 그대로 둔다
- `skills/conductor/references/decisions.md`의 「트랙이 머지」에는 규칙 파일의 범위를 괄호로 한 번 적는다: `CLAUDE.md` · `.claude/rules/` · 하네스 템플릿의 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 아래 경로로 `RULE_FILE.search`를 돌린 출력이 기대와 같다
  - 잡음: `CLAUDE.md` · `a/.claude/rules/x.md` · `plugins/claude-harness/templates/stacks/fe/rules/fsd.md` · `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md` · `plugins/claude-harness/templates/stacks/be/ledger/backend.md` · `plugins/claude-harness/templates/CLAUDE.md.tmpl`
  - 안 잡음: `plugins/claude-harness/templates/stacks/README.md` · `plugins/claude-harness/templates/stacks/be/kotlin-spring/pack.md` · `src/rules/a.ts` · `docs/CLAUDE.md.bak`

## 검증 절차

1. 검증 세션이 위 명령을 돌린다
2. 옛 정규식이 잡던 경로가 새 정규식에서도 다 잡히는지 `git ls-files` 전체로 견준다
3. 결과는 검증 세션이 `phases/rul-norms/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지
- 규칙 파일(`templates/**/rules/` · `templates/**/ledger/` · `*.tmpl` · `.claude/rules/` · `CLAUDE.md`)을 고치지 않는다
- 새 테스트 파일을 만들지 않는다(ADR-072)
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
