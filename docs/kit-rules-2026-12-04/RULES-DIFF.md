# kit-rules 규칙 diff

> 기준: main 35cfa71의 `plugins/claude-harness/templates/stacks/fe/` 8파일. 설계서(`DESIGN-DOC.md`)의 결정을 글로 옮긴 것이다. 구현 세션은 아래 diff를 그대로 적용한다(`git apply`로 붙는 꼴). 글을 고치면 설계서도 같이 고친다.
>
> 「(제안)」 표시 줄은 공식 문서에 자리가 없어 원칙으로 정한 줄이다. 라이브러리 이름 · 설정 키는 설계서 맥락의 「공식 문서에서 확인한 것」 목록 안의 것만 쓴다.
>
> 승인: 사용자가 381983b의 이 diff를 승인했다(2026-12-04). 승인 뒤 더한 줄은 `ledger/frontend.md`의 세 행뿐이다: 「바꾼 뒤 무효화」 · 「폼 검증」 · 「공개 환경 변수에 넣을 값」(사용자 답, AI 추천 수용).

````diff
--- a/plugins/claude-harness/templates/stacks/fe/rules/fsd.md
+++ b/plugins/claude-harness/templates/stacks/fe/rules/fsd.md
@@ -14,9 +14,18 @@
 | `pages/` | 화면 하나. 폴더가 경로를 드러낸다 |
 | `widgets/` | 여러 화면이 쓰는 독립 UI 블록 |
 | `features/` | 사용자 행동(유즈케이스) 하나 — **쓰기(뮤테이션)는 여기**. **처음 생길 때 만든다** — 조회만 있는 동안은 없다 |
-| `entities/` | 도메인 단위의 **읽기**(API 조회 · 쿼리 팩토리) · 데이터에 딸린 규칙 · 계산. 뮤테이션을 두지 않는다 |
-| `shared/` | 도메인과 **완전히 무관한** 것. 계약 생성물 · HTTP 클라이언트는 `shared/api`, 도메인과 무관한 범용 훅은 `shared/model`(하네스 레포 ADR-032 D4) |
+| `entities/` | 도메인 단위의 **읽기**(API 조회 · 쿼리 팩토리) · 데이터에 딸린 규칙 · 계산 · 도메인 클라이언트 스토어(`model/`, `hooks.md` 「상태 공유」). 뮤테이션을 두지 않는다 |
+| `shared/` | 도메인과 **완전히 무관한** 것. 계약 생성물 · HTTP 클라이언트 · QueryClient를 만드는 함수는 `shared/api`, 도메인과 무관한 범용 훅 · 도메인 없는 클라이언트 스토어는 `shared/model`(하네스 레포 ADR-032 D4), MSW 장치는 `shared/msw`(`testing-fe.md`) |
 
+React(Vite) 레포의 `app/` 안은 세그먼트 폴더로 나눈다. Next는 자체 라우팅 구조를 따른다(`nextjs.md`).
+
+- `app/main.tsx` 진입점 · `app/app.tsx` 프로바이더 조립과 라우터 생성(`createRouter` · 타입 등록 `Register` · `RouterProvider`) · `app/providers/app-providers.tsx` 전역 프로바이더(`QueryClientProvider` 등) · `app/styles/index.css` tailwind 진입과 전역 CSS
+- 라우터는 TanStack Router 파일 기반 라우팅이다. 라우트 파일은 라우트 폴더 `src/routes/`(기본값)에 두고 FSD 레이어 밖이다. Next의 라우팅 폴더와 같은 역할이다. 생성되는 라우트 트리 `src/routeTree.gen.ts`는 손으로 고치지 않는다. 라우트 폴더 이름이 레이어와 겹치지 않아 `pages` 레이어 이름은 그대로 둔다
+- 라우트 파일은 얇게 둔다. `pages`의 `<화면>Page`를 불러와 붙이고, 검색 파라미터 검증(`validateSearch`)과 `loader`만 둔다. 검증 스키마는 `pages/<화면>/model/` 같은 FSD 자리에서 import 한다(zod v4는 스키마를 바로 넘긴다). `loader`는 entities의 `queryOptions`로 캐시를 채운다: `context.queryClient.query({ ...옵션, staleTime: 'static' })`. QueryClient는 `__root.tsx`의 `createRootRouteWithContext`로 받는 라우터 context다
+- 라우트 파일 이름은 TanStack Router 규칙(`__root.tsx` · `$` 파라미터 · `_` 접두)을 따르고 §4 kebab-case 밖이다
+- 경로 상수 파일을 두지 않는다. 타입 등록을 하면 `Link` · `useNavigate`가 라우트 트리의 경로를 타입으로 검사한다
+- 개발 서버의 가짜 API(MSW 브라우저 워커)는 `app`이 켠다. `main.tsx`는 개발 환경일 때만(`import.meta.env.DEV`) `@/shared/msw/browser`와 `app/msw/dev-handlers.msw.ts`를 동적 import 하고, `worker.start()`를 기다린 뒤 앱을 그린다. 정상 응답 핸들러를 모으는 일이 `app`인 것은 `shared`가 `entities` · `features`를 import 할 수 없어서다. 본문 코드가 `*.msw.*`를 불러오는 예외는 이 동적 import 하나뿐이다(`testing-fe.md` 「MSW」)
+
 **위에서 아래로만 import 한다**: `app → pages → widgets → features → entities → shared`. 역방향 금지. 위 레이어는 아래 레이어를 건너뛰어 써도 된다(`pages` → `entities`).
 
 ## 2. 슬라이스 경계
@@ -29,29 +38,33 @@
 
 ## 3. 세그먼트
 
