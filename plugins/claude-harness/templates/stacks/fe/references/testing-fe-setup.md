# FE 테스트를 거는 법

> 자동으로 실리지 않는다. `testing-fe.md`가 가리킬 때 연다.

## 렌더 헬퍼

- QueryClient를 만드는 함수 `createQueryClient`는 `shared/api`에 두고 `app/providers/`와 헬퍼가 같이 쓴다. 재시도가 켜져 있으면 실패 화면 테스트가 재시도만큼 늦어진다(TanStack Query 공식 「Testing」)
- `shared`는 `app`을 import 할 수 없다. 그래서 헬퍼는 `app/providers/`를 다시 쓰지 않고 테스트에 필요한 프로바이더(QueryClient · 라우터)를 직접 감싼다
- 범위 스토어처럼 슬라이스가 가진 Provider와 그 초기값은 테스트가 헬퍼 옵션으로 넘긴다
- `shared/test/`에는 렌더 헬퍼처럼 테스트에만 쓰는 것만 둔다

## zustand 되돌리기

zustand 공식 「Testing」 안내의 `__mocks__/zustand.ts` 꼴이다. Vitest는 설정 파일에서 `vi.mock('zustand')`를 부르고, `__mocks__`는 Vitest `root` 아래에 둔다. 범위 스토어는 렌더마다 새로 만들어져 따로 되돌리지 않는다.

## MSW

- `http` · `HttpResponse`는 `msw/http`에서 가져온다(MSW 3에서 `msw` 뿌리에서 옮겨졌다)
- `shared/msw/server.ts`는 `setupServer()`(`msw/node`), `shared/msw/browser.ts`는 `setupWorker()`(`msw/browser`)다. 둘 다 핸들러 없이 만든다
- 테스트 설정 파일은 `beforeAll`에서 `server.listen({ onUnhandledFrame: "error" })`, `afterEach`에서 `server.resetHandlers()`, `afterAll`에서 `server.close()`를 부른다
- 스토리는 같은 핸들러 함수를 `parameters.msw`에 넣는다(`msw-storybook-addon`, `.storybook/preview.ts`의 `mswLoader()`)
- 워커 스크립트 `mockServiceWorker.js`는 `npx msw init public --save`로 `public/`에 둔다. `--save`가 자리를 `package.json`에 적어, `msw`를 설치할 때마다 스크립트 판이 맞춰진다
- 개발 서버의 가짜 API는 `app`이 켠다(FSD 레포면 `.claude/references/fsd-layout.md`)

## 스토리의 play

play는 바뀐 컴포넌트만 돈다: `vitest run --project storybook --changed <기준>`(addon-vitest). `--changed`는 `.storybook/` 변경을 못 잡는다. 그래서 `vite.config.ts`의 `forceRerunTriggers`에 `**/.storybook/**`를 넣어 그때는 전체를 돈다. 토큰 CSS 같은 다른 전역 파일을 두면 같은 자리에 더한다.

## 확장자

단위 · 통합은 `*.test.ts(x)`, E2E는 `*.spec.ts`다. Vitest `include`와 Playwright `testMatch`가 이것으로 가른다.

## 경계를 고르는 질문을 사용자 장면으로

질문은 공통 `testing.md` §2가 정본이다. `test-edge-when-costly`에 걸리는 코드에서만 보고, 잃을 것이나 난 버그와 이어지는 장면만 쓴다. 화면에서는 이 기능의 사용자가 실제로 할 행동으로 바꿔 묻는다. 아래는 예시다.

| 경계 | 사용자 장면 예시 |
|---|---|
| 빈 값 · 경계 | 목록이 비어 처음 들어온 화면 · 아주 긴 이름 · 마지막 페이지 |
| 비정상 입력 | 마우스 없이 키보드만으로 끝까지 · 서식이 섞인 글을 붙여넣기 |
| 실패 경로 | 느린 네트워크에서 로딩이 길어진 화면 · 중간에 끊긴 네트워크 · 재시도 |
| 상태 전이 | 입력 도중 뒤로가기 · 새로고침 뒤 다시 들어온 화면 |
| 동시성 | 제출 버튼 연타 · 응답이 오기 전에 필터를 또 바꿈 |
