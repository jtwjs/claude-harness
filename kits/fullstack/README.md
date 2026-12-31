# fullstack kit

웹+서버 모노레포. `apps/api`(Spring Boot 4.2 · Kotlin 2.5 · JDK 21 · MySQL 8.4)와 `apps/web`(React 19 · Vite · TypeScript · Node 24 · pnpm · TanStack Router(파일 기반) · TanStack Query · zustand · tailwind 4)이 OpenAPI 계약 하나로 묶인다.

```
compose.yaml              로컬 MySQL. apps/api 의 bootRun 이 자동 기동
apps/api/                 kotlin-spring kit 과 같은 뼈대 + 목록 API(GET /api/articles)
apps/web/                 FSD: src/{app,pages,widgets,features,entities,shared}. 라우트 파일은 src/routes/(FSD 레이어 밖), src/routeTree.gen.ts 는 플러그인 · pnpm typecheck(tsr generate)가 다시 쓰는 생성물(커밋한다, CI 가 낡았는지 본다)
.github/workflows/ci.yml  degit 후 레포 루트가 되는 전제의 CI (api · web · web-stories · contract · ci-gate)
```

## 로컬 기동

```bash
cd apps/api && ./gradlew bootRun   # :8080. Docker 가 떠 있으면 ../../compose.yaml 의 MySQL 을 자동 기동
cd apps/web && pnpm install && pnpm dev   # :5173. src/app/msw/dev-handlers.msw.ts 의 경로는 MSW 가 가짜로 응답하고, 나머지 /api 는 vite proxy 가 :8080 으로 넘긴다
```

같은 출처로 붙는다: 브라우저는 `/api/...`만 부르고 dev에서는 vite proxy가, 운영에서는 리버스 프록시가 api로 넘긴다. 그래서 api에 CORS 설정이 없다.

## 계약 파이프라인

```
apps/api 코드 ──(OpenApiContractTest)──▶ apps/api/contracts/openapi.json ──(pnpm gen:api)──▶ apps/web/src/shared/api/generated.ts
```

1. API를 바꾸면 `apps/api`에서 `UPDATE_CONTRACTS=1 ./gradlew test --tests '*OpenApiContractTest'`로 스냅샷을 다시 쓴다. 스냅샷이 코드와 다르면 `./gradlew test`가 실패한다.
2. `apps/web`에서 `pnpm gen:api`로 타입을 다시 만든다. 생성 타입이 스냅샷과 다르면 CI `contract` 잡이 실패한다.
3. 스냅샷과 생성 타입을 같은 커밋에 넣는다.

기본값이 있고 null이 안 되는 요청 필드(예: `val pinned: Boolean = false`)는 빠져도 서버가 받지만, 계약에는 「필수」로 적힌다.

화면 코드는 `generated.ts`의 타입만 쓰고(손으로 쓴 응답 타입 없음), `@/shared/api`가 다시 내보낸 이름으로 가져온다(생성 파일 직접 import는 lint가 막는다). 호출은 `shared/api/client.ts`의 `api`(openapi-fetch)를 `unwrap()`으로 감싼다. 실패 응답의 ProblemDetail은 `ApiError(status, detail)`로 바뀐다. 에러 응답은 api 컨트롤러의 `@ApiResponse(ProblemDetail)`로 계약에 드러난다.

## 검증 명령

### apps/api

| 단계 | 명령 | 비고 |
|---|---|---|
| format | `./gradlew ktlintCheck` | 고치기는 `./gradlew ktlintFormat` |
| lint | — | Kotlin 2.5를 지원하는 detekt 안정판이 없다(2.0.0 알파만 지원) |
| typecheck | `./gradlew compileKotlin compileTestKotlin` | |
| test | `./gradlew test` | Docker 필요(Testcontainers MySQL). 계약 스냅샷 테스트 포함 |
| build | `./gradlew build -x test` | test와 한 명령에 섞지 않는다 |
| e2e | — | |

JDK 21이 필요하다. 기본 java가 다르면 `JAVA_HOME`을 21로 지정한다.

### apps/web

