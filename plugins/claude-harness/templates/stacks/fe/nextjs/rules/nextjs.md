---
paths: ["app/**", "src/app/**", "src/**/*.tsx", "src/**/*.ts", "next.config.*", "middleware.ts", "src/middleware.ts", "proxy.ts", "src/proxy.ts"]
---

# Next.js 규칙 (App Router)

## 서버 / 클라이언트 경계

- 기본은 서버 컴포넌트다. `"use client"`는 상태·이벤트·브라우저 API가 필요한 **가장 아래 잎 컴포넌트**에만 붙인다. 위쪽에 붙이면 그 아래 트리 전체가 클라이언트 번들이 된다.
- 비밀값은 서버에서만 읽는다. `NEXT_PUBLIC_` 접두사가 붙은 환경변수는 브라우저로 나간다 — 토큰·키에 쓰지 않는다.
- 서버 전용 모듈(DB·시크릿을 만지는 것)은 `import "server-only"`로 클라이언트 import를 빌드에서 막는다.

## 데이터

- API 타입은 생성물(`src/api/generated/` 등 OpenAPI → orval, 또는 공유 zod 패키지)에서만 import한다. **손으로 쓴 응답 타입 금지** — 서버가 바뀐 날 조용히 틀어진다.
- 서버 응답을 믿지 않는 경계(외부 API)는 zod로 parse한다.
- 서버 상태는 TanStack Query(클라이언트) 또는 서버 컴포넌트 fetch 중 하나로 정하고 섞지 않는다. 결정은 ADR에 남긴다.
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

FSD 자리는 ADR-032 D6을 따른다.

- 라우트 폴더는 루트 `app/`에 둔다. `page.tsx` · `layout.tsx`는 `src/pages/<화면>`을 불러 조립만 한다
- FSD 레이어는 `src/`에 둔다. 루트에 `app`이 있으면 라우터가 `src/app` · `src/pages`를 무시해서 FSD 레이어와 부딪치지 않는다
- `proxy.ts` 자리(루트 · `src/`)는 공식 문서 두 쪽이 다르게 적는다. 확인 필요

## 테스트

- async 서버 컴포넌트는 Vitest로 렌더하지 않고 E2E로 본다. 안의 계산은 `model/` 함수로 빼서 단위 테스트한다(`testing-fe.md`)

## 린트가 막는 것 · 못 막는 것

nextjs kit은 `eslint-config-next`만 쓰고 FSD 린트가 없다(stack-kits main c761456). FSD 경계 린트는 kit에 아직 없음이고, 다음 stack-kits 재정비 넘김 목록 항목이다. 그때까지 `fsd.md`의 규칙은 리뷰로 본다.
