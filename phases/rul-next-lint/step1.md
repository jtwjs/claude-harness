# Step 1: next-kit-lint

## 읽어야 할 파일

- `docs/plans/rul-2026-12-20/DESIGN-DOC.md` 2절의 「린트 목록」 행 · 9절 PR 4
- `kits/react-vite/eslint.config.js` · `kits/react-vite/eslint-rules/`(옮길 원본)
- `kits/nextjs/eslint.config.mjs` · `kits/nextjs/eslint-rules/` · `kits/nextjs/README.md`
- `.claude/rules/non-obvious-patterns.md`

## 의도

- 하네스 규칙은 「린트가 막는다」고 적는데 Next kit에는 그 린트가 없다. React kit의 것을 옮겨 Next 프로젝트에서도 막히게 한다
- 채우는 수용 조건: AC-10

## 작업

1. `kits/nextjs/eslint-rules/`에 `hooks-order.mjs` · `no-mutation-in-set-state.mjs`를 더하고 `index.mjs`에 등록한다. 본문은 React kit의 파일과 글자까지 같게 둔다
2. `kits/nextjs/eslint.config.mjs`에 더한다. 선택자 · 안내 글 · 파일 범위 · 예외는 React kit의 것을 그대로 쓴다. 레이어 이름만 `_app` · `_pages`다
   - 오류: `local/hooks-order` · `local/no-mutation-in-set-state`
   - 오류(`no-restricted-syntax`): 생명주기 훅(`noLifecycleHook`) · 훅의 자리(`noHookOutsideModel`) · 화살표 함수 둘(`noFunctionDeclaration` · `noFunctionExpression`) · 콜백 순서 둘(`callbackLastInProps` · `callbackLastInInterface`) · 여러 줄 JSX 핸들러(`noMultilineJsxArrow`) · 테스트 이름 접두(`noGivenWhenThenPrefix`)
   - 오류(`no-restricted-imports`): 표시 부품(`shared/ui` · `entities/*/ui`)의 Query · swr · zustand
   - 경고: `max-lines` 300
   - 순환 import: `settings`에 `...importX.flatConfigs.typescript.settings`
3. `no-restricted-syntax`와 `no-restricted-imports`는 뒤 블록이 앞 블록을 통째로 덮는다. 지금 있는 금지(`export default` · `export *` · `process.env` · 픽스처 · public API · 생성 파일)가 새 블록에서 하나도 빠지지 않게 한다. 테스트 파일과 `env.ts` 블록도 본다
4. 루트 `app/`에는 새 문법 금지를 걸지 않는다. 규칙의 범위가 `src/**`다
5. kit 안의 코드가 걸리면 코드를 고친다. 규칙을 끄거나 `eslint-disable`을 쓰지 않는다
6. `kits/nextjs/README.md`의 린트 설명 두 줄을 지금 설정과 맞춘다
7. `kits/react-vite/eslint.config.js` · `kits/fullstack/apps/web/eslint.config.js`의 주석에서 하네스 규칙 파일의 절을 가리키는 네 줄을 규칙 id로 바꾼다: `react-named-handler` · `hook-in-model` · `fsd-env-one-place` · `react-300-lines`. 주석만 고치고 두 파일은 글자까지 같게 둔다

## Acceptance Criteria

- `kits/nextjs`에서 `pnpm install --frozen-lockfile` 뒤 `pnpm format:check` · `pnpm lint` · `pnpm typecheck` · `pnpm test` · `API_BASE_URL=http://localhost:8080 pnpm build` 통과. 린트 오류와 경고 0
- `package.json` · `pnpm-lock.yaml` 변경 0
- `cmp kits/react-vite/eslint.config.js kits/fullstack/apps/web/eslint.config.js` 같음. 두 파일의 diff는 주석 줄뿐이다
- `cmp`로 옮긴 로컬 규칙 둘이 React kit의 것과 같다
- `bash scripts/syntax-check.sh` 실패 0

## 금지사항

- 새 테스트를 쓰지 않는다(ADR-072). `eslint-rules/config.test.mjs`에도 더하지 않는다. 잡는지는 step 2가 어긴 코드로 본다
- `as` 단언 금지와 `Props` interface 금지는 옮기지 않는다. 이유: 설계서의 목록에 없다
- 플러그인 파일 · 규칙 글 · `.github/`를 고치지 않는다

`tdd: false` — ADR-072
