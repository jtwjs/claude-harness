# ADR — kit-rules

> 번호는 지휘(`conductor`)가 발급했다: ADR-035(2026-12-04, D1~D7 한 장). 원문은 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(설계서 최종본, 사용자 승인 2026-12-04, 381983b)와 [RULES-DIFF.md](RULES-DIFF.md)(규칙 diff, 사용자 승인 2026-12-04)다. 이슈 없음. 줄 번호는 main 35cfa71 기준이다. 라이브러리 이름 · API의 출처(레포 · 커밋 · 날짜)는 설계서 맥락 「공식 문서에서 확인한 것」에 있다.

## ADR-035 프론트 규칙을 사용자 스택(TanStack Router · TanStack Query · zustand · tailwind · msw)과 kit v0.4.0 실물에 맞추고, 플러그인 글의 하네스 ADR 번호를 검사로 지킨다

- 상태: 결정 (2026-12-04). D1~D7 주체는 아래 표. 열린 결정 0
- 맥락: 하네스 프론트 규칙은 kit v0.4.0이 막는 린트를 「kit에 아직 없음」이라고 적고, 화면 파일 꼴이 kit 린트와 어긋나고, 사용자 스택의 라우터 · 서버 상태 · 스타일 · MSW 자리가 비어 있었다. 플러그인 글은 깐 레포에 없는 하네스 ADR을 번호만으로 78곳에서 가리켰다(설계서 2. 문제)
- ADR 조건(`skills/sdd/references/design.md` 「끝」 3번): 되돌리기 비싸다(규칙 템플릿이 설치 레포의 `.claude/rules/`가 되고 kit도 따라 바뀐다. 되돌리면 설치 레포 코드 자리까지 옮겨야 한다) · 규칙 글은 「무엇을」만 적어 왜 이 라이브러리 · 이 자리인지 코드로 알 수 없다 · 결정마다 버린 방법이 있다

### 결정할 것

| # | 정할 것 | 선택지 | 고른 것 | 주체 |
|---|---|---|---|---|
| D1 | React 라우팅과 `app/` 안 구조 | TanStack Router 파일 기반 · 코드 기반 라우트 트리(`app/routes/router.tsx`) | TanStack Router 파일 기반, `src/routes/`는 FSD 밖, 얇은 라우트 파일, 경로 상수 파일 없음 | 사용자(2026-12-04) |
| D2 | 서버 상태를 다루는 방법 | TanStack Query · 화면 `useEffect` 예외 · Next는 prefetch + hydration 기본 | react-vite는 TanStack Query만, nextjs는 서버 컴포넌트 fetch + Server Action이 기본이고 TanStack Query는 클라이언트에서 바뀌는 곳만 | 사용자(AI 추천 수용, 2026-12-04) |
| D3 | Next와 FSD가 부딪칠 때 | Next가 정한 것은 Next, 빈자리는 FSD · 루트 `app`이 있으면 이름 그대로 | Next 원칙, 레이어 이름 `_app` · `_pages`, 라우트 파일은 다시 내보내기만 | 사용자(AI 추천 수용, 2026-12-04) |
| D4 | 에러 · 로딩 경계 | `@suspensive/react` 전부 · 전부 직접 · 라이브러리 + 묶음 경계만 직접 | `@suspensive/react`의 `ErrorBoundary` · `ErrorBoundaryGroup` · `Suspense` + `shared/ui/async-boundary`의 `AsyncBoundary`만 직접 | 사용자(2026-12-04) |
| D5 | MSW 장치와 핸들러 자리 | `shared/msw` + 요청 함수 옆 핸들러 · 컴포넌트 폴더 `.msw.ts` · `msw/vite` 플러그인 | `shared/msw/server.ts` · `browser.ts`(핸들러 없음), 핸들러는 흉내 내는 요청 함수 옆, 개발 서버 워커는 `app`이 켬 | 사용자(AI 추천 수용, 2026-12-04) |
| D6 | 스타일 규칙 | tailwind 쓰는 법 7개 · 도구 중립 · 그대로 | tailwind 쓰는 법 7개(원칙만, 토큰 이름 · 값 없음) | 사용자(AI 추천 수용, 2026-12-04) |
| D7 | ADR 번호 검사 범위 · 단위 · 예외 | 스킬 + 템플릿 · 플러그인 전체 · 스킬만 / 번호마다 · 줄마다 / 백틱 예시 예외 · 자리 표시 · 허용 목록 파일 | 스킬 + 템플릿, 번호마다, 백틱 안 예시와 「트랙, ADR-026」만 예외 | 사용자(AI 추천 수용, 2026-12-04) |

### 결정

