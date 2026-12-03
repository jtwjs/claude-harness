# stack-kits 넘김 목록 (ledger)

다음 stack-kits 재정비가 받을 목록이다. 이 트랙은 stack-kits를 고치지 않는다(ADR-032 D3). 기준 kit 커밋은 c761456이다. kit을 고칠 때 단독 `react-vite` kit과 `fullstack/apps/web`을 같이 고친다(같은 뼈대). 아래 kit 경로는 단독 kit 기준이고, `fullstack`에서는 같은 파일이 `apps/web/` 아래에 있다.

## 1. 하네스 규칙이 「kit에 아직 없음」으로 적은 린트

로컬 규칙은 kit `eslint-rules/`에 두고, `config.test.js`처럼 일부러 위반한 코드를 흘려 규칙이 실제로 막는지 테스트한다. 기성 플러그인 규칙 이름은 확인하지 않았다(「이름 확인 필요」 표시 행).

| # | kit 경로 | 할 일 | 이유 | 하네스 규칙 줄 |
|---|---|---|---|---|
| 1-1 | `react-vite/eslint.config.js` | 배럴의 `export *`를 막는다(`no-restricted-syntax`, `ExportAllDeclaration`) | 이름을 하나씩 다시 내보내야 안쪽 export가 저절로 공개되지 않는다(질문 9) | `fsd.md` §2 · §5 |
| 1-2 | `react-vite/eslint-rules/` | 상대 경로가 슬라이스를 벗어나면 막는 로컬 규칙 | 지금은 `@/` 경로만 본다. 상대 경로로 슬라이스 밖에 닿아도 통과한다 | `fsd.md` §2 · §5 |
| 1-3 | `react-vite/eslint-rules/` | 상대 경로로 이웃 모듈의 안쪽 파일에 들어가면 막는 로컬 규칙 | 공개 파일(`index.ts`) 규칙이 상대 경로에 안 걸린다 | `fsd.md` §2 · §5 |
| 1-4 | `react-vite/eslint.config.js` | 계약 생성 파일을 `shared/api` 밖에서 직접 import 하면 막는다(`no-restricted-imports`) | 계약 타입은 `shared/api`가 다시 내보낸 이름으로만 써야 생성물이 바뀌어도 한 곳만 고친다 | `fsd.md` §3 · §5 |
| 1-5 | `react-vite/eslint-rules/` 또는 기성 파일 이름 플러그인(이름 확인 필요) | 폴더 · 파일 이름 kebab-case 검사 | 대소문자만 다른 이름이 생기면 대소문자를 안 가리는 파일 시스템에서 git이 꼬인다(질문 18) | `fsd.md` §4 · §5 |
| 1-6 | `react-vite/eslint-rules/` | 테스트 · 스토리 파일이 대상과 같은 폴더에 있는지 보는 로컬 규칙 | 짝 파일이 떨어져 있으면 대상을 옮길 때 같이 안 간다 | `fsd.md` §4 · §5 · `testing-fe.md` 린트 절 |
| 1-7 | `react-vite/eslint.config.js` | `shared/ui` · `entities/*/ui`에서 서버 상태 도구 import를 막는다(`no-restricted-imports`) | 표시 부품이 데이터를 가져오면 스토리 · 다른 화면에서 못 쓴다 | `react-components.md` 표 · 린트 절 |
| 1-8 | `react-vite/eslint-rules/` | 컴포넌트에 딸린 파일이 한 폴더에 있고 밖에서는 `index.ts`로만 가져오는지 보는 로컬 규칙 | 딸린 파일이 흩어지면 컴포넌트를 고치거나 지울 때 찾지 못한다(ADR-032 D5) | `react-components.md` 「컴포넌트 폴더」 · 린트 절 · `fsd.md` §2 |
| 1-9 | `react-vite/eslint-rules/` | 컴포넌트 파일 이름이 폴더 이름과 같은지 보는 로컬 규칙(1-8과 같은 규칙에 넣어도 된다) | 이름이 같아야 문자열 비교로 꼴을 막을 수 있다(질문 18) | `react-components.md` 린트 절 |
| 1-10 | `react-vite/eslint.config.js` | Given/When/Then 접두 금지 블록을 E2E 스펙(`e2e/**`)에도 건다 | 지금은 `src/**/*.test.*`만 본다 | `testing-fe.md` · `e2e.md` 린트 절 |
| 1-11 | `react-vite/eslint.config.js` | `e2e/specs/**`에서 `@playwright/test` import를 막는다(`no-restricted-imports`) | 스펙이 fixture를 거치지 않으면 POM 주입이 깨진다 | `e2e.md` 「구조 · 이름」 · 린트 절 |
| 1-12 | `react-vite/eslint.config.js` | `page.route` 첫 인자에 URL glob 문자열을 넘기면 막는다(`no-restricted-syntax`) | glob이 개발 서버 소스 경로까지 잡아 빈 화면만 뜬다. 셀렉터가 깨지기 쉬운지는 추정이다 | `e2e.md` 「API 가로채기」 · 린트 절 |
| 1-13 | `react-vite/eslint.config.js` | `useMount` · `useUnmount` · `useUpdateEffect` · `useEffectOnce` 이름의 선언을 막는다(`no-restricted-syntax`) | 생명주기 훅은 effect 의존성을 숨긴다. 목록 밖 이름은 못 잡는다 | `hooks.md` 「빼지 않을 때」 · 린트 절 |
| 1-14 | `react-vite/eslint.config.js` | `ui` · `api` · `lib` · `config` 파일의 `use[A-Z]` 이름 선언을 막는다(`no-restricted-syntax`) | 훅은 늘 슬라이스 `model/`에 둔다(ADR-032 D4). `use`로 시작하지 않는 훅은 못 잡는다 | `hooks.md` 「자리」 · 린트 절 |

