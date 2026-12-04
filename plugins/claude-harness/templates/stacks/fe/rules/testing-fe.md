---
paths: ["src/**/*.test.ts", "src/**/*.test.tsx", "src/**/*.stories.tsx", "e2e/**"]
---

# FE 테스트 — 자리마다 도구 하나

무엇을 테스트하고 무엇을 안 하는지는 공통 `testing.md` §0이 정본이다. 여기는 **어느 자리를 어느 도구로**만 정한다. 한 로직을 두 도구로 중복 검증하지 않는다.

| 자리 | 도구 | 무엇을 | 파일 |
|---|---|---|---|
| `entities`의 `model/` 도메인 계산 · `shared/lib` 공통 함수 | Vitest 단위 | 규칙 · 파생 계산. 범용 함수도 분기 · 경계값 · 형식 변환이 있으면. 목 0개 | 대상 옆 `*.test.ts` |
| 재사용 컴포넌트(장부 「스토리 대상 자리」, 미정이면 `shared/ui` · `entities/ui` + 디자인 시스템 패키지 컴포넌트 전부) | Storybook 스토리. play는 상호작용(포커스 · 키보드 · 열고 닫기)에만 | 상태별 모양(빈 · 로딩 · 에러 · 긴 텍스트). 부품별 Vitest는 쓰지 않는다 | 컴포넌트 폴더 안 `*.stories.tsx` |
| `features` 흐름 | Vitest + Testing Library + MSW, 흐름마다 통합(개수는 미리 정하지 않는다) | 목록 · 필터 · 빈 화면 · 에러 · 재시도 | 대상 옆 `*.test.tsx` |
| `widgets` 흐름 | `features`와 같다 | 블록 안 흐름 · 콜백으로 올리는 이동 · 필터 | 대상 옆 `*.test.tsx` |
| `pages` 핵심 여정 | Playwright E2E(POM), 적게. 방식은 장부 「스테이징」 값(`e2e.md`) | 회귀 비용이 큰 흐름만 | `e2e/specs/*.spec.ts` |

- 짝 테스트 강제(`tdd-guard`) 대상은 `entities`의 `model/`(훅 제외)과 `shared/lib`다(하네스 레포 ADR-032 D4). 훅 파일(`use-*.ts`)과 `features` · `widgets`의 `model/` 계산은 강제 밖이고 그 슬라이스 통합 테스트가 맡는다. 알려진 한계: 분기 없는 간단한 shared 래퍼는 기계가 못 걸러서 리뷰가 거른다
- [Next] async 서버 컴포넌트는 단위 · 통합으로 렌더하지 않는다. 안의 계산은 `model/` 함수로 빼서 단위 테스트하고 화면은 E2E로 본다
- 블록 이름은 `testing.md` §1 BDD 3계층 그대로다

## 통합 (Vitest + Testing Library + MSW)

- 렌더는 `shared/test/render.tsx`의 헬퍼 하나로. 테스트마다 프로바이더를 새로 조립하지 않는다
  - 헬퍼는 부를 때마다 새 QueryClient를 만들고 재시도를 끈다. 만드는 함수 `createQueryClient`는 `shared/api`에 두고 `app/providers/`와 헬퍼가 같이 쓴다. 테스트끼리 클라이언트를 같이 쓰면 앞 테스트의 캐시가 남고, 재시도가 켜져 있으면 실패 화면 테스트가 재시도만큼 늦어진다(TanStack Query 공식 「Testing」)
  - `shared`는 `app`을 import 할 수 없다. 그래서 헬퍼는 `app/providers/`를 다시 쓰지 않고 테스트에 필요한 프로바이더(QueryClient · 라우터)를 직접 감싼다
  - 범위 스토어처럼 슬라이스가 가진 Provider와 그 초기값은 테스트가 헬퍼 옵션으로 넘긴다. `shared`는 `entities`를 import 할 수 없어서다
- zustand 전역 스토어는 테스트마다 처음 상태로 되돌린다. 방법은 zustand 공식 「Testing」 안내의 `__mocks__/zustand.ts` 꼴이다(Vitest는 설정 파일에서 `vi.mock('zustand')`, `__mocks__`는 Vitest `root` 아래). 범위 스토어는 렌더마다 새로 만들어져 따로 되돌리지 않는다
- 쿼리는 `getByRole` → `getByLabelText` 순. 입력은 `userEvent`. 클래스명 · 구현 세부를 단언하지 않는다

## MSW