1. React(Vite) 레포는 TanStack Router 파일 기반 라우팅을 쓴다. 라우트 파일은 `src/routes/`에 두고 FSD 레이어 밖이다. 라우트 파일은 `pages` 페이지 붙이기 · `validateSearch`(스키마는 `pages/<화면>/model/`) · `loader`(`context.queryClient.query({ ...옵션, staleTime: 'static' })`)만 한다. `src/routeTree.gen.ts`는 손대지 않는다. `app/`은 `main.tsx` · `app.tsx`(`createRouter` · `Register` · `RouterProvider`) · `providers/app-providers.tsx` · `styles/index.css`다. 타입 등록으로 `Link` 경로가 검사되어 경로 상수 파일을 두지 않는다(D1)
2. react-vite의 서버 상태는 TanStack Query로 다루고 `useEffect`로 불러오지 않는다. 데이터와 무관한 effect는 그대로 둔다. nextjs는 데이터마다 주인을 하나 정하고, 읽기는 서버 컴포넌트 fetch + Next 캐시 · 재검증, 쓰기는 Server Action + 재검증이 기본이다. TanStack Query는 페이지 이동 없이 클라이언트에서 바뀌는 곳만 쓴다(D2)
3. Next 레포에서 Next가 정한 것(라우팅 폴더 · `proxy.ts` 자리)은 Next를 따르고, 빈자리는 FSD가 채운다. 라우트는 루트 `app/`, FSD 레이어는 `src/`의 `_app` · `_pages` 등이다. 라우트 파일은 `@/_pages/...`를 다시 내보내기만 하고, 서버 전용 public API는 `index.server.ts`다. Server Action 자리(`features/<행동>/api/`)와 프로바이더 자리는 공식 근거가 없어 규칙에 「제안」으로 표시한다(D3)
4. 섹션은 `useSuspenseQuery`로 읽고, 따로 로딩되는 섹션 · 페이지 · 앱 최상단에 경계를 둔다. 경계는 `AsyncBoundary`(`QueryErrorResetBoundary` + `@suspensive/react` `ErrorBoundary` + `Suspense`) 하나로 쓰고, 세부는 `@suspensive/react`의 `resetKeys` · `shouldCatch` · `onError` · `ErrorBoundaryGroup`(`blockOutside`)을 쓴다. 인증 에러는 `shouldCatch`로 걸러 위로 던진다(D4)
5. `shared/msw/server.ts`(`setupServer()`) · `browser.ts`(`setupWorker()`)는 핸들러 없이 만든다. 핸들러는 흉내 내는 요청 함수 옆 `*.msw.ts`(읽기 `entities`, 쓰기 `features`)에 상황별 함수로 두고, 테스트가 `server.use()`로 넣는다. 컴포넌트 폴더에 `.msw.ts`를 두지 않는다. 개발 서버 워커는 `app/main.tsx`가 개발 환경 플래그 안에서 동적 import로 켠다. Storybook은 `parameters.msw`, 워커 스크립트는 `public/`(`npx msw init public --save`)(D5)
6. 스타일은 tailwind 유틸리티 클래스로 쓴다. 토큰은 `@theme`, 클래스 합치기는 `shared/lib/cn.ts`의 `cn()`(clsx + tailwind-merge), 변형은 `cva`, `@apply` 없음, 바깥 여백 없음(`className`을 받아 `cn()`으로 합침), 클래스 정렬은 `prettier-plugin-tailwindcss`. 토큰 이름 · 값 · 다크 모드 · 반응형은 적지 않는다(D6)
7. `hooks/tests/adr-prefix.sh`가 `skills/` · `templates/`의 `ADR-<숫자>` 바로 앞에 「하네스 레포 」가 있는지 본다. 한 줄 안 백틱 사이와 「트랙, ADR-026」은 건너뛴다. 평소 검증 `@docs` 묶음에서 돈다. 스킬 글 78곳은 번호마다 「하네스 레포 」를 붙인다(D7)

- 설계 문서 주제: react-router · react-app-structure(D1) · server-state-tanstack · next-server-state(D2) · next-principle(D3) · async-boundary(D4) · msw-devices · msw-handlers(D5) · style-rules(D6) · adr-check-scope · adr-check-unit-and-exceptions(D7)
- 결정 주체: 위 「결정할 것」 표
- 대안(버린 방법):
  - 코드 기반 라우트 트리 `app/routes/router.tsx` + 경로 상수 `shared/config/routes.ts`(D1). 처음 판이었다. 파일 기반이면 React 규칙이 Next 라우팅 폴더와 같은 결이 되고, 타입 등록이 경로 상수 일을 대신한다
  - `loader`에서 `ensureQueryData`(D1). TanStack Query 문서가 deprecated로 표시하고 `query({ …, staleTime: 'static' })`을 대체로 적는다
  - 하네스 규칙에 화면 `useEffect` 예외(D2). 규칙이 약해진다. Next의 prefetch + hydration 기본(D2). 캐시가 둘이 되고 코드가 는다
  - Next에서 루트 `app`이 있으면 `src/app`이 무시되니 레이어 이름 그대로(D3). Next 문서상 사실은 맞지만 FSD 공식 Next 안내와 다르다
  - 경계를 전부 직접 만들기(D4). 라이브러리가 같은 꼴로 주는 `ErrorBoundary` · 그룹을 다시 짠다. `@suspensive/react-query`(D4). TanStack Query 5에 `useSuspenseQuery`가 있다
  - 컴포넌트 폴더 `.msw.ts`로 골라 묶기(D5). 같은 요청의 핸들러가 여러 곳에 생긴다. `msw/vite` 플러그인(D5). Storybook 문서가 `public/`에 `msw init`을 요구해 스크립트를 내주는 길이 둘이 된다
  - 스타일 규칙을 도구 중립으로 두기 · 그대로 두기(D6). 디자인 시스템 토큰과 상관없는 쓰는 법이라 지금 넣는다
  - 검사 범위 플러그인 전체(D7). 훅 주석 38곳까지 고쳐 PR이 커지고 리뷰 관문 경로가 바뀐다. 스킬만(D7). 템플릿 재발을 못 잡는다. 줄마다 한 번 · 예시를 자리 표시로 · 허용 목록 파일(D7). 템플릿과 꼴이 다르거나 글을 고칠 때 손볼 곳이 는다