-`ui` · `model`(타입 · 순수 계산 · 훅. 훅은 컴포넌트 하나만 써도, 서버 상태 훅도 여기) · `api`(요청 함수만) · `lib`(훅이 아닌 유틸) · `config`. 쓰는 것만 만든다.
+`ui` · `model`(타입 · 순수 계산 · 훅. 훅은 컴포넌트 하나만 써도, 서버 상태 훅도 여기) · `api`(요청 함수 · 쿼리 키 · `queryOptions` 팩토리 · 그 요청을 흉내 내는 MSW 핸들러 `*.msw.ts`. 훅은 두지 않는다) · `lib`(훅이 아닌 유틸) · `config`. 쓰는 것만 만든다.
 
 - **feature 슬라이스 이름은 `{대상}-{행동}`** (예: `article-create`). entity는 단수 명사(§4)
 - **슬라이스 안 방향은 `ui` → `model` → `api` → `lib` · `config`.** `model` → `api`는 허용이다(하네스 레포 ADR-032 D4). `model`은 `ui`를 import 하지 않는다 — 타입 하나라도 `model`이 `ui` 파일을 끌어오면 계산을 테스트 · 재사용할 때 화면이 같이 딸려 오고 `ui` ↔ `model` 순환이 생긴다. `ui`에 선언된 타입이 필요하면 그 타입을 `model`로 옮기고 `ui`가 가져다 쓴다
 - **응집도가 먼저다.** 나눠서 분명히 나아지지 않으면 나누지 않는다. 한 화면만 쓰는 것은 그 `pages/<화면>/`에 두되, 그 안에서도 섹션마다 `pages/<화면>/ui/<섹션>/` 모듈 폴더로 나눈다(§6)
 - `shared`에 도메인 문구 · 도메인 규칙을 넣지 않는다
 - 계약 타입은 `shared/api`가 다시 내보낸 이름으로 쓴다. 생성 파일을 직접 import 하지 않는다
+- 환경 변수는 `shared/config/env.ts` 한 곳에서 읽는다. 앱이 시작할 때 zod로 한 번 검사해 타입 있는 값을 내보낸다. 값이 빠지면 첫 화면 전에 실패한다. 다른 파일은 `import.meta.env`를 직접 읽지 않는다
+  - `VITE_` 값은 빌드 때 브라우저 코드에 들어간다. 비밀값을 넣지 않는다
+  - `.env.example`은 커밋하고 `.env.local`은 커밋하지 않는다
+  - Next는 `nextjs.md` 「서버 / 클라이언트 경계」를 따른다
 - 화면 필터와 서버 저장 형식 사이 변환은 `pages`가 맡는다
 - `widgets`는 라우터를 모른다. 이동 · 필터 변경은 콜백으로 위에 알린다
 - 슬롯은 `ReactNode` props로 받는다
 
 ## 4. 이름 · 파일
 
-- 폴더 · 파일은 kebab-case. 컴포넌트 PascalCase, 훅 `use*`
+- 폴더 · 파일은 kebab-case(React 라우트 폴더 `src/routes/`는 TanStack Router 이름 규칙, §1). 컴포넌트 PascalCase, 훅 `use*`
 - entity는 단수 명사, feature는 `{대상}-{행동}`
 - 테스트 · 스토리는 대상 파일 옆
 - 코드 레이어 안에 `CLAUDE.md`를 두지 않는다. 규칙은 `.claude/rules/`에 `paths:`로
 
 ## 5. 린트가 막는 것 · 못 막는 것
 
-막는다(기준: stack-kits main c761456 `react-vite/eslint.config.js`): 레이어 역방향 · 본문 코드의 픽스처 · MSW 핸들러 import · `model` → `ui` import(깊이 무관) · `@/` 경로로 public API를 건너뛴 깊은 경로(`no-restricted-imports`) · 같은 레이어 슬라이스 import · `@x` 슬롯 허용 정책(`boundaries/dependencies`) · 순환 import(`import-x/no-cycle`) · `export default`(`no-restricted-syntax`) · 파일당 export 컴포넌트 하나(`local/one-exported-component`). kit 설정이 없는 레포는 이 목록을 리뷰로 본다. 레포 `eslint.config.*`가 더 막으면 그쪽이 정본이다 — 막는다고 믿기 전에 거기서 확인한다.
+막는다(기준: stack-kits v0.4.0 `react-vite/eslint.config.js`): 레이어 역방향 · 본문 코드의 픽스처 · MSW 핸들러 import · `model` → `ui` import(깊이 무관) · `@/` 경로로 public API를 건너뛴 깊은 경로 · 생성 파일 직접 import(`no-restricted-imports`) · 슬라이스를 벗어나는 상대 경로 · 이웃 모듈의 안쪽 파일(`local/relative-import`) · 같은 레이어 슬라이스 import · `@x` 슬롯 허용 정책(`boundaries/dependencies`) · 순환 import(`import-x/no-cycle`) · `export default` · `export *`(`no-restricted-syntax`) · 파일당 export 컴포넌트 하나(`local/one-exported-component`) · 폴더 · 파일 이름 kebab-case(`check-file/filename-naming-convention` · `check-file/folder-naming-convention`) · 테스트 · 스토리가 대상 옆에 있는지(`local/colocated-test`). kit 설정이 없는 레포는 이 목록을 리뷰로 본다. 레포 `eslint.config.*`가 더 막으면 그쪽이 정본이다 — 막는다고 믿기 전에 거기서 확인한다.
 
-kit에 아직 없음: `export *`(§2) · 슬라이스를 벗어나는 상대 경로 · 이웃 모듈의 안쪽 파일(상대 경로라 public API 규칙에 안 걸린다) · 생성 파일 직접 import · 폴더 · 파일 이름 꼴 · 테스트 · 스토리가 대상 옆에 있는지.
+kit에 아직 없음: `shared/config/env.ts` 밖에서 `import.meta.env` 읽기.
 
 못 막는다(리뷰로 본다): 판단이 드는 것 — feature 이름의 뜻 · `shared`의 도메인 로직 · 화면 파일의 섹션 본문. 쓰는 곳 수를 못 세는 것 — 재사용 임계. 정적 import만 보는 것 — 동적 `import()`.
 
@@ -73,7 +86,7 @@
 
 ## 6. 컴포넌트 · 파일
 