## 2. 재정비 때 같이 할 것

| # | kit 경로 | 할 일 | 이유 | 하네스 규칙 줄 |
|---|---|---|---|---|
| 2-1 | `react-vite/eslint.config.js` | `export default` 금지 메시지의 「배럴의 `export *`에 실린다」 문구를 `export *` 금지에 맞게 고친다 | 메시지가 하네스 규칙과 반대 말을 한다(질문 9) | `fsd.md` §2 |
| 2-2 | `react-vite/eslint.config.js` | `boundaries/dependencies`가 `default: "allow"`인 채로 경로 해석이 실패한 import가 조용히 통과하는지 위반 코드로 확인한다 | 경계 린트는 기본이 막음이어야 동작한다. 통과하면 같은 레이어 슬라이스 규칙이 빈 칸이 된다 | `fsd.md` §5 |
| 2-3 | `nextjs/` (`src/app/` · `eslint.config.*`) | FSD를 쓰면 라우트를 루트 `app/`으로 옮기고 FSD 레이어를 `src/`에 둔다. react-vite kit의 FSD 린트를 옮긴다 | nextjs kit은 `eslint-config-next`만 쓰고 FSD 린트가 없다. 루트 `app`이 있으면 `src/app` · `src/pages`가 라우터와 부딪치지 않는다(ADR-032 D6) | `nextjs.md` 「Next에서 FSD를 쓸 때」 · 린트 절 |
| 2-4 | `react-vite/package.json` · `react-vite/vite.config.ts` · `nextjs/package.json` | 질문 재료 5 「기본」 줄의 버전 · 설정에 맞춘다(Vite 8 · Vitest 5 · Storybook 11 + addon-vitest · Next 16.5) | 팩 규칙의 기본 줄과 kit 뼈대가 다르면 새 레포가 규칙과 다른 설정으로 시작한다 | `react-vite/pack.md` 「기본 설정」 · `nextjs.md` 「Next 16」 |
| 2-5 | `react-vite/src/**/ui/` (예: `src/entities/article/ui/article-list/`) | 컴포넌트 폴더 꼴(kebab-case · 딸린 파일 일곱 종류)과 kit 예제 파일을 맞춘다 | 예제가 규칙과 다르면 에이전트가 예제를 따라 다른 꼴을 만든다(ADR-032 D5) | `react-components.md` 「컴포넌트 폴더」 |
| 2-6 | `react-vite/src/**/model/` · kit tdd 설정(있으면) | 훅 예제를 둘 때는 슬라이스 `model/`에 둔다. kit에 tdd 제안이 있으면 하네스 팩 tdd 제안과 같은 대상(`entities` `model/` 훅 제외 · `shared/lib`)으로 맞춘다 | 지금 kit 소스에는 훅 파일이 없다. 자리 · 강제 대상이 다르면 `tdd-guard`가 규칙과 다른 파일을 막는다(ADR-032 D4) | `hooks.md` 「자리」 · 두 `pack.md` 「test · tdd」 |