- 결과(트레이드오프):
  - 얻는 것: 규칙의 「막는다」 줄을 믿을 수 있다. 사용자 스택의 라우터 · 서버 상태 · 스타일 · MSW · 경계 자리가 규칙 한 곳에 정해져 레포마다 다시 정하지 않는다. 번호만 적힌 하네스 ADR이 평소 검증에서 잡힌다
  - 잃는 것: 다음 kit 트랙 전까지 kit으로 시작한 레포는 규칙과 예제 · 설정이 다르다(TanStack Query · Router · zustand · tailwind · suspensive가 kit에 없다). 그동안은 규칙이 이긴다. kit 설정이 바뀌면 린트 절이 또 낡는다(기준 태그 v0.4.0을 적어 둔다). 검사는 번호 꼴이 아닌 가리킴 · 백틱 안 하네스 번호 · 이른 번호 겹침(ADR-001 · ADR-006)을 못 잡는다

### 바뀌는 앞 결정

- 하네스 레포 ADR-032(프론트 장부 · 컴포넌트 폴더) D5 · D5-b(딸린 파일 일곱 종류): `<이름>.msw.ts`가 빠져 여섯 종류가 된다(이 ADR D5). 나머지는 그대로다

### 덧붙임 — stack-kits v0.5.0 맞춤에서 정한 좁은 예외 (2026-12-04)

stack-kits v0.5.0이 이 ADR의 규칙을 kit 린트에 넣자 규칙끼리 부딪친 곳이 둘 나왔다. 새 ADR 번호는 내지 않는다. 결정 주체: kit 트랙 판단, 지휘 수용 · 사용자 승인(2026-12-04).

예외 1 — 표시 부품의 TanStack Query 막기와 `AsyncBoundary`(D4)

- 결정: 표시 부품(`shared/ui` · `entities/*/ui`)의 `@tanstack/react-query` import 막기에서 `QueryErrorResetBoundary` 하나만 허용한다(kit `react-vite/eslint.config.js`의 `allowImportNames`).
- 대안: `AsyncBoundary`를 `shared/ui` 밖(`app` · `shared/lib`)으로 옮기기, 또는 `async-boundary` 파일만 막기에서 빼기.
- 고른 이유: `QueryErrorResetBoundary`는 데이터를 가져오지 않고 실패한 쿼리를 되돌리기만 해서, 막기의 목적(표시 부품이 데이터를 쥐지 않기)을 어기지 않는다. 경계 부품의 자리(D4)도 그대로 둔다.
- 감수한 대가: 어느 표시 부품이든 `QueryErrorResetBoundary`를 import 할 수 있다. 이름 하나라 리뷰로 본다.

예외 2 — env.ts 밖 `import.meta.env` 막기와 MSW 시작(D5)

- 결정: `shared/config/env.ts` 밖의 `import.meta.env` 읽기를 막되, `app/main.tsx`의 `import.meta.env.DEV`만 허용한다(kit `react-vite/eslint.config.js`의 `noImportMetaEnvExceptDev`).
- 대안: 개발 플래그를 `env.ts`에서 내보내 `main.tsx`가 그것을 읽기, 또는 `main.tsx` 전체를 막기에서 빼기.
- 고른 이유: `import.meta.env.DEV`는 빌드 때 상수로 바뀌어 운영 번들에서 MSW 동적 import가 빠진다(kit `main.tsx` 예외 주석). fsd.md §1이 MSW 시작 자리를 `main.tsx`로 정했다. 파일 전체를 빼면 다른 값도 읽힌다.
- 감수한 대가: 값 검사 자리가 `env.ts` 한 곳이라는 규칙에 예외가 하나 생긴다. `main.tsx`는 다른 `import.meta.env` 값을 여전히 못 읽는다.
