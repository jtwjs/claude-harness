# nextjs kit

Next.js 16 App Router 보일러플레이트. React 19 · Node 24 · pnpm · Tailwind 4. 바깥 백엔드를 서버 컴포넌트에서 읽는 단일 kit이다. 서버 계약 타입까지 같은 레포에 두려면 `fullstack/` kit을 쓴다.

```bash
pnpm install
cp .env.example .env.local   # API_BASE_URL 을 백엔드 주소로
pnpm dev
```

백엔드 없이 `pnpm dev`를 띄우면 목록 fetch가 실패해 `app/error.tsx`(「화면을 그리지 못했습니다」)가 뜬다. 화면만 보려면 `node e2e/setup/stub-api.ts`(고정 JSON, 4318번)를 띄우고 `API_BASE_URL=http://localhost:4318`로 둔다.

## 구조

```
app/                      Next 라우트 폴더(루트). page.tsx · layout.tsx 는 조립만 한다 — page.tsx 는 src/_pages 의 페이지를 다시 내보낸다
  error.tsx · loading.tsx 라우트 에러 · 로딩 화면
src/                      FSD 레이어: _app · _pages · widgets · features · entities · shared
  _app/styles/index.css   전역 CSS(tailwind). FSD 의 app · pages 는 Next 폴더와 겹치지 않게 _app · _pages 로 쓴다(FSD 공식 「Usage with Next.js」)
  _pages/home/            홈 화면. ui/articles-section 이 서버 컴포넌트로 목록을 읽는다
  entities/article/       index.ts(어디서나) · index.server.ts(서버 전용, server-only) 두 public API
    api/get-articles.ts   읽기 함수 + 캐시 설정('use cache' · cacheTag("articles") · cacheLife("minutes")). 응답은 zod 로 parse
  shared/config/env.ts    서버 전용 환경 값(server-only + zod). 다른 파일은 process.env 를 읽지 않는다(린트)
  shared/lib/cn.ts        clsx + tailwind-merge. 변형은 cva(StatusBadge)
eslint-rules/             FSD · 훅 로컬 규칙(react-vite kit 에서 옮김, 레이어 이름만 다르다) + 일부러 위반한 코드로 설정을 검사하는 테스트
e2e/{specs,fixtures,pom}  Playwright. spec 은 fixtures 의 describe·context·it·expect 와 pom 의 Page Object 를 쓴다
e2e/setup/stub-api.ts     E2E 가짜 백엔드. 서버 컴포넌트의 fetch 는 브라우저를 거치지 않아 page.route 로 못 가로챈다. 스텁 안 된 호출은 501 로 답하고 테스트 끝에 실패시킨다
```

- 캐시: `next.config.ts`의 `cacheComponents: true`. `'use cache'`로 표시한 것만 캐시한다. 쓰기(Server Action)가 생기면 `features/<행동>/api/`에 두고 `updateTag("articles")`로 무효화한다
- 환경 값은 서버가 요청을 받기 전에 루트 `instrumentation.ts`가 한 번 읽어 검사한다. 값이 빠지면 `next start`가 바로 실패한다(첫 요청 때 처음 읽으면 정적 셸 200을 보낸 뒤 터져 화면이 「불러오는 중」에 멈춘다)
- 루트 `app/` 파일에도 public API · `process.env` 금지 린트가 걸린다
- 빌드는 백엔드를 부르지 않는다. 목록은 요청 때 읽는다(`connection()`, 빌드 결과 `/`는 Partial Prerender). 빌드에도 `API_BASE_URL` 검사는 걸린다(CI는 빌드 단계에 값을 준다)

## 검증 명령

| 단계      | 명령                | 비고                                                                                                                                                                        |
| --------- | ------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| format    | `pnpm format:check` | 고치기는 `pnpm format`. tailwind 클래스 순서도 맞춘다(`cn` · `cva` 인자 포함)                                                                                               |
| lint      | `pnpm lint`         | `eslint-config-next` + FSD 경계 · public API · 이름 규칙 + 훅 순서 · 자리 · 화살표 함수 · 콜백 순서 같은 코드 모양 + 접근성 권장 규칙(jsx-a11y recommended). 300줄은 경고만 |
| typecheck | `pnpm typecheck`    | `next typegen`을 먼저 돌려 `.next` 없이도 된다                                                                                                                              |
| test      | `pnpm test`         | Vitest + Testing Library. `asyncUtilTimeout` 4초(`vitest.setup.ts`). async 서버 컴포넌트는 Vitest 로 렌더하지 않고 E2E 로 본다                                              |
| build     | `pnpm build`        | `API_BASE_URL`이 있어야 한다(`.env.local`)                                                                                                                                  |
| e2e       | `pnpm test:e2e`     | 브라우저 설치 필요(`pnpm exec playwright install chromium`). 스텁 API(4318) + 빌드한 앱(3317)을 새로 띄운다(서버 재사용 안 함). verify 밖, CI 별도 잡                       |

설치는 `pnpm install --frozen-lockfile`(CI와 같다).

## 예시 도메인(article) 제거 체크리스트

- [ ] `src/entities/article/` 삭제
- [ ] `src/_pages/home/ui/articles-section/` 삭제, `home-page.tsx`에서 사용처 제거
- [ ] `e2e/setup/stub-api.ts`의 경로와 `e2e/specs/home.spec.ts` · `e2e/pom/home.page.ts`를 새 화면에 맞게 바꾼다(`e2e/fixtures/index.ts`의 픽스처도 같이)
- [ ] 테스트 파일이 0개가 되면 `vitest run`이 실패한다. 첫 테스트를 같이 넣는다
- [ ] `pnpm format:check && pnpm lint && pnpm typecheck && pnpm test && pnpm build`로 확인

## ESLint 9에 머무는 이유 (2026-10-08)

`eslint-config-next`가 끌어오는 `eslint-plugin-react`(7.37.5) · `eslint-plugin-jsx-a11y`(6.10.2) · `eslint-plugin-import`(2.32.0)는 최신판도 peer가 ESLint 9까지다. ESLint 10으로 올리면 `react/display-name` 규칙이 ESLint 10에서 없어진 `context.getFilename()`을 불러 lint 자체가 깨진다(실측).

세 플러그인이 ESLint 10을 peer에 넣으면 `pnpm add -D eslint@^10`으로 올린다. `fullstack` kit은 이 플러그인들을 쓰지 않아 ESLint 10이다.

접근성: `eslint-config-next`는 jsx-a11y 규칙 6개만 warn으로 켠다. kit은 같은 플러그인의 recommended 규칙 전체를 더 켠다(플러그인은 다시 등록하지 않는다). `alt-text`는 `next/image`의 `Image`도 보게 `eslint-config-next` 설정을 잇는다.
