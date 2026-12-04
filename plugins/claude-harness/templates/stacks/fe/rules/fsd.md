---
paths: ["src/**"]
---

# FSD 레이어 규칙

> FSD(Feature-Sliced Design)는 처음 레포의 기본이고, 기존 레포는 이미 FSD일 때만 이 파일을 둔다(하네스 레포 ADR-032 D6). 막는 장치의 정본은 `eslint.config.*`다 — stack-kits `fullstack` kit `apps/web/eslint.config.*`에서 가져온다.

## 1. 레이어와 방향

| 레이어 | 두는 것 |
|---|---|
| `app/` | 라우터 · 전역 프로바이더 · 전역 스타일 · 진입점 `main.tsx` |
| `pages/` | 화면 하나. 폴더가 경로를 드러낸다 |
| `widgets/` | 여러 화면이 쓰는 독립 UI 블록 |
| `features/` | 사용자 행동(유즈케이스) 하나 — **쓰기(뮤테이션)는 여기**. **처음 생길 때 만든다** — 조회만 있는 동안은 없다 |
| `entities/` | 도메인 단위의 **읽기**(API 조회 · 쿼리 팩토리) · 데이터에 딸린 규칙 · 계산 · 도메인 클라이언트 스토어(`model/`, `hooks.md` 「상태 공유」). 뮤테이션을 두지 않는다 |
| `shared/` | 도메인과 **완전히 무관한** 것. 계약 생성물 · HTTP 클라이언트 · QueryClient를 만드는 함수는 `shared/api`, 도메인과 무관한 범용 훅 · 도메인 없는 클라이언트 스토어는 `shared/model`(하네스 레포 ADR-032 D4), MSW 장치는 `shared/msw`(`testing-fe.md`) |

React(Vite) 레포의 `app/` 안은 세그먼트 폴더로 나눈다. Next는 자체 라우팅 구조를 따른다(`nextjs.md`).

- `app/main.tsx` 진입점 · `app/app.tsx` 프로바이더 조립과 라우터 생성(`createRouter` · 타입 등록 `Register` · `RouterProvider`) · `app/providers/app-providers.tsx` 전역 프로바이더(`QueryClientProvider` 등) · `app/styles/index.css` tailwind 진입과 전역 CSS
- 라우터는 TanStack Router 파일 기반 라우팅이다. 라우트 파일은 라우트 폴더 `src/routes/`(기본값)에 두고 FSD 레이어 밖이다. Next의 라우팅 폴더와 같은 역할이다. 생성되는 라우트 트리 `src/routeTree.gen.ts`는 손으로 고치지 않는다. 라우트 폴더 이름이 레이어와 겹치지 않아 `pages` 레이어 이름은 그대로 둔다
- 라우트 파일은 얇게 둔다. `pages`의 `<화면>Page`를 불러와 붙이고, 검색 파라미터 검증(`validateSearch`)과 `loader`만 둔다. 검증 스키마는 `pages/<화면>/model/` 같은 FSD 자리에서 import 한다(zod v4는 스키마를 바로 넘긴다). `loader`는 entities의 `queryOptions`로 캐시를 채운다: `context.queryClient.query({ ...옵션, staleTime: 'static' })`. QueryClient는 `__root.tsx`의 `createRootRouteWithContext`로 받는 라우터 context다
- 라우트 파일 이름은 TanStack Router 규칙(`__root.tsx` · `$` 파라미터 · `_` 접두)을 따르고 §4 kebab-case 밖이다
- 경로 상수 파일을 두지 않는다. 타입 등록을 하면 `Link` · `useNavigate`가 라우트 트리의 경로를 타입으로 검사한다
- 개발 서버의 가짜 API(MSW 브라우저 워커)는 `app`이 켠다. `main.tsx`는 개발 환경일 때만(`import.meta.env.DEV`) `@/shared/msw/browser`와 `app/msw/dev-handlers.msw.ts`를 동적 import 하고, `worker.start()`를 기다린 뒤 앱을 그린다. 정상 응답 핸들러를 모으는 일이 `app`인 것은 `shared`가 `entities` · `features`를 import 할 수 없어서다. 본문 코드가 `*.msw.*`를 불러오는 예외는 이 동적 import 하나뿐이다(`testing-fe.md` 「MSW」)

**위에서 아래로만 import 한다**: `app → pages → widgets → features → entities → shared`. 역방향 금지. 위 레이어는 아래 레이어를 건너뛰어 써도 된다(`pages` → `entities`).