| 단계 | 명령 | 비고 |
|---|---|---|
| format | `pnpm format:check` | `generated.ts`는 제외 |
| lint | `pnpm lint` | 규칙과 이유는 `eslint.config.js`의 메시지에 있다. 커스텀 규칙은 `eslint-rules/`(테스트는 `pnpm test`가 같이 돈다). `src`에는 주석을 쓰지 않는다. 도구 지시 주석(eslint-disable · `@ts-expect-error` · `/// <reference>` · `prettier-ignore` 등)만 예외이고, eslint-disable 은 `-- 이유`를 붙인다 |
| typecheck | `pnpm typecheck` | |
| test | `pnpm test` | Vitest `unit` 프로젝트(jsdom, 브라우저 없음). API는 MSW(`src/shared/msw/server.ts`). `asyncUtilTimeout` 4초 |
| stories | `pnpm test:stories` | Vitest `storybook` 프로젝트(chromium). `--changed`: 바뀐 파일을 import 하는 스토리만. `.storybook/`이 바뀌면 전부. 전체는 `pnpm test:stories:all`. verify 밖 |
| build | `pnpm build` | |
| e2e | `pnpm test:e2e` | 브라우저 설치 필요(`pnpm exec playwright install chromium`). api는 `page.route`로 고정(URL glob 대신 `url.pathname` 판정 함수). 스텁 안 된 `/api/` 호출은 fixtures가 501로 답하고 테스트 끝에 실패시킨다. 서버를 재사용하지 않고 전용 포트 4317로 새로 띄운다. verify 밖 |
| 한 번에 | `pnpm verify` | format:check → lint → typecheck → test → build |
| 계약 | `pnpm gen:api && git diff --exit-code src/shared/api/generated.ts` | CI `contract` 잡과 같다 |

설치는 `pnpm install --frozen-lockfile`(CI와 같다). Storybook 화면은 `pnpm storybook`(:6006), 정적 빌드는 `pnpm build-storybook`. `apps/web/.storybook/storybook.lock`은 Storybook이 스스로 쓰는 기록이다. 바뀌면 커밋하고 손으로 고치지 않는다.

### 코드 메모 (apps/web)

`src`에 주석을 쓰지 않는 대신, 코드만 봐서는 모를 것을 여기 둔다.

- `shared/api/client.ts` `fetchAtCallTime`: openapi-fetch는 생성 때 받은 fetch를 붙잡는다. 호출 시점에 `globalThis.fetch`를 찾아야 테스트의 `vi.stubGlobal`이 먹는다
- `shared/api/client.ts` `problemMessage`: 실패 응답은 RFC 9457 고정 필드(`detail` → `title`)만 읽는다. 계약의 ProblemDetail 스키마에 기대지 않아, 예시 도메인을 지워도 컴파일된다
- `shared/lib/format.ts` `APP_TIME_ZONE`: 화면 시각은 서비스 시간대로 고정한다. 런타임 TZ에 기대면 브라우저 · CI마다 다르게 찍힌다
- `entities/*/api/*.msw.ts`: 흉내 내는 요청 함수 옆에 둔다(컴포넌트 폴더에는 두지 않는다). 테스트 · 스토리(`parameters.msw`) · 개발 서버가 같은 함수를 쓴다. 경로 앞 `*`는 jsdom origin과 브라우저 origin을 둘 다 맞춘다
- `shared/msw/server.ts` · `browser.ts`: 기본 핸들러를 두지 않는다. shared는 entities를 import 하지 못하니 테스트가 `server.use(...)`로 붙이고, 개발 서버는 `app/msw/dev-handlers.msw.ts`가 모은다
- `app/main.tsx`: `import.meta.env.DEV`일 때만 MSW 워커를 동적 import로 켜고, `worker.start()`를 기다린 뒤 그린다. 빌드 때 `DEV`가 상수로 바뀌어 운영 번들에는 MSW가 들어가지 않는다. apps/api로 보내려면 그 경로를 `dev-handlers.msw.ts`에서 뺀다
- `shared/config/env.ts`: 환경 변수는 여기서만 읽고 zod로 한 번 검사한다(밖의 `import.meta.env`는 lint가 막는다). 예시 도메인에는 쓰는 변수가 없어 스키마가 비어 있다. 변수를 더하면 `.env.example`에도 적는다. `VITE_` 값은 브라우저로 나가니 비밀값을 넣지 않는다
- `routes/index.tsx`: 라우트 파일은 `pages`의 페이지를 붙이고 `loader`에서 `context.queryClient.query({ ...queryOptions, staleTime: "static" })`로 캐시를 채운다. 실패는 loader에서 삼킨다(`.catch`). loader가 던지면 페이지의 `AsyncBoundary`를 건너뛰고 라우터 기본 에러 화면이 뜬다. 삼키면 같은 에러가 섹션의 `useSuspenseQuery`에서 다시 나서 경계가 이유와 「다시 시도」를 보여 준다 QueryClient는 `__root.tsx`의 `createRootRouteWithContext`로 받는다
- `shared/ui/async-boundary`: `QueryErrorResetBoundary` + `@suspensive/react` `ErrorBoundary` · `Suspense`. 섹션은 `useSuspenseQuery`로 읽는다. 표시 부품에서 TanStack Query import는 lint가 막지만 `QueryErrorResetBoundary`만 허용한다(데이터를 가져오지 않는다)
- `shared/test/render.tsx`: 부를 때마다 새 QueryClient(재시도 끔, `shared/api`의 `createQueryClient`)와 메모리 라우터 context(`RouterContextProvider`, 라우트 매칭 없이 바로 그린다)로 감싼다. RTL `wrapper`라서 `rerender`해도 남는다. 슬라이스 Provider는 `wrapper` 옵션으로 넘긴다
- `__mocks__/zustand.ts`: 테스트마다 `zustand`의 `create` · `createStore`로 만든 스토어를 처음 상태로 되돌린다(`zustand/vanilla` 하위 경로는 대상 밖. `vitest.setup.ts`의 `vi.mock("zustand")`, zustand 공식 Testing 안내 꼴)
- `entities/*/model/types.ts`: 응답 타입은 계약에서 생성된 것만 쓴다(`pnpm gen:api`)