-- **화면 파일은 조립만 한다.** `pages/<화면>/ui/<화면>-screen.tsx`에는 섹션 배치 · 데이터 훅 연결 · 라우트 파라미터만 둔다. 표 · 필터 · 폼 · 타임라인 본문은 섹션 모듈(`ui/<섹션>/`)로, 계산은 `model/`로 뺀다
+- **화면 파일은 조립만 한다.** 페이지 컴포넌트 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(export `<화면>Page`)에는 섹션 배치 · 데이터 훅 연결 · 라우트 파라미터만 둔다. 표 · 필터 · 폼 · 타임라인 본문은 섹션 모듈(`ui/<섹션>/`)로, 계산은 `model/`로 뺀다
 - **파일 하나에 export 컴포넌트 하나.** 화면이 조립하는 섹션은 위 줄대로 모듈 폴더로 가고, 그 안에서 export 하지 않는 보조 컴포넌트는 같은 파일에 둔다 — **보조 컴포넌트의 기본은 같은 파일**이다. 옆 모듈 폴더로 빼는 것은 ① 다른 곳에서도 쓰거나(소비처 2 이상) ② 자기 상태 · 훅을 갖거나 ③ 합치면 300줄을 넘을 때뿐이다. 왜: 「하나만 export」와 300줄을 같이 지키라고만 하면 에이전트가 보조 컴포넌트까지 전부 폴더로 빼, 한 곳만 쓰는 작은 파일이 쏟아진다(2026-10-21 실측: 화면 6개 쪼개기에서 새 파일 62 중 소비처 하나뿐인 것 50, 「같이 둬도 된다」 문장이 있었는데도)
 - 300줄 · 화살표 함수 · 콜백 순서는 `react-components.md`, 훅 순서는 `hooks.md`
 - **재사용 임계**: 2곳째에서 쓰이면 올릴지 본다. 3곳째면 `shared/ui`로 올린다. 그 전에는 쓰는 슬라이스에 둔다
--- a/plugins/claude-harness/templates/stacks/fe/rules/react-components.md
+++ b/plugins/claude-harness/templates/stacks/fe/rules/react-components.md
@@ -9,10 +9,10 @@
 | 판정 | 컴포넌트에서 | ✅ | ❌ | 없으면 나빠지는 것 |
 |---|---|---|---|---|
 | 렌더 = 계산 (판정 1·3) | 같은 props · state면 같은 화면. 렌더 중에 현재 시각 · 난수 · 전역을 읽지 않는다 | `<Clock now={now} />` (위에서 받음) | 렌더 안 `Date.now()` · `Math.random()` | 스토리 · 테스트가 매번 다른 화면을 낸다 |
-| 액션은 바깥으로 (판정 2) | 쿼리 · 뮤테이션 · effect는 화면 · 섹션이 쥐고, 표시 부품은 props만 받는다 | `ArticleTable rows={rows}` | 표시 부품 안 `useQuery` | 부품을 스토리 · 다른 화면에서 못 쓴다 |
+| 액션은 바깥으로 (판정 2) | 쿼리 · 뮤테이션 · effect는 화면 · 섹션이 쥐고, 표시 부품은 props만 받는다 | `ArticleTable rows={rows}` | 표시 부품 안 `useQuery` · 스토어 읽기 | 부품을 스토리 · 다른 화면에서 못 쓴다 |
 | 파생 값은 계산 | 다른 state에서 나오는 값은 렌더 중 계산 또는 `model/` 함수. state + `useEffect`로 동기화하지 않는다 | `const total = sumAmounts(rows)` | `useEffect(() => setTotal(…), [rows])` | 한 박자 늦은 화면 · 이중 렌더 |
 | 규칙은 model로 (판정 6) | 필터 · 정렬 · 집계 · 표시 규칙은 `model/` 순수 함수 + 단위 테스트. 컴포넌트엔 조립만 | `visibleRows(rows, filter)` | JSX 안 `.filter().sort()` 체인 | 규칙을 테스트하려면 화면을 띄워야 한다 |
-| 실패는 값 (판정 4) | 쿼리의 error 상태로 분기. `try/catch`는 이벤트 핸들러 경계에서만 | `if (query.isError) return <ErrorState />` | 렌더 경로의 `try/catch` | 실패 화면이 흩어지고 빠진다 |
+| 실패는 경계로 (판정 4) | 섹션은 `useSuspenseQuery`로 읽고, 로딩 · 실패 화면은 경계의 fallback이 맡는다(아래 「로딩 · 에러 경계」). `try/catch`는 이벤트 핸들러 경계에서만 | `<AsyncBoundary rejectedFallback={…}><ArticleSection /></AsyncBoundary>` | 렌더 경로의 `try/catch` · 섹션마다 `isLoading` · `isError` 분기 | 실패 화면이 흩어지고 빠진다 |
 
 - 함수 3층 자리(FSD): 범용 계산 `shared/lib` · 규칙 조립 `entities/<도메인>/model` · 액션 `features/<행동>` 훅 · 핸들러 · 조립 컴포넌트 · 화면
 - 호출 자리(JSX 속성)는 이름 있는 함수 하나: ✅ `onChange={handleTitleChange}` · `onClick={() => remove(id)}` ❌ `onChange={(e) => { …여러 줄… }}`
@@ -35,17 +35,42 @@
   writing-form.stories.tsx    장부 「스토리 대상 자리」 안일 때
   writing-form.type.ts        이 컴포넌트만 쓰는 타입
   writing-form.constant.ts    이 컴포넌트만 쓰는 상수