## 2. 슬라이스 경계

- **같은 레이어의 다른 슬라이스를 import 하지 않는다.** 형제를 써야 하면 아래 레이어로 내리고, 과하면 `@x` 슬롯, 양방향이면 경계를 다시 가른다
- entity끼리는 **단방향 · 무순환**일 때만 `entities/{제공}/@x/{소비}.ts` 슬롯으로 연다
- 슬라이스 밖에서는 **`index.ts`(public API)만** import 한다. 배럴은 이름을 하나씩 다시 내보내고 `export default`·`export *`는 쓰지 않는다(예외: Storybook 규약상 `*.stories.tsx` · `.storybook/` 설정은 default export)
- **슬라이스 밖은 `@/` 별칭, 안은 상대 경로.** 상대 경로는 슬라이스를 벗어나지 않는다
- `ui`의 부품은 `react-components.md` 「컴포넌트 폴더」 절대로 묶는다

## 3. 세그먼트

`ui` · `model`(타입 · 순수 계산 · 훅. 훅은 컴포넌트 하나만 써도, 서버 상태 훅도 여기) · `api`(요청 함수 · 쿼리 키 · `queryOptions` 팩토리 · 그 요청을 흉내 내는 MSW 핸들러 `*.msw.ts`. 훅은 두지 않는다) · `lib`(훅이 아닌 유틸) · `config`. 쓰는 것만 만든다.

- **feature 슬라이스 이름은 `{대상}-{행동}`** (예: `article-create`). entity는 단수 명사(§4)
- **슬라이스 안 방향은 `ui` → `model` → `api` → `lib` · `config`.** `model` → `api`는 허용이다(하네스 레포 ADR-032 D4). `model`은 `ui`를 import 하지 않는다 — 타입 하나라도 `model`이 `ui` 파일을 끌어오면 계산을 테스트 · 재사용할 때 화면이 같이 딸려 오고 `ui` ↔ `model` 순환이 생긴다. `ui`에 선언된 타입이 필요하면 그 타입을 `model`로 옮기고 `ui`가 가져다 쓴다
- **응집도가 먼저다.** 나눠서 분명히 나아지지 않으면 나누지 않는다. 한 화면만 쓰는 것은 그 `pages/<화면>/`에 두되, 그 안에서도 섹션마다 `pages/<화면>/ui/<섹션>/` 모듈 폴더로 나눈다(§6)
- `shared`에 도메인 문구 · 도메인 규칙을 넣지 않는다
- 계약 타입은 `shared/api`가 다시 내보낸 이름으로 쓴다. 생성 파일을 직접 import 하지 않는다
- 환경 변수는 `shared/config/env.ts` 한 곳에서 읽는다. 앱이 시작할 때 zod로 한 번 검사해 타입 있는 값을 내보낸다. 값이 빠지면 첫 화면 전에 실패한다. 다른 파일은 `import.meta.env`를 직접 읽지 않는다
  - `VITE_` 값은 빌드 때 브라우저 코드에 들어간다. 비밀값을 넣지 않는다
  - `.env.example`은 커밋하고 `.env.local`은 커밋하지 않는다
  - Next는 `nextjs.md` 「서버 / 클라이언트 경계」를 따른다
- 화면 필터와 서버 저장 형식 사이 변환은 `pages`가 맡는다
- `widgets`는 라우터를 모른다. 이동 · 필터 변경은 콜백으로 위에 알린다
- 슬롯은 `ReactNode` props로 받는다

## 4. 이름 · 파일

- 폴더 · 파일은 kebab-case(React 라우트 폴더 `src/routes/`는 TanStack Router 이름 규칙, §1). 컴포넌트 PascalCase, 훅 `use*`
- entity는 단수 명사, feature는 `{대상}-{행동}`
- 테스트 · 스토리는 대상 파일 옆
- 코드 레이어 안에 `CLAUDE.md`를 두지 않는다. 규칙은 `.claude/rules/`에 `paths:`로

## 5. 린트가 막는 것 · 못 막는 것

