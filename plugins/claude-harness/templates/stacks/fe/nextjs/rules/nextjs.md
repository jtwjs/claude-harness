---
paths: ["app/**", "src/app/**", "src/**/*.tsx", "src/**/*.ts", "next.config.*", "middleware.ts", "src/middleware.ts", "proxy.ts", "src/proxy.ts"]
checked: 2026-12-20
---

# Next.js 규칙 (App Router)

> ⏬ `next.config.*` · 캐시 · 이미지 설정을 건드리기 전에 `.claude/references/next-versions.md`를 연다.

## 서버 / 클라이언트 경계

- **[next-client-at-leaf]** `"use client"`는 상태 · 이벤트 · 브라우저 API가 필요한 가장 아래 컴포넌트에만 붙인다. 위에 붙이면 그 아래가 모두 브라우저 번들에 들어간다
- **[next-server-only]** DB · 비밀값을 만지는 모듈에는 `import "server-only"`를 붙인다. 서버 전용 환경 값도 그런 모듈 한 곳에서 읽어 내보낸다. 브라우저로 새는 것을 빌드가 막는다
- **[next-env-at-start]** 그 환경 값 모듈은 서버가 뜰 때 루트 `instrumentation.ts`의 `register`에서 한 번 읽어 검사한다. 첫 요청 때 처음 읽으면 화면 껍데기(200)를 보낸 뒤 터져 로딩에 멈춘다
- **[next-lazy-heavy]** 무거운 클라이언트 라이브러리(차트 · 에디터 · 지도)는 클라이언트 컴포넌트 안에서 `next/dynamic`으로 따로 부른다. 서버 컴포넌트에서 부르면 안 나뉜다. Next는 라우트 단위로만 저절로 나눠서, 그대로 import 하면 그 라우트의 첫 화면이 다 받는다

## 데이터

- **[next-generated-types]** API 타입은 생성물(또는 공유 zod 패키지)에서만 가져오고 응답 타입을 손으로 쓰지 않는다. 쓰면 서버가 바뀐 날 조용히 틀어진다
- **[next-parse-external]** 믿지 않는 외부 API의 응답은 zod로 parse 한다 (냄새 `leaky_boundary`)
- **[next-one-owner]** 같은 데이터를 두 방식으로 불러오지 않는다. 무엇을 어느 방식으로 다루는지는 아래 `next-read-on-server`가 정한다. 캐시가 둘이면 서로 어긋난다 (냄새 `duplicated_source_of_truth`)
- **[next-read-on-server]** 읽기는 서버 컴포넌트 fetch와 Next 캐시로, 쓰기는 Server Action과 재검증으로 하는 것이 기본이다. TanStack Query는 이동 없이 데이터가 바뀌는 곳(무한 스크롤 · 주기적 새로고침 · 낙관적 업데이트 · 입력 중 검색)에만 쓴다. `useEffect`로 불러오지 않는다
- **[next-no-prefetch-hydration]** 서버에서 미리 불러와 클라이언트 캐시에 넘기는 방식을 기본으로 쓰지 않는다. 캐시가 둘이 되고 코드가 는다
- **[next-check-docs]** 캐시 · 재검증을 쓰기 전에 설치된 버전의 문서(`node_modules/next/dist/docs/`, 없으면 context7)를 보고 값을 명시한다. 큰 버전마다 기본값이 바뀐다

## 라우트

- **[next-thin-route]** `page.tsx` · `layout.tsx`는 조립만 한다. 로직은 짝 테스트 검사(`tdd-guard`)가 보는 모듈로 뺀다
- **[next-loading-error]** 로딩 · 에러 화면을 `loading.tsx` · `error.tsx`로 두고, 데이터가 없을 때의 화면도 만든다
- **[next-no-async-render-test]** async 서버 컴포넌트는 Vitest로 렌더하지 않는다. 계산은 `model/`로 빼서 단위 테스트하고 화면은 E2E로 본다
- **[next-async-params]** Next 16부터 `params` · `searchParams`는 await 해서 읽는다. 동기 접근은 없어졌다
- **[next-proxy-file]** Next 16부터 요청을 가로채는 파일은 라우트 폴더 `app/`과 같은 높이의 `proxy.ts`다. `middleware.ts`를 새로 만들지 않는다
- **[next-revalidate-args]** Next 16부터 `revalidateTag(tag, profile)`는 인자 둘로 부르고 Server Action에서도 부를 수 있다. Server Action에서 방금 바꾼 값을 바로 보여야 하면 `updateTag`를 쓴다. `updateTag`는 Server Action에서만 부를 수 있어서, Route Handler에서 바로 만료하려면 `revalidateTag(tag, { expire: 0 })`을 쓴다

## FSD를 쓸 때

Next가 정한 것은 Next를, 나머지 자리는 `fsd.md`를 따른다.

- **[next-fsd-layers]** 라우트 폴더는 루트 `app/`에, 레이어는 `src/`에 둔다. 레이어 `app` · `pages`는 `_app` · `_pages`로 바꿔 Next 폴더와 안 겹치게 한다
- **[next-route-reexport]** `page.tsx`는 `_pages`의 화면을 다시 내보내기만 한다: `export { ArticlesPage as default, metadata } from '@/_pages/articles'`
- **[next-index-server]** 서버 전용 모듈은 슬라이스의 `index.server.ts`에서 내보낸다. 밖에서 이 파일을 바로 import 해도 된다. `index.ts`에 섞으면 클라이언트 컴포넌트가 부를 때 빌드가 깨진다
- **[next-cache-beside-read]** 읽기 함수와 그 캐시 · 재검증 설정은 같은 `api/`에 둔다
- **[next-action-in-features]** (권함) Server Action은 `features/<행동>/api/`에 둔다
- **[next-global-place]** (권함) 전역 프로바이더는 `src/_app/providers/`의 클라이언트 컴포넌트, 전역 CSS는 `src/_app/styles/index.css`에 두고 루트 `app/layout.tsx`가 부른다
- **[next-root-public-api]** 루트 `app/`에서도 슬라이스의 `index.ts` · `index.server.ts`만 import 한다 (장치: eslint `no-restricted-imports` "@/entities/*/**" @ `app/**/*.{ts,tsx}`)
- **[next-root-env]** 루트 `app/`에서 `process.env`를 바로 읽지 않는다. 읽으면 검사 안 된 값이 들어온다 (장치: eslint `no-restricted-syntax` "property.name='env'" @ `app/**/*.{ts,tsx}`)
