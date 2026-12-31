# Step 3: rule-text

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 3」의 「2. 고칠 글」만. 새 글자의 정본이다

## 의도

- 규칙 글과 설치 절차가 새 fixture · 새 린트와 같은 말을 하게 한다. 어긋나면 하네스를 까는 레포가 없는 설정 칸을 적는다.
- `tdd: false`의 까닭: 이 레포는 step을 모두 `tdd: false`로 돈다(ADR-072). 글만 바뀐다.

## 작업

- 설계서 표의 새 글자를 그대로 넣는다. 고칠 파일: `plugins/claude-harness/templates/stacks/fe/rules/e2e.md` · `testing-fe.md`(같은 폴더), `plugins/claude-harness/templates/.claude/rules/testing.md`, `plugins/claude-harness/skills/harness-init/SKILL.md`, 세 kit의 `README.md`
- `e2e.md`: `e2e-titles`를 `e2e-name-layers`로 바꾸고 머리 칸 `retired`에 `e2e-titles`를 더한다. `e2e-import-fixtures`는 첫 문장만 바뀌고 뒤의 「POM 주입과 …」와 장치 칸은 남는다
- `testing.md`의 `test-it-only`: E2E 문장을 지우고 `이름이 둘이 된다 (장치: …`로 잇는다. 마침표를 남기지 않는다
- `testing-fe.md`: 「이 레포 현황」 끝과 `test-query-by-role` 두 곳이다
- 같은 말을 하는 줄이라 한 step에 둔다. 찾은 글자: `e2eFolders` · `e2e-titles` · `e2e/fixtures` · `Feature:` · `test·expect` · ``test`·`expect``

## Acceptance Criteria

- `git grep -nE 'e2eFolders. ?: ?\[|E2E는 Playwright의|describe\("Feature|test·expect|.test.·.expect.' -- plugins kits`가 0줄이다(계획 때 15줄. 그 가운데 8줄은 앞 step이 없앤다)
- `git grep -n 'e2e-titles' -- plugins`가 `retired` 한 줄이다
- 검증 세션이 바뀐 줄을 설계서 표와 글자로 견줘 다른 것이 0이다
- 두 kit(react-vite · nextjs)과 fullstack web에서 `pnpm format:check` 종료 0
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다. 구현 세션은 테스트(`pnpm test` · `pnpm test:e2e` · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 서식 검사는 돌려도 된다. kit은 Node 24로 돌린다: `PATH="$HOME/.nvm/versions/node/v24.22.3/bin:$PATH"`
2. 결과는 검증 세션이 `phases/stale-rules-e2e/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 검증 세션에 알린다.
- 구현 세션은 테스트 파일(`*.test.*` · `*.spec.*`)을 고치지 않는다.
- `docs/plans/`와 `phases/`의 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
