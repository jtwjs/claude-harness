# Step 2: lint-reads-e2e

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 3」의 「3. 고칠 코드」만
- plugins/claude-harness/templates/eslint-rules/test-layers.mjs
- kits/react-vite/eslint-rules/test-layers.test.js

## 의도

- 세 층 린트가 E2E 스펙도 본다. 옛 꼴(`test.describe`)로 쓴 스펙의 층도 읽는다.
- `tdd: false`의 까닭: 이 레포는 step을 모두 `tdd: false`로 돈다(ADR-072). kit에 이미 있는 린트 시험은 검증 세션이 먼저 고쳐 커밋한다.

## 작업

- 검증 세션이 넘기기 전에 커밋한다: `kits/react-vite/eslint-rules/test-layers.test.js`의 「E2E 예외」 묶음을 「E2E도 본다」로 바꾸고, 두 웹 kit의 `eslint-rules/config.test.js` E2E 장면에서 `test`를 `it`으로 바꾼다(두 파일은 바이트까지 같다)
- 구현 세션: `test-layers` 네 벌을 같은 글자로 고친다(`plugins/claude-harness/templates/eslint-rules/test-layers.mjs` · `kits/react-vite/eslint-rules/test-layers.js` · `kits/fullstack/apps/web/eslint-rules/test-layers.js` · `kits/nextjs/eslint-rules/test-layers.mjs`)
  - E2E를 빼는 코드(`PLAYWRIGHT` · `DEFAULT_E2E_FOLDERS` · `foldersOf` · `isE2e`)와 그것을 부르는 줄을 지운다. 세 규칙의 `schema`는 `[]`로 둔다. 옛 `e2eFolders` 칸을 넘기면 ESLint가 설정 오류를 낸다(설계가 정한 것이다)
  - `test.describe(…)` · `it.describe(…)`와 그 뒤에 이어 붙인 꼴(`test.describe.serial(…)` 등)은 역할이 `describe`인 선언으로 읽는다. 뿌리 이름이 `it`이나 `test`(이름을 바꿔 가져온 것 포함)일 때만이다. `test.describe.configure(…)`와 `test.step(…)`은 선언이 아니다
  - `MODIFIERS`에 Playwright의 `fail` · `fixme` · `parallel`을 더한다. 안 더하면 `it.fixme("…")`의 이름을 놓친다. 설계서에 없는 선택이라 커밋 메시지에 `결정:` 줄을 쓴다
  - `testItOnly`의 안내 글에서 `E2E 스펙이면` 뒤를 바꾼다: `Playwright E2E면 it 을 E2E 폴더의 fixtures/index.ts 에서 가져온다`
  - `testConditionInContext`의 안내 글 끝에 더한다: `. Playwright E2E면 E2E 폴더의 fixtures/index.ts 에서 가져온다`
- 구현 세션: 세 kit의 `eslint.config.js` · `eslint.config.mjs`
  - 주석 「local 규칙 셋은 E2E 를 스스로 뺀다」를 「E2E 스펙도 본다」로 바꾼다
  - `no-restricted-imports` 안내 글의 `test · expect 를 받는다`를 `describe · context · it · expect 를 받는다`로 바꾼다
- 예상 냄새: 없음: 있던 함수를 지우고 갈래 하나를 더할 뿐이다

## Acceptance Criteria

- `git grep -nE 'e2eFolders|isE2e|스스로 뺀다' -- kits plugins/claude-harness/templates`가 0줄이다(고치기 전 29줄)
- 세 kit에서 `pnpm format:check` · `pnpm lint` · `pnpm typecheck` · `pnpm test` 종료 0
- `python3 scripts/front-kits-check.py` 종료 0(네 벌이 같다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다. 구현 세션은 테스트(`pnpm test` · `pnpm test:e2e` · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 서식 검사는 돌려도 된다. kit은 Node 24로 돌린다: `PATH="$HOME/.nvm/versions/node/v24.22.3/bin:$PATH"`
2. 결과는 검증 세션이 `phases/stale-rules-e2e/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 검증 세션에 알린다.
- 구현 세션은 테스트 파일(`*.test.*` · `*.spec.*`)을 고치지 않는다.
- `docs/plans/`와 `phases/`의 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