-  writing-form.msw.ts         스토리 · 테스트용 MSW 핸들러
 ```
 
-- 모으지 않는 것: 훅(이 컴포넌트만 써도 슬라이스 `model/`) · Props 타입(컴포넌트 파일) · `model`이 쓰는 타입(`model/`) · 두 곳 이상이 쓰는 상수(슬라이스 `config/`) · 보조 컴포넌트(같은 파일이 기본)
-- 스타일 파일은 레포 방식을 따르고, 파일로 두면 이 폴더에 둔다
+- 모으지 않는 것: 훅(이 컴포넌트만 써도 슬라이스 `model/`) · Props 타입(컴포넌트 파일) · `model`이 쓰는 타입(`model/`) · 두 곳 이상이 쓰는 상수(슬라이스 `config/`) · 보조 컴포넌트(같은 파일이 기본) · MSW 핸들러(흉내 내는 요청 함수 옆 `api/`, `testing-fe.md` 「MSW」)
+- 스타일은 아래 「스타일 (tailwind)」 절을 따른다. 기존 레포가 스타일 파일을 쓰면 장부 「스타일 방식」대로 이 폴더에 둔다
 - FSD가 아닌 레포는 그 레포의 컴포넌트 폴더(예: `components/<이름>/`)에 같은 묶음을 둔다. 기존 레포의 다른 꼴은 장부에 적고 과제마다 옮기지 않는다
 
+## 스타일 (tailwind)
+
+새 레포의 기본이다. 기존 레포는 장부 「스타일 방식」을 따른다. 아래는 쓰는 법이다. 토큰 이름 · 값은 디자인 시스템이 정하고 여기 적지 않는다.
+
+- 유틸리티 클래스로 쓴다. 컴포넌트 스타일 파일을 두지 않는다. 전역 CSS는 `app/styles/index.css` 하나다(Next는 `nextjs.md` 「Next에서 FSD를 쓸 때」)
+- 색 · 간격 · 글자 크기는 테마 토큰(`@theme` 변수가 만든 클래스)으로만 쓴다. 대괄호 임의 값(`w-[123px]` 같은 것)은 이유를 주석으로 단 예외만
+- 조건부 클래스는 `shared/lib/cn.ts`의 `cn()`(`clsx` + `tailwind-merge`의 `twMerge`) 하나로 합친다. 클래스 문자열을 직접 이어 붙이지 않는다
+- 변형(크기 · 강조 같은 것)이 있는 부품은 변형 함수(`class-variance-authority`의 `cva`)로 컴포넌트 파일 한 곳에 정의한다
+- `@apply`를 쓰지 않는다. 긴 클래스가 반복되면 컴포넌트로 뺀다
+- 표시 부품은 자기 바깥 여백(`m-*`)을 갖지 않는다. 배치 · 간격은 부모가 정한다. 부품은 `className`을 받아 `cn()`으로 자기 클래스 뒤에 합친다
+- 클래스 순서는 `prettier-plugin-tailwindcss`가 정한다. 손으로 정렬하지 않는다
+
+## 로딩 · 에러 경계
+
+- 섹션은 `useSuspenseQuery`로 읽는다. 따로 로딩되는 섹션마다 경계를 두고, 페이지와 앱 최상단에도 경계를 둔다
+- 경계는 `shared/ui/async-boundary`의 `AsyncBoundary`(`pendingFallback` · `rejectedFallback({ error, reset })`) 하나로 쓴다. `AsyncBoundary`는 TanStack Query `QueryErrorResetBoundary` · `@suspensive/react` `ErrorBoundary` · `Suspense`를 묶는다. 다시 시도하면 쿼리 에러도 같이 지운다
+- 에러 경계의 세부는 `@suspensive/react`를 쓴다: `ErrorBoundary`(`resetKeys` · `shouldCatch` · `onError`) · 여러 경계를 한 번에 되돌리는 `ErrorBoundaryGroup`(`blockOutside`로 바깥 그룹의 되돌리기를 막는다)
+- 인증 에러(401 같은 것)는 섹션 경계가 잡지 않고 위로 던져 전역에서 처리한다(`shouldCatch`로 거른다)
+
+## 폼
+
+- 폼은 react-hook-form + zod 리졸버(`@hookform/resolvers/zod`의 `zodResolver`)로 쓴다
+- 폼 스키마는 `features/<행동>/model/`에 둔다. 폼 값 타입과 API 요청 타입은 따로 두고, 바꾸는 함수(`model/`)로 잇는다
+- 제출은 뮤테이션 훅(`hooks.md` 「서버 상태 쓰기와 무효화」)으로 한다
+- 서버가 돌려준 필드 에러(problem+json)는 `setError("<필드>", { type: "server", message })`로 그 칸에 붙인다. 칸이 없는 서버 에러는 `setError("root.serverError", …)`
+
 ## 린트가 막는 것 · 못 막는 것
 
-막는다(기준: stack-kits main c761456 `react-vite/eslint.config.js`): 렌더 중 시각 · 난수(`react-hooks/purity`) · 파생 값을 effect로 맞추기(`react-hooks/set-state-in-effect`) · 상태 원본 변경(`local/no-mutation-in-set-state` · `react-hooks/immutability`) · JSX 속성의 여러 줄 화살표 · 화살표 함수 · 콜백 순서(`no-restricted-syntax`) · 300줄(`max-lines`, 경고). 렌더 경로 `try/catch`는 자식 오류를 잡는 경우만 막는다(`react-hooks/error-boundaries`).
+막는다(기준: stack-kits v0.4.0 `react-vite/eslint.config.js`): 렌더 중 시각 · 난수(`react-hooks/purity`) · 파생 값을 effect로 맞추기(`react-hooks/set-state-in-effect`) · 상태 원본 변경(`local/no-mutation-in-set-state` · `react-hooks/immutability`) · JSX 속성의 여러 줄 화살표 · 화살표 함수 · 콜백 순서(`no-restricted-syntax`) · 300줄(`max-lines`, 경고) · 표시 부품(`shared/ui` · `entities/*/ui`)의 서버 상태 도구 import(`no-restricted-imports`, `@tanstack/react-query` · `swr`) · 딸린 파일은 한 폴더 · 파일 이름 = 폴더 이름(`local/component-folder`) · 밖에서는 `index.ts`로만(`local/relative-import` · `no-restricted-imports`). 렌더 경로 `try/catch`는 자식 오류를 잡는 경우만 막는다(`react-hooks/error-boundaries`).
 
-kit에 아직 없음: 표시 부품의 서버 상태 도구 import · 딸린 파일은 한 폴더 · 파일 이름 = 폴더 이름.
+kit에 아직 없음: 표시 부품의 zustand 스토어 import · 접근성 권장 규칙(`eslint-plugin-jsx-a11y`의 `flatConfigs.recommended`).
 
-못 막는다(리뷰로 본다): 규칙을 `model`로 빼는 것 · 습관적 `memo` · `useCallback` · 쪼갤 신호 — 무엇이 규칙인지, 비싼지 판단이 든다.
+못 막는다(리뷰로 본다): 규칙을 `model`로 빼는 것 · 습관적 `memo` · `useCallback` · 쪼갤 신호 — 무엇이 규칙인지, 비싼지 판단이 든다. 「스타일 (tailwind)」 절의 쓰는 법(토큰만 · `cn()` · 변형 함수 · `@apply` · 바깥 여백) — kit에 tailwind 린트가 없다.
--- a/plugins/claude-harness/templates/stacks/fe/rules/hooks.md
+++ b/plugins/claude-harness/templates/stacks/fe/rules/hooks.md
@@ -12,13 +12,40 @@
 | 뺄 때 | 외부 시스템과 맞추는 effect를 쓸 때, 쓰임새 이름의 훅으로 감쌀지 먼저 본다 · 같은 상태 로직이 두 곳 이상에서 필요할 때 · 상태 · effect가 섞여 화면 코드가 안 읽힐 때(제안) |
 | 빼지 않을 때 | 작은 중복(`useState` 하나) · 훅을 부르지 않는 계산(`model/` 순수 함수, 범용 유틸은 `lib/`, 이름에 `use`를 붙이지 않는다) · `useEffect`만 감싼 생명주기 훅(`useMount` 등) · JSX를 돌려주는 것(컴포넌트로, 제안) |
 | 이름 | `use` + 대문자. 무엇을 하는지 말하고 어떻게 하는지는 말하지 않는다(`useChatRoom` ✅ · `useIntervalEffect` ❌) |
-| 상태 공유 | 훅은 로직을 나눠 쓰고 상태는 부르는 곳마다 따로다. 두 컴포넌트가 같은 값을 봐야 하면 상태를 위로 올리거나 서버 상태 도구를 쓴다 |
+| 상태 공유 | 훅은 로직을 나눠 쓰고 상태는 부르는 곳마다 따로다. 같은 값을 여러 곳이 봐야 하면 아래 「상태 공유」 절의 사다리로 둘 곳을 고른다 |
 | 입력과 반환 | 입력은 원시값이나 `Options` interface 객체 하나(`typescript.md`). 반환은 값 하나면 그 값, 둘 이상이면 이름 있는 객체(`{ data, isLoading }`). 튜플은 부르는 쪽이 이름을 정하는 짝 둘일 때만(제안) |
 | effect 감싸기 | 훅 안 effect 하나는 외부 시스템 하나와 맞춘다(제안). 받은 콜백을 effect 안에서 부르면 `useEffectEvent`로 감싸 deps에서 뺀다. Effect Event는 그 effect 옆에 두고 다른 곳에 넘기지 않는다 |
 | 컴포넌트와 훅의 경계 | 훅은 상태 · effect · 이벤트 처리, 컴포넌트는 화면을 맡는다. 화면 · 섹션 컴포넌트는 데이터 동기화 effect를 직접 쓰지 않고 훅을 부른다. 표시 부품은 데이터를 props로 받는다(`react-components.md`) |
+| 서버 상태 | 서버 상태는 TanStack Query로 다룬다. `useEffect`로 불러오지 않는다. 데이터와 무관한 effect(포커스 · 스크롤 같은 것)는 화면에 둬도 된다. 쿼리 키 · `queryOptions` 팩토리는 `entities/<도메인>/api/`, 그것을 부르는 훅은 `model/`. Next는 `nextjs.md` 「데이터」를 따른다(제안) |
 | 자리 | 늘 그 슬라이스의 `model/`. 컴포넌트 하나만 써도, 서버 상태 훅도 `model/`이고 요청 함수는 `api/`. `lib/`은 훅이 아닌 유틸. 도메인과 무관한 범용 훅은 `shared/model`(하네스 레포 ADR-032 D4) |
 | 테스트 | 훅 파일은 짝 단위 테스트를 강제하지 않는다. 그 훅을 쓰는 `features` · `widgets` 통합 테스트가 맡는다(하네스 레포 ADR-032 D4) |
 
+## 서버 상태 쓰기와 무효화
+
+- 쿼리 키는 `entities/<도메인>/api/`의 계층형 팩토리로 만든다: `all` → `lists` → `list(필터)` → `detail(id)`. 키를 다른 곳에서 손으로 다시 쓰지 않는다
+- 뮤테이션 훅은 `features/<행동>/model/`, 요청 함수는 `features/<행동>/api/`
+- 성공하면 영향받는 키를 접두사로 무효화한다(`invalidateQueries({ queryKey })`는 접두사로 맞춘다). 다른 도메인의 키도 영향받으면 같이 무효화한다
+- 응답이 바뀐 대상을 돌려주면 상세는 `setQueryData`로 바로 넣고, 목록은 무효화한다
+- 낙관적 업데이트는 즉시 반응이 필요한 곳만 쓴다. 실패하면 이전 값으로 되돌린다(`onMutate`에서 이전 값을 돌려주고 `onError`에서 되돌림)
+
+## 상태 공유
+
+같은 값을 두 곳 이상이 봐야 하면 위에서부터 맞는 칸 하나를 고른다(제안).
+
+| 값의 성격 | 둘 곳 |
+|---|---|
+| 서버 데이터 | TanStack Query 캐시. 스토어에 복사하지 않는다 |
+| 새로고침해도 남아야 하는 값(필터 · 페이지 번호) | URL |
+| 한 컴포넌트만 쓰는 값 | `useState` |
+| 가까운 부모 · 자식이 같이 쓰는 값 | props. 단계가 깊으면 `children` 조합으로 줄인다 |
+| 다른 값에서 계산되는 값 | 저장하지 않고 렌더 중 계산 |
+| 위 칸이 다 아니고, 도메인 상태를 먼 여러 곳이 읽고 쓴다 | zustand 스토어 |
+
+- 자리: 스토어는 `entities/<도메인>/model/`. 도메인이 없으면 `shared/model/`. 모달 열림 · 탭 같은 UI 상태는 zustand에 넣지 않는다
+- 범위 스토어(화면 · 위젯마다 따로 만드는 스토어): 만드는 함수(`createStore`) · Context · 읽기 훅(`useStore(store, selector)`)은 `entities/<도메인>/model/`에 둔다. Provider를 다는 것은 위 레이어(`pages` · `widgets`)다. Provider 자리는 스토어를 `useState(() => create…Store(props))`로 한 번만 만든다(zustand 공식 문서 「Initialize state with props」 꼴)
+- 도메인끼리: 위 레이어에서 두 도메인을 같이 읽어 조립하는 것이 먼저다. `@x` 슬롯은 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다(`fsd.md` §2)
+- 쓰는 법: selector로 필요한 조각만 구독한다 · 계산되는 값은 스토어에 저장하지 않는다 · 표시 부품은 스토어를 import 하지 않고 props로 받는다 · 테스트마다 스토어를 처음 상태로 되돌린다(`testing-fe.md`)
+
 ## 훅 규칙 기본
 
 - 컴포넌트와 커스텀 훅의 맨 위에서, 일찍 return 하기 전에 부른다
@@ -35,8 +62,6 @@
 
 ## 린트가 막는 것 · 못 막는 것
 
-막는다(기준: stack-kits main c761456 `react-vite/eslint.config.js`): 훅 규칙 기본(`react-hooks/rules-of-hooks`) · 훅 순서(`local/hooks-order`).
+막는다(기준: stack-kits v0.4.0 `react-vite/eslint.config.js`): 훅 규칙 기본(`react-hooks/rules-of-hooks`) · 훅 순서(`local/hooks-order`) · 생명주기 훅 이름(`useMount` · `useUnmount` · `useUpdateEffect` · `useEffectOnce`) 선언 · `ui` · `api` · `lib` · `config` 파일의 `use[A-Z]` 선언(`no-restricted-syntax`).
 
-kit에 아직 없음: 생명주기 훅 이름(`useMount` · `useUnmount` · `useUpdateEffect` · `useEffectOnce`) 선언 · `ui` · `api` · `lib` · `config` 파일의 `use[A-Z]` 선언. 둘 다 목록 밖 이름이나 `use`로 시작하지 않는 훅은 잡지 못한다.
-
-못 막는다(리뷰로 본다): 하나의 관심사 · 이름이 하는 일을 말하는지 — 뜻 판단이 든다.
+못 막는다(리뷰로 본다): 하나의 관심사 · 이름이 하는 일을 말하는지 — 뜻 판단이 든다. 생명주기 훅 목록 밖 이름이나 `use`로 시작하지 않는 훅 — 이름으로만 잡는다. `useEffect`로 서버 데이터를 불러오는 것 · 상태 공유 사다리 — kit에 린트가 없다.
--- a/plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md
+++ b/plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md
@@ -20,10 +20,24 @@
 
 ## 통합 (Vitest + Testing Library + MSW)
 
-- 렌더는 `shared/test/render.tsx` 하나로. 앱이 쓰는 프로바이더(예: QueryClient · MemoryRouter)를 여기서 감싼다. 테스트마다 프로바이더를 새로 조립하지 않는다
-- HTTP는 MSW로 고정한다. 핸들러는 엔티티마다 `entities/<도메인>/api/<도메인>.msw.ts` 하나 — 테스트 · 스토리가 같은 것을 쓴다. 핸들러 자체는 테스트하지 않는다
+- 렌더는 `shared/test/render.tsx`의 헬퍼 하나로. 테스트마다 프로바이더를 새로 조립하지 않는다
+  - 헬퍼는 부를 때마다 새 QueryClient를 만들고 재시도를 끈다. 만드는 함수 `createQueryClient`는 `shared/api`에 두고 `app/providers/`와 헬퍼가 같이 쓴다. 테스트끼리 클라이언트를 같이 쓰면 앞 테스트의 캐시가 남고, 재시도가 켜져 있으면 실패 화면 테스트가 재시도만큼 늦어진다(TanStack Query 공식 「Testing」)
+  - `shared`는 `app`을 import 할 수 없다. 그래서 헬퍼는 `app/providers/`를 다시 쓰지 않고 테스트에 필요한 프로바이더(QueryClient · 라우터)를 직접 감싼다
+  - 범위 스토어처럼 슬라이스가 가진 Provider와 그 초기값은 테스트가 헬퍼 옵션으로 넘긴다. `shared`는 `entities`를 import 할 수 없어서다
+- zustand 전역 스토어는 테스트마다 처음 상태로 되돌린다. 방법은 zustand 공식 「Testing」 안내의 `__mocks__/zustand.ts` 꼴이다(Vitest는 설정 파일에서 `vi.mock('zustand')`, `__mocks__`는 Vitest `root` 아래). 범위 스토어는 렌더마다 새로 만들어져 따로 되돌리지 않는다
 - 쿼리는 `getByRole` → `getByLabelText` 순. 입력은 `userEvent`. 클래스명 · 구현 세부를 단언하지 않는다
 
+## MSW
+
+- HTTP는 MSW로 고정한다. 핸들러는 흉내 내는 요청 함수 옆 한 곳에 둔다: 읽기는 `entities/<도메인>/api/<도메인>.msw.ts`, 쓰기는 `features/<행동>/api/<행동>.msw.ts`. 컴포넌트 폴더에는 `.msw.ts`를 두지 않는다
+- 상황마다 함수 하나로 내보낸다(예: `articleHandlers.list(rows)` · `articleHandlers.listProblem()`). 테스트 · 스토리가 같은 함수를 쓴다. 핸들러 자체는 테스트하지 않는다
+- `http` · `HttpResponse`는 `msw/http`에서 가져온다(MSW 3에서 `msw` 뿌리에서 옮겨졌다)
+- 장치는 `shared/msw/`에 둔다. `server.ts`는 `setupServer()`(`msw/node`), `browser.ts`는 `setupWorker()`(`msw/browser`)이고 둘 다 핸들러 없이 만든다. 전역 기본 핸들러는 두지 않는다
+- 테스트는 `server.use(…)`로 그 테스트의 상황만 넣는다. 설정 파일은 `beforeAll`에서 `server.listen({ onUnhandledFrame: "error" })`, `afterEach`에서 `server.resetHandlers()`, `afterAll`에서 `server.close()`를 부른다. 핸들러 없는 요청은 실패라 진짜 네트워크로 새지 않는다
+- `shared/test/`에는 렌더 헬퍼처럼 테스트에만 쓰는 것만 둔다
+- 스토리는 같은 핸들러 함수를 `parameters.msw`에 넣는다(`msw-storybook-addon`, `.storybook/preview.ts`의 `mswLoader()`). 워커 스크립트 `mockServiceWorker.js`는 `npx msw init public --save`로 `public/`에 둔다. `--save`가 자리를 `package.json`에 적어 `msw`를 설치할 때마다 스크립트 판이 맞춰진다
+- 개발 서버의 가짜 API는 `app`이 켠다(`fsd.md` §1)
+
 ## 엣지 5축을 사용자 장면으로
 
 축 정의와 질문은 공통 `testing.md` §2가 정본이다. FE는 같은 축을 사용자가 화면에서 겪는 장면으로 옮겨 묻는다. 엣지 케이스는 이 기능의 의도를 얼마나 이해했는지 보여 주고, FE 테스트는 사용자 관점으로 깊게 팔수록 좋은 테스트가 된다. 아래는 예시다. 기능마다 이 기능의 사용자가 실제로 할 행동으로 바꿔 쓴다.
@@ -64,8 +78,6 @@
 
 ## 린트가 막는 것 · 못 막는 것
 
-막는다(기준: stack-kits main c761456 `react-vite/eslint.config.js`): `src/**/*.test.*`의 Given/When/Then 접두(`no-restricted-syntax`).
+막는다(기준: stack-kits v0.4.0 `react-vite/eslint.config.js`): `src/**/*.test.*`와 E2E(`e2e/**/*.ts`)의 Given/When/Then 접두(`no-restricted-syntax`) · 테스트 · 스토리가 대상과 같은 폴더에 있는지(`local/colocated-test`).
 
-kit에 아직 없음: E2E 스펙(`e2e/**`)의 Given/When/Then 접두 · 테스트 · 스토리가 대상과 같은 폴더에 있는지.
-
 못 막는다(리뷰로 본다): 어느 자리를 어느 도구로 테스트할지 · 재사용 컴포넌트인지 — 판단이 든다.
--- a/plugins/claude-harness/templates/stacks/fe/rules/e2e.md
+++ b/plugins/claude-harness/templates/stacks/fe/rules/e2e.md
@@ -58,8 +58,6 @@
 
 ## 린트가 막는 것 · 못 막는 것
 
-막는다: 없음(기준 kit c761456은 `e2e/**`를 린트하지 않는다).
+막는다(기준: stack-kits v0.4.0 `react-vite/eslint.config.js`): 스펙(`e2e/specs/**`)이 `@playwright/test`를 바로 import 하는 것(`no-restricted-imports`) · `page.route` 첫 인자로 URL glob 문자열을 넘기는 것 · Given/When/Then 접두(`no-restricted-syntax`, `e2e/**/*.ts`) · 폴더 · 파일 이름 kebab-case(`check-file/filename-naming-convention` · `check-file/folder-naming-convention`).
 
-kit에 아직 없음: 스펙이 `e2e/fixtures` 밖에서 `@playwright/test`를 import 하는 것 · `page.route`에 URL glob을 넘기는 것 · 스펙의 Given/When/Then 접두.
-
 못 막는다(리뷰 · 실행으로 본다): `data-testid`가 정말 필요한지(판단) · 스텁 기본 응답 501(실행 동작이라 테스트로 본다).
--- a/plugins/claude-harness/templates/stacks/fe/nextjs/rules/nextjs.md
+++ b/plugins/claude-harness/templates/stacks/fe/nextjs/rules/nextjs.md
@@ -8,13 +8,17 @@
 
 - 기본은 서버 컴포넌트다. `"use client"`는 상태·이벤트·브라우저 API가 필요한 **가장 아래 잎 컴포넌트**에만 붙인다. 위쪽에 붙이면 그 아래 트리 전체가 클라이언트 번들이 된다.
 - 비밀값은 서버에서만 읽는다. `NEXT_PUBLIC_` 접두사가 붙은 환경변수는 브라우저로 나간다 — 토큰·키에 쓰지 않는다.
-- 서버 전용 모듈(DB·시크릿을 만지는 것)은 `import "server-only"`로 클라이언트 import를 빌드에서 막는다.
+- 서버 전용 모듈(DB·시크릿을 만지는 것)은 `import "server-only"`로 클라이언트 import를 빌드에서 막는다. 서버 전용 환경 값도 `server-only`를 붙인 모듈 한 곳에서 읽어 내보낸다.
 
 ## 데이터
 
-- API 타입은 생성물(`src/api/generated/` 등 OpenAPI → orval, 또는 공유 zod 패키지)에서만 import한다. **손으로 쓴 응답 타입 금지** — 서버가 바뀐 날 조용히 틀어진다.
+- API 타입은 생성물(FSD면 `shared/api`(`fsd.md`), 아니면 레포의 생성물 자리. OpenAPI → orval, 또는 공유 zod 패키지)에서만 import한다. **손으로 쓴 응답 타입 금지** — 서버가 바뀐 날 조용히 틀어진다.
 - 서버 응답을 믿지 않는 경계(외부 API)는 zod로 parse한다.
-- 서버 상태는 TanStack Query(클라이언트) 또는 서버 컴포넌트 fetch 중 하나로 정하고 섞지 않는다. 결정은 ADR에 남긴다.
+- 서버 상태는 데이터마다 주인을 하나 정한다. 같은 데이터를 두 방식으로 불러오지 않는다.
+  - 읽기는 서버 컴포넌트 fetch + Next 캐시 · 재검증, 쓰기는 Server Action + 재검증이 기본이다.
+  - TanStack Query는 페이지 이동 없이 클라이언트에서 데이터가 바뀌는 곳(무한 스크롤 · 주기적 다시 불러오기 · 낙관적 업데이트 · 입력 중 검색)에만 쓴다. 클라이언트에서 `useEffect`로 불러오지 않는다.
+  - 서버에서 미리 불러와 클라이언트 캐시에 넘기는 방식(prefetch + hydration)을 기본으로 쓰지 않는다. 캐시가 둘이 되고 코드가 는다.
+  - 어느 데이터를 어느 방식으로 다루는지는 장부 「서버 상태 도구와 키 규칙」에 적는다.
 - 캐시·재검증 동작은 Next 메이저 버전마다 기본값이 바뀌어 왔다. 추측하지 말고 **설치된 버전 문서**(`node_modules/next/dist/docs/`, 없으면 context7)를 확인한 뒤 명시적으로 적는다.
 
 ## 라우트
@@ -37,11 +41,16 @@
 
 ## Next에서 FSD를 쓸 때
 
-FSD 자리는 `fsd.md`를 따른다.
+Next가 정한 것(라우팅 폴더 · 특수 파일 · 서버/클라이언트 경계 · `proxy.ts` · 캐시 · 재검증 · Server Action)은 Next를 따른다. Next가 정하지 않은 빈자리(도메인 코드 자리 · 생성물 자리 같은 것)는 `fsd.md`로 채운다. 아래 레이어 이름과 자리는 FSD 공식 문서 「Usage with Next.js」를 따른다.
 
-- 라우트 폴더는 루트 `app/`에 둔다. `page.tsx` · `layout.tsx`는 `src/pages/<화면>`을 불러 조립만 한다
-- FSD 레이어는 `src/`에 둔다. 루트에 `app`이 있으면 라우터가 `src/app` · `src/pages`를 무시해서 FSD 레이어와 부딪치지 않는다
-- `proxy.ts` 자리(루트 · `src/`)는 공식 문서 두 쪽이 다르게 적는다. 확인 필요
+- 라우트 폴더는 루트 `app/`에 두고, FSD 레이어는 `src/`에 둔다
+- FSD의 `app` · `pages` 레이어는 이름을 `_app` · `_pages`로 바꾼다. Next 폴더 이름과 겹치지 않게 하기 위해서다. Next 레포에서는 `fsd.md`의 `app/` · `pages/`를 `src/_app/` · `src/_pages/`로 읽는다
+- 라우트 파일 `page.tsx`는 `_pages`의 페이지를 다시 내보내기만 한다. 예: `export { ArticlesPage as default, metadata } from '@/_pages/articles'`. `layout.tsx`도 조립만 한다
+- 서버 전용 모듈(서버 컴포넌트 · `server-only` 데이터 함수)을 내보내는 슬라이스는 `index.server.ts`를 public API로 더해 거기서 내보낸다. `index.ts`에 섞으면 클라이언트 컴포넌트가 그 슬라이스를 import 할 때 서버 전용 코드가 클라이언트 쪽으로 번져 빌드가 깨질 수 있다
+- 읽기 함수와 그 캐시 · 재검증 설정은 같은 자리(`api/`)에 둔다
+- `proxy.ts`는 라우트 폴더 `app/`과 같은 높이, 곧 루트에 둔다(Next 공식 `proxy.ts` 문서)
+- Server Action은 쓰기라 `features/<행동>/api/`에 둔다(제안: FSD 공식 안내에 자리가 없어 빈자리 원칙으로 정했다)
+- 전역 프로바이더(TanStack Query를 쓰면 `QueryClientProvider`)는 `src/_app/providers/`의 클라이언트 컴포넌트, 전역 CSS는 `src/_app/styles/index.css`에 두고 루트 `app/layout.tsx`가 감싸거나 불러온다(제안: 같은 이유)
 
 ## 테스트
 
@@ -49,4 +58,4 @@
 
 ## 린트가 막는 것 · 못 막는 것
 
-nextjs kit은 `eslint-config-next`만 쓰고 FSD 린트가 없다(stack-kits main c761456). FSD 경계 린트는 kit에 아직 없음이고, 다음 stack-kits 재정비 넘김 목록 항목이다. 그때까지 `fsd.md`의 규칙은 리뷰로 본다.
+nextjs kit은 `eslint-config-next`만 쓰고 FSD 린트가 없다(stack-kits v0.4.0). FSD 경계 린트는 kit에 아직 없음이고, 다음 stack-kits 재정비 넘김 목록 항목이다(레이어 이름은 `_app` · `_pages`). 그때까지 `fsd.md`의 규칙은 리뷰로 본다.
--- a/plugins/claude-harness/templates/stacks/fe/react-vite/pack.md
+++ b/plugins/claude-harness/templates/stacks/fe/react-vite/pack.md
@@ -10,7 +10,7 @@
 
 ## 검증 명령 후보 — 하나씩 실행해 통과한 것만 `verify`에
 
-스크립트 이름은 kit `apps/web/package.json`과 kit README 검증 표가 정본이다(stack-kits v0.2.0 실측: `format:check` · `lint`=`eslint .` · `typecheck`=`tsc --noEmit` · `test`=`vitest run` · `build`=`vite build`, 다섯을 묶은 `verify`).
+스크립트 이름은 kit `apps/web/package.json`과 kit README 검증 표가 정본이다(stack-kits v0.4.0 실측: `format:check` · `lint`=`eslint .` · `typecheck`=`tsc --noEmit` · `test`=`vitest run --project unit` · `build`=`vite build`, 다섯을 묶은 `verify`. 스토리 play는 `test:stories`(`--changed`) · `test:stories:all`로 따로 돈다).
 
 | 키 | 후보 (위에서부터 시도) | 비고 |
 |---|---|---|
--- a/plugins/claude-harness/templates/stacks/fe/ledger/frontend.md
+++ b/plugins/claude-harness/templates/stacks/fe/ledger/frontend.md
@@ -28,16 +28,17 @@
 |---|---|---|---|
 | 폴더 구조 | 규칙 따름: `fsd.md` | | |
 | 레이아웃 | | | |
+| 스타일 방식 | 규칙 따름: tailwind(`react-components.md` 「스타일 (tailwind)」) | | |
 
 ## 서버 데이터와 폼
 
 | 항목 | 결정 | 이유 | 짝 테스트 |
 |---|---|---|---|
-| 서버 상태 도구와 키 규칙 | | | |
-| 바꾼 뒤 무효화 | | | |
+| 서버 상태 도구와 키 규칙 | 규칙 따름: react-vite는 TanStack Query, 키 · `queryOptions` 팩토리는 `entities/<도메인>/api/`(`hooks.md`) · nextjs는 읽기 서버 컴포넌트 fetch · 쓰기 Server Action, TanStack Query는 클라이언트에서 바뀌는 곳만(`nextjs.md` 「데이터」) | | |
+| 바꾼 뒤 무효화 | 규칙 따름: react-vite는 성공하면 영향받는 키를 접두사로 무효화, 응답이 바뀐 대상을 주면 상세는 `setQueryData` · 목록은 무효화, 낙관적 업데이트는 즉시 반응이 필요한 곳만(`hooks.md` 「서버 상태 쓰기와 무효화」) · nextjs는 Server Action + 재검증(`nextjs.md` 「데이터」) | | |
 | 로딩 · 빈 결과 · 오류 표시 | | | |
 | 두 번 처리되면 안 되는 제출 | | | |
-| 폼 검증 | | | |
+| 폼 검증 | 규칙 따름: react-hook-form + `zodResolver`, 폼 스키마는 `features/<행동>/model/`, 서버 필드 에러는 `setError`로 그 칸에(`react-components.md` 「폼」) | | |
 
 ## 로그인과 보안
 
@@ -45,7 +46,7 @@
 |---|---|---|---|
 | 토큰 보관과 요청에 붙이기 | | | |
 | 401 처리 | | | |
-| 공개 환경 변수에 넣을 값 | | | |
+| 공개 환경 변수에 넣을 값 | 규칙 따름: react-vite는 `VITE_` 값이 브라우저로 나가니 비밀값을 넣지 않고, 읽기는 `shared/config/env.ts` 한 곳(`fsd.md` 3절) · nextjs는 서버 전용 값을 `server-only` 모듈 한 곳에서 읽는다(`nextjs.md` 「서버 / 클라이언트 경계」) | | |
 | 사용자 입력 출력 | | | |
 
 ## 성능 · 캐시 · 배포
````
