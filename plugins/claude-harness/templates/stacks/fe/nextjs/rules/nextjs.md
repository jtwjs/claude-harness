---
paths: ["app/**", "src/app/**", "src/**/*.tsx", "src/**/*.ts", "next.config.*", "middleware.ts", "src/middleware.ts", "proxy.ts", "src/proxy.ts"]
---

# Next.js 규칙 (App Router)

## 서버 / 클라이언트 경계

- 기본은 서버 컴포넌트다. `"use client"`는 상태·이벤트·브라우저 API가 필요한 **가장 아래 잎 컴포넌트**에만 붙인다. 위쪽에 붙이면 그 아래 트리 전체가 클라이언트 번들이 된다.
- 비밀값은 서버에서만 읽는다. `NEXT_PUBLIC_` 접두사가 붙은 환경변수는 브라우저로 나간다 — 토큰·키에 쓰지 않는다.
- 서버 전용 모듈(DB·시크릿을 만지는 것)은 `import "server-only"`로 클라이언트 import를 빌드에서 막는다. 서버 전용 환경 값도 `server-only`를 붙인 모듈 한 곳에서 읽어 내보낸다.

## 데이터

- API 타입은 생성물(FSD면 `shared/api`(`fsd.md`), 아니면 레포의 생성물 자리. OpenAPI → orval, 또는 공유 zod 패키지)에서만 import한다. **손으로 쓴 응답 타입 금지** — 서버가 바뀐 날 조용히 틀어진다.
- 서버 응답을 믿지 않는 경계(외부 API)는 zod로 parse한다.
- 서버 상태는 데이터마다 주인을 하나 정한다. 같은 데이터를 두 방식으로 불러오지 않는다.
  - 읽기는 서버 컴포넌트 fetch + Next 캐시 · 재검증, 쓰기는 Server Action + 재검증이 기본이다.
  - TanStack Query는 페이지 이동 없이 클라이언트에서 데이터가 바뀌는 곳(무한 스크롤 · 주기적 다시 불러오기 · 낙관적 업데이트 · 입력 중 검색)에만 쓴다. 클라이언트에서 `useEffect`로 불러오지 않는다.
  - 서버에서 미리 불러와 클라이언트 캐시에 넘기는 방식(prefetch + hydration)을 기본으로 쓰지 않는다. 캐시가 둘이 되고 코드가 는다.
  - 어느 데이터를 어느 방식으로 다루는지는 장부 「서버 상태 도구와 키 규칙」에 적는다.
- 캐시·재검증 동작은 Next 메이저 버전마다 기본값이 바뀌어 왔다. 추측하지 말고 **설치된 버전 문서**(`node_modules/next/dist/docs/`, 없으면 context7)를 확인한 뒤 명시적으로 적는다.

## 라우트

- `page.tsx`·`layout.tsx`는 조립만 한다. 로직은 테스트 가능한 모듈로 뺀다(tdd-guard 대상이 되게).
- 로딩·에러 상태를 `loading.tsx`·`error.tsx`로 둔다. 빈 상태·에러 상태 없는 화면은 완성이 아니다.

## Next 16 (16.5, 2026-12-02 확인)

「새 레포 기본」 줄은 기존 레포에서 장부 항목으로 정한다.

- `proxy.ts`가 `middleware.ts` 자리를 잇는다. `middleware.ts`는 deprecated다
- `params` · `searchParams`는 await 해서 읽는다. 동기 접근은 없어졌다
- 캐시는 기본 동적이다. `cacheComponents: true`를 켜고 `'use cache'`로 표시한 것만 캐시한다(새 레포 기본, 기존 레포는 장부 「캐시」). 앱 전체 캐시 모델이 바뀌므로 국소 변경과 같은 PR에 섞지 않는다
- `revalidateTag(tag, profile)`는 인자 둘로 부른다(1인자는 deprecated). Server Action 안에서는 `updateTag`를 쓴다
- 외부 이미지는 `images.remotePatterns`로 연다. `images.domains`는 deprecated다
- 번들러는 Turbopack이 기본이라 설정하지 않는다. webpack 설정이 남아 있으면 보고한다
- `typedRoutes: true`: 링크 경로 오타를 타입으로 잡는다
- `reactCompiler: true`: react-hooks lint를 먼저 켜고 위반을 고친 뒤 켠다. 컴파일러는 규칙을 어긴 컴포넌트를 조용히 건너뛴다(새 레포 기본, 기존 레포는 장부)

## Next에서 FSD를 쓸 때

Next가 정한 것(라우팅 폴더 · 특수 파일 · 서버/클라이언트 경계 · `proxy.ts` · 캐시 · 재검증 · Server Action)은 Next를 따른다. Next가 정하지 않은 빈자리(도메인 코드 자리 · 생성물 자리 같은 것)는 `fsd.md`로 채운다. 아래 레이어 이름과 자리는 FSD 공식 문서 「Usage with Next.js」를 따른다.

- 라우트 폴더는 루트 `app/`에 두고, FSD 레이어는 `src/`에 둔다
- FSD의 `app` · `pages` 레이어는 이름을 `_app` · `_pages`로 바꾼다. Next 폴더 이름과 겹치지 않게 하기 위해서다. Next 레포에서는 `fsd.md`의 `app/` · `pages/`를 `src/_app/` · `src/_pages/`로 읽는다
- 라우트 파일 `page.tsx`는 `_pages`의 페이지를 다시 내보내기만 한다. 예: `export { ArticlesPage as default, metadata } from '@/_pages/articles'`. `layout.tsx`도 조립만 한다
- 서버 전용 모듈(서버 컴포넌트 · `server-only` 데이터 함수)을 내보내는 슬라이스는 `index.server.ts`를 public API로 더해 거기서 내보낸다. `index.ts`에 섞으면 클라이언트 컴포넌트가 그 슬라이스를 import 할 때 서버 전용 코드가 클라이언트 쪽으로 번져 빌드가 깨질 수 있다
- 읽기 함수와 그 캐시 · 재검증 설정은 같은 자리(`api/`)에 둔다
- `proxy.ts`는 라우트 폴더 `app/`과 같은 높이, 곧 루트에 둔다(Next 공식 `proxy.ts` 문서)
- Server Action은 쓰기라 `features/<행동>/api/`에 둔다(제안: FSD 공식 안내에 자리가 없어 빈자리 원칙으로 정했다)
- 전역 프로바이더(TanStack Query를 쓰면 `QueryClientProvider`)는 `src/_app/providers/`의 클라이언트 컴포넌트, 전역 CSS는 `src/_app/styles/index.css`에 두고 루트 `app/layout.tsx`가 감싸거나 불러온다(제안: 같은 이유)

## 테스트

- async 서버 컴포넌트는 Vitest로 렌더하지 않고 E2E로 본다. 안의 계산은 `model/` 함수로 빼서 단위 테스트한다(`testing-fe.md`)

## 린트가 막는 것 · 못 막는 것

nextjs kit은 `eslint-config-next`만 쓰고 FSD 린트가 없다(stack-kits v0.4.0). FSD 경계 린트는 kit에 아직 없음이고, 다음 stack-kits 재정비 넘김 목록 항목이다(레이어 이름은 `_app` · `_pages`). 그때까지 `fsd.md`의 규칙은 리뷰로 본다.
