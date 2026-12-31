# Next 16에서 바뀐 것과 새 레포 기본

> 자동으로 실리지 않는다. `nextjs.md`가 가리킬 때 연다. 16.5를 보고 적었다. 설치된 버전이 다르면 `node_modules/next/dist/docs/`를 먼저 본다.

「새 레포」 줄은 기존 레포에서는 켜기 전에 묻는다.

| 무엇 | 지금 쓰는 것 |
|---|---|
| 요청을 가로채는 파일 | `proxy.ts`. 라우트 폴더 `app/`과 같은 높이에 둔다. `middleware.ts`는 deprecated다 |
| `params` · `searchParams` | await 해서 읽는다. 동기 접근은 없어졌다 |
| 캐시 | 기본이 동적이다. 새 레포는 `cacheComponents: true`를 켜고 `'use cache'`로 표시한 것만 캐시한다. 앱 전체의 캐시 방식이 바뀌니 작은 변경과 같은 PR에 섞지 않는다 |
| 재검증 | `revalidateTag(tag, profile)`는 인자 둘이고 Server Action에서도 부를 수 있다. Server Action에서 방금 바꾼 값을 바로 보여야 하면 `updateTag`를 쓴다. `updateTag`는 Server Action에서만 부를 수 있어서, Route Handler에서 바로 만료하려면 `revalidateTag(tag, { expire: 0 })`을 쓴다 |
| 외부 이미지 | `images.remotePatterns`. `images.domains`는 deprecated다 |
| 번들러 | Turbopack이 기본이라 설정하지 않는다. webpack 설정이 남아 있으면 알린다 |
| `typedRoutes: true` | 링크 경로의 오타를 타입으로 잡는다 |
| `reactCompiler: true` | 새 레포. react-hooks 린트를 먼저 켜고 위반을 고친 뒤 켠다. 컴파일러는 규칙을 어긴 컴포넌트를 조용히 건너뛴다 |