- HTTP는 MSW로 고정한다. 핸들러는 흉내 내는 요청 함수 옆 한 곳에 둔다: 읽기는 `entities/<도메인>/api/<도메인>.msw.ts`, 쓰기는 `features/<행동>/api/<행동>.msw.ts`. 컴포넌트 폴더에는 `.msw.ts`를 두지 않는다
- 상황마다 함수 하나로 내보낸다(예: `articleHandlers.list(rows)` · `articleHandlers.listProblem()`). 테스트 · 스토리가 같은 함수를 쓴다. 핸들러 자체는 테스트하지 않는다
- `http` · `HttpResponse`는 `msw/http`에서 가져온다(MSW 3에서 `msw` 뿌리에서 옮겨졌다)
- 장치는 `shared/msw/`에 둔다. `server.ts`는 `setupServer()`(`msw/node`), `browser.ts`는 `setupWorker()`(`msw/browser`)이고 둘 다 핸들러 없이 만든다. 전역 기본 핸들러는 두지 않는다
- 테스트는 `server.use(…)`로 그 테스트의 상황만 넣는다. 설정 파일은 `beforeAll`에서 `server.listen({ onUnhandledFrame: "error" })`, `afterEach`에서 `server.resetHandlers()`, `afterAll`에서 `server.close()`를 부른다. 핸들러 없는 요청은 실패라 진짜 네트워크로 새지 않는다
- `shared/test/`에는 렌더 헬퍼처럼 테스트에만 쓰는 것만 둔다
- 스토리는 같은 핸들러 함수를 `parameters.msw`에 넣는다(`msw-storybook-addon`, `.storybook/preview.ts`의 `mswLoader()`). 워커 스크립트 `mockServiceWorker.js`는 `npx msw init public --save`로 `public/`에 둔다. `--save`가 자리를 `package.json`에 적어 `msw`를 설치할 때마다 스크립트 판이 맞춰진다
- 개발 서버의 가짜 API는 `app`이 켠다(`fsd.md` §1)

## 엣지 5축을 사용자 장면으로

축 정의와 질문은 공통 `testing.md` §2가 정본이다. FE는 같은 축을 사용자가 화면에서 겪는 장면으로 옮겨 묻는다. 엣지 케이스는 이 기능의 의도를 얼마나 이해했는지 보여 주고, FE 테스트는 사용자 관점으로 깊게 팔수록 좋은 테스트가 된다. 아래는 예시다. 기능마다 이 기능의 사용자가 실제로 할 행동으로 바꿔 쓴다.

| 축 | 사용자 장면 예시 |
|---|---|
| 빈 값·경계 | 목록이 비어 처음 들어온 화면 · 아주 긴 이름 · 마지막 페이지 |
| 비정상 입력 | 마우스 없이 키보드만으로 끝까지 · 서식이 섞인 글을 붙여넣기 |
| 실패 경로 | 느린 네트워크에서 로딩이 길어진 화면 · 중간에 끊긴 네트워크 · 재시도 |
| 상태 전이 | 입력 도중 뒤로가기 · 새로고침 뒤 다시 들어온 화면 |
| 동시성 | 제출 버튼 연타 · 응답이 오기 전에 필터를 또 바꿈 |

## 스토리 · play

- play는 바뀐 컴포넌트만 돈다: `vitest run --project storybook --changed <기준>`(addon-vitest, import 그래프로 고른다). `--changed`는 `.storybook/` 변경을 못 잡는다(2026-10-20 kit 실측) → kit `vite.config.ts`의 `forceRerunTriggers`에 `**/.storybook/**`를 넣어 그때는 전체를 돈다. 다른 전역 파일(토큰 CSS 등)을 두면 같은 자리에 더한다
- 스토리 데이터는 고정값. 렌더 중 `Date.now()` 같은 값이 들어가면 화면이 매번 달라진다(`react-components.md`)

## E2E (Playwright)

- `e2e.md`가 있으면 그 규칙을 따른다

## 이 레포 현황 (기존 레포만 — `harness-init`이 채운다)

위 표는 kit 뼈대(`shared/test/render.tsx` · MSW · `e2e/specs`)를 전제한다. 그 인프라가 없는 레포에 이 규칙만 깔리면 에이전트가 아무 PR에서나 MSW · 렌더 헬퍼를 새로 들인다. 다른 자리를 여기 적는다.

| 자리 | 이 레포 지금 | 새 코드는 |
|---|---|---|
| 렌더 헬퍼 | <예: 없음 — 테스트마다 QueryClientProvider 조립> | <지금 방식을 따른다 / 헬퍼로> |
| HTTP 고정 | <예: MSW 없음 — `vi.fn` fetch 목> | <지금 방식을 따른다 / MSW로> |
| E2E 폴더 | <예: `e2e/*.spec.ts` 1개, pom · fixtures 없음> | <지금 방식을 따른다 / `e2e.md` 구조로> |

- 「새 코드는」이 「지금 방식」인 줄은 kit 인프라를 들이지 않는다. 들이는 것은 따로 합의한 작업에서만
- 레포가 위 표 그대로면(kit으로 시작한 레포) 이 절을 지운다

## 확장자

단위 · 통합은 `*.test.ts(x)`, E2E는 `*.spec.ts`. 도구 사이에 섞지 않는다(Vitest `include` · Playwright `testMatch`가 이것으로 가른다).

## 린트가 막는 것 · 못 막는 것

막는다(기준: stack-kits v0.4.0 `react-vite/eslint.config.js`): `src/**/*.test.*`와 E2E(`e2e/**/*.ts`)의 Given/When/Then 접두(`no-restricted-syntax`) · 테스트 · 스토리가 대상과 같은 폴더에 있는지(`local/colocated-test`).

못 막는다(리뷰로 본다): 어느 자리를 어느 도구로 테스트할지 · 재사용 컴포넌트인지 — 판단이 든다.