막는다(기준: stack-kits v0.5.0 `react-vite/eslint.config.js`): 레이어 역방향 · 본문 코드의 픽스처 · MSW 핸들러 import · `model` → `ui` import(깊이 무관) · `@/` 경로로 public API를 건너뛴 깊은 경로 · 생성 파일 직접 import(`no-restricted-imports`) · 슬라이스를 벗어나는 상대 경로 · 이웃 모듈의 안쪽 파일(`local/relative-import`) · 같은 레이어 슬라이스 import · `@x` 슬롯 허용 정책 · 허용 정책에 없는 레이어 사이 import(`boundaries/dependencies`, `default: disallow`) · 순환 import(`import-x/no-cycle`) · `export default` · `export *`(`no-restricted-syntax`) · 파일당 export 컴포넌트 하나(`local/one-exported-component`) · 폴더 · 파일 이름 kebab-case(`check-file/filename-naming-convention` · `check-file/folder-naming-convention`) · 테스트 · 스토리가 대상 옆에 있는지(`local/colocated-test`) · `shared/config/env.ts` 밖에서 `import.meta.env` 읽기(`no-restricted-syntax`, `app/main.tsx`의 `import.meta.env.DEV`만 예외. §1의 MSW 시작 자리라서). `src/routes/**`는 kebab-case · 경계 린트에서 빼고, `src/routeTree.gen.ts`는 린트 대상에서 뺀다. kit 설정이 없는 레포는 이 목록을 리뷰로 본다. 레포 `eslint.config.*`가 더 막으면 그쪽이 정본이다 — 막는다고 믿기 전에 거기서 확인한다.

못 막는다(리뷰로 본다): 판단이 드는 것 — feature 이름의 뜻 · `shared`의 도메인 로직 · 화면 파일의 섹션 본문. 쓰는 곳 수를 못 세는 것 — 재사용 임계. 정적 import만 보는 것 — 동적 `import()`.

경계 린트는 기본을 막음(disallow)으로 둬야 동작한다. 경로 해석이 실패하면 오류 없이 통과하므로, 설정을 바꾸면 일부러 위반한 코드를 흘려 규칙이 실제로 막는지 확인한다.

kit 설정이 없는 레포에서 슬라이스 안 방향을 lint로 막으려면 레이어 블록을 만드는 자리에서 model 파일 블록을 하나 더 내고, **앞 블록의 패턴을 다시 넣는다**:

```js
const modelToUi = { group: ["../ui", "../ui/*", "../../ui/*"], message: "model 은 ui 를 import 하지 않는다 — 타입은 model 로 옮긴다 (fsd §3)" };
// 레이어 본문 블록 바로 뒤에
{
  files: [`src/${layer}/**/model/**/*.{ts,tsx}`],
  ignores: TEST_FILES,
  rules: { "no-restricted-imports": ["error", { patterns: [...upper, fixtureRule, modelToUi] }] },
},
```

🔴 `files: ["src/**/model/**"]` 블록에 `modelToUi`만 넣어 따로 붙이지 않는다. flat config에서 `no-restricted-imports`는 뒤 블록이 앞 블록 설정을 통째로 덮어, model 파일에서만 레이어 역방향 · 픽스처 패턴이 꺼진다(lint는 조용히 통과한다).

## 6. 컴포넌트 · 파일

- **화면 파일은 조립만 한다.** 페이지 컴포넌트 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(export `<화면>Page`)에는 섹션 배치 · 데이터 훅 연결 · 라우트 파라미터만 둔다. 표 · 필터 · 폼 · 타임라인 본문은 섹션 모듈(`ui/<섹션>/`)로, 계산은 `model/`로 뺀다
- **파일 하나에 export 컴포넌트 하나.** 화면이 조립하는 섹션은 위 줄대로 모듈 폴더로 가고, 그 안에서 export 하지 않는 보조 컴포넌트는 같은 파일에 둔다 — **보조 컴포넌트의 기본은 같은 파일**이다. 옆 모듈 폴더로 빼는 것은 ① 다른 곳에서도 쓰거나(소비처 2 이상) ② 자기 상태 · 훅을 갖거나 ③ 합치면 300줄을 넘을 때뿐이다. 왜: 「하나만 export」와 300줄을 같이 지키라고만 하면 에이전트가 보조 컴포넌트까지 전부 폴더로 빼, 한 곳만 쓰는 작은 파일이 쏟아진다(2026-10-21 실측: 화면 6개 쪼개기에서 새 파일 62 중 소비처 하나뿐인 것 50, 「같이 둬도 된다」 문장이 있었는데도)
- 300줄 · 화살표 함수 · 콜백 순서는 `react-components.md`, 훅 순서는 `hooks.md`
- **재사용 임계**: 2곳째에서 쓰이면 올릴지 본다. 3곳째면 `shared/ui`로 올린다. 그 전에는 쓰는 슬라이스에 둔다
