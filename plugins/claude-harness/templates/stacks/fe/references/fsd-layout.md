# FSD 자리와 거는 법

> 자동으로 실리지 않는다. `fsd.md`가 가리킬 때 연다.

## 레이어

| 레이어 | 두는 것 |
|---|---|
| `app/` | 라우터 · 전역 프로바이더 · 전역 스타일 · 진입점 |
| `pages/` | 화면 하나. 폴더가 경로를 드러낸다 |
| `widgets/` | 여러 화면이 쓰는 독립 UI 블록 |
| `features/` | 사용자 행동(유즈케이스) 하나. 쓰기(뮤테이션)는 여기다 |
| `entities/` | 도메인 단위의 읽기(API 조회 · 쿼리 팩토리) · 데이터에 딸린 규칙 · 계산 · 클라이언트 스토어 |
| `shared/` | 도메인과 무관한 것 |

## `app/`과 라우터 (React + Vite)

| 파일 | 하는 일 |
|---|---|
| `app/main.tsx` | 진입점 |
| `app/app.tsx` | 프로바이더 조립과 라우터 만들기(`createRouter` · 타입 등록 `Register` · `RouterProvider`) |
| `app/providers/app-providers.tsx` | 전역 프로바이더(`QueryClientProvider` 등) |
| `app/styles/index.css` | tailwind 진입과 전역 CSS |

- 라우터는 TanStack Router 파일 기반이다. 라우트 파일은 `src/routes/`에 두고 FSD 레이어 밖이다. 생성되는 `src/routeTree.gen.ts`는 손으로 고치지 않는다
- 라우트 파일은 `pages`의 `<화면>Page`를 붙이고 `validateSearch`와 `loader`만 둔다. 검증 스키마는 `pages/<화면>/model/`에서 import 한다(zod v4는 스키마를 바로 넘긴다)
- `loader`는 entities의 `queryOptions`로 캐시를 채운다: `context.queryClient.query({ ...옵션, staleTime: 'static' })`. QueryClient는 `__root.tsx`의 `createRootRouteWithContext`로 받는 라우터 context다
- 라우트 파일 이름은 TanStack Router 규칙(`__root.tsx` · `$` 파라미터 · `_` 접두)을 따르고 kebab-case 밖이다
- 경로 상수 파일을 두지 않는다. 타입 등록을 하면 `Link` · `useNavigate`가 경로를 타입으로 검사한다

## 개발 서버의 가짜 API

`app`이 켠다. `main.tsx`는 개발 환경일 때만(`import.meta.env.DEV`) `@/shared/msw/browser`와 `app/msw/dev-handlers.msw.ts`를 동적 import 하고, `worker.start()`를 기다린 뒤 앱을 그린다. 핸들러를 모으는 일이 `app`인 것은 `shared`가 `entities` · `features`를 import 할 수 없어서다.

## `shared/`와 세그먼트

- `shared/api`: 계약 생성물 · HTTP 클라이언트 · QueryClient를 만드는 함수
- `shared/model`: 도메인과 무관한 훅 · 클라이언트 스토어
- `shared/msw`: MSW 장치
- 슬라이스 안 방향은 `ui` → `model` → `api` → `lib` · `config`다. `model` → `api`는 된다
- 훅은 컴포넌트 하나만 써도, 서버 상태 훅도 `model`이다. `api`에는 훅을 두지 않는다
- `features/`는 처음 쓰기가 생길 때 만든다. 조회만 있는 동안은 없다
- 화면 컴포넌트는 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`이고 `<화면>Page`로 내보낸다
- 슬롯은 `ReactNode` props로 받는다
- 화면 필터와 서버 저장 형식 사이 변환은 `pages`가 맡는다
- 레이어 안에 `CLAUDE.md`를 두지 않는다. 규칙은 `.claude/rules/`에 `paths:`로 둔다
- 나눠서 분명히 나아지지 않으면 나누지 않는다. 한 화면만 쓰는 것은 그 `pages/<화면>/`에 둔다

## 환경 변수

`shared/config/env.ts`가 앱이 시작할 때 zod로 한 번 검사해 타입 있는 값을 내보낸다. Next는 `nextjs.md`의 `next-server-only`를 따른다.

## 경계 린트를 걸 때

- 경계 린트는 기본을 막음(`default: disallow`)으로 둔다. 경로를 못 찾은 import는 오류 없이 통과하니 `import-x/no-unresolved`도 켠다
- 설정을 바꾸면 일부러 어긴 코드를 넣어 실제로 막는지 본다
- 린트는 정적 import만 본다. 동적 `import()`는 리뷰로 본다
- 스토리(`*.stories.tsx`)와 `.storybook/` 설정은 Storybook이 default export를 요구해 예외다
- flat config에서 `no-restricted-imports` · `no-restricted-syntax`는 뒤 블록이 앞 블록을 통째로 덮는다. `model` 블록을 더할 때는 앞 블록의 패턴을 다시 넣는다. 새 패턴만 넣으면 그 파일에서만 레이어 검사가 조용히 꺼진다

```js
const modelToUi = { group: ["../ui", "../ui/*", "../../ui/*"], message: "model 은 ui 를 import 하지 않는다. 타입은 model 로 옮긴다" };
{
  files: [`src/${layer}/**/model/**/*.{ts,tsx}`],
  ignores: TEST_FILES,
  rules: { "no-restricted-imports": ["error", { patterns: [...upper, fixtureRule, modelToUi] }] },
},
```