### 테스트 자리 (apps/web)

| 무엇 | 어디서 | 메모 |
|---|---|---|
| `model`·`lib` 계산 | Vitest unit (`*.test.ts`) | 순수 함수. 렌더 없음 |
| `shared/ui`·`entities/ui` | Storybook (`ui/<module>/<module>.stories.tsx`) | 상태별 스토리. 상호작용이 있을 때만 `play` |
| `features` 흐름 | Vitest + Testing Library + MSW | 흐름마다. `renderWithProviders`(`src/shared/test/render.tsx`)로 그린다 |
| `pages` 여정 | Playwright (`e2e/specs/`) | 몇 개만. `e2e/fixtures`의 `describe`·`context`·`it`·`expect`와 `e2e/pom/`의 Page Object를 쓴다 |

로그인이 생기면 `e2e/setup/`에 storageState를 만드는 setup 프로젝트를 두고 `playwright.config.ts`의 `dependencies`로 건다. kit에는 인증이 없어 두지 않았다.

## 예시 도메인(article) 제거 체크리스트

apps/api
- [ ] `apps/api/src/main/kotlin/dev/stackkits/app/article/` 삭제 (`Article.kt` · `ArticleController.kt` · `ArticleDtos.kt` · `ArticleRepository.kt` · `ArticleService.kt` · `domain/ArticleDecision.kt`)
- [ ] `apps/api/src/test/kotlin/dev/stackkits/app/article/` 삭제 (`ArticleApiTest.kt` · `ArticleServiceTest.kt` · `domain/ArticleDecisionTest.kt`). `X-Request-Id` 단언은 첫 API 테스트로 옮긴다
- [ ] 첫 `domain/` 패키지를 만든다. `ArchitectureTest.domainIsPure`는 `allowEmptyShould`가 없어서 `domain` 클래스가 0개면 실패한다(규칙이 실제로 검사하는지 보이게 일부러 그렇게 뒀다). 규칙 계산이 아직 없으면 이 규칙만 잠시 주석 처리하고 첫 `decide`를 둘 때 되살린다
- [ ] `apps/api/src/main/resources/db/migration/V20260101000000__create_article.sql` 삭제 후 첫 테이블을 `V<yyyyMMddHHmmss>__<의도>.sql`(14자리 타임스탬프)로 새로 쓴다. `ENGINE` · `CHARSET` · `COLLATE` · 테이블과 컬럼 `COMMENT`를 적는다(`ConventionFilesTest`가 이름 · 꼴을 검사한다) (적용된 적 없을 때만)
- [ ] `apps/api/http/article.http` 삭제
- [ ] 스냅샷 재생성: `UPDATE_CONTRACTS=1 ./gradlew test --tests '*OpenApiContractTest'`
- [ ] `ErrorHandler.kt`는 고칠 것 없음. `ArchitectureTest.kt`의 나머지 규칙은 `allowEmptyShould(true)`라 대상 0개여도 통과

apps/web
- [ ] `apps/web/src/entities/article/` 삭제 (fixtures · `article.msw.ts` · 스토리 포함)
- [ ] `apps/web/src/pages/articles/` 삭제, `src/routes/index.tsx`가 붙일 첫 페이지로 바꾼다
- [ ] `apps/web/src/app/msw/dev-handlers.msw.ts`에서 `articleHandlers`를 빼거나 새 핸들러로 바꾼다
- [ ] `pnpm gen:api`로 `generated.ts` 재생성
- [ ] `apps/web/e2e/specs/articles.spec.ts` · `e2e/pom/articles.page.ts`를 새 화면에 맞게 바꾸거나 지운다(`e2e/fixtures/index.ts`의 픽스처도 같이)
- [ ] 스토리가 0개가 되면 `pnpm test:stories:all`이 실패한다. 첫 스토리를 같이 넣는다
- [ ] `src/shared/{api,config,lib,msw,test,ui}`는 도메인과 무관하니 남긴다
- [ ] 양쪽 검증 명령으로 확인
