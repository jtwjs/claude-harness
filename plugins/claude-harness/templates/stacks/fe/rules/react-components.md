---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx"]
---

# React 컴포넌트 — 함수형 판정을 컴포넌트 자리에

`functional-programming.md`의 판정 6개를 컴포넌트로 옮긴 것만 적는다. 화면 조립 · 보조 컴포넌트 자리는 `fsd.md` §6, 훅은 `hooks.md`가 맡는다.

| 판정 | 컴포넌트에서 | ✅ | ❌ | 없으면 나빠지는 것 |
|---|---|---|---|---|
| 렌더 = 계산 (판정 1·3) | 같은 props · state면 같은 화면. 렌더 중에 현재 시각 · 난수 · 전역을 읽지 않는다 | `<Clock now={now} />` (위에서 받음) | 렌더 안 `Date.now()` · `Math.random()` | 스토리 · 테스트가 매번 다른 화면을 낸다 |
| 액션은 바깥으로 (판정 2) | 쿼리 · 뮤테이션 · effect는 화면 · 섹션이 쥐고, 표시 부품은 props만 받는다 | `ArticleTable rows={rows}` | 표시 부품 안 `useQuery` · 스토어 읽기 | 부품을 스토리 · 다른 화면에서 못 쓴다 |
| 파생 값은 계산 | 다른 state에서 나오는 값은 렌더 중 계산 또는 `model/` 함수. state + `useEffect`로 동기화하지 않는다 | `const total = sumAmounts(rows)` | `useEffect(() => setTotal(…), [rows])` | 한 박자 늦은 화면 · 이중 렌더 |
| 규칙은 model로 (판정 6) | 필터 · 정렬 · 집계 · 표시 규칙은 `model/` 순수 함수 + 단위 테스트. 컴포넌트엔 조립만 | `visibleRows(rows, filter)` | JSX 안 `.filter().sort()` 체인 | 규칙을 테스트하려면 화면을 띄워야 한다 |
| 실패는 경계로 (판정 4) | 섹션은 `useSuspenseQuery`로 읽고, 로딩 · 실패 화면은 경계의 fallback이 맡는다(아래 「로딩 · 에러 경계」). `try/catch`는 이벤트 핸들러 경계에서만 | `<AsyncBoundary rejectedFallback={…}><ArticleSection /></AsyncBoundary>` | 렌더 경로의 `try/catch` · 섹션마다 `isLoading` · `isError` 분기 | 실패 화면이 흩어지고 빠진다 |

- 함수 3층 자리(FSD): 범용 계산 `shared/lib` · 규칙 조립 `entities/<도메인>/model` · 액션 `features/<행동>` 훅 · 핸들러 · 조립 컴포넌트 · 화면
- 호출 자리(JSX 속성)는 이름 있는 함수 하나: ✅ `onChange={handleTitleChange}` · `onClick={() => remove(id)}` ❌ `onChange={(e) => { …여러 줄… }}`
- `useMemo`는 계산이 비쌀 때만. 습관적 `memo` · `useCallback`은 쓰지 않는다
- 상태 갱신은 복사본으로(판정 5): `setRows((prev) => [...prev, row])`. `prev.push` 금지
- 쪼갤 신호: 같은 코드가 2~3곳에서 반복된다 · 관심사가 둘 이상이다 · 리뷰가 벅차다. 너무 잘게 쪼개면 찾기 어렵다
- **300줄 경고**: 파일이 300줄(빈 줄 · 주석 제외)을 넘으면 lint 경고가 난다. 막지 않는다 — 섹션 · 훅 · `model` 계산을 뺄 신호다. 테스트 · 스토리 · 픽스처 · 생성물은 세지 않는다
- **화살표 함수**: `export const Foo = ({ … }: FooProps) => { … }`. `function` 선언 · `function` 표현식으로 컴포넌트를 만들지 않는다. 파일 안 헬퍼도 `const foo = () => …`
- **콜백은 마지막**: props 구조 분해와 `FooProps` 필드 모두 `on*` 콜백을 맨 뒤에 모은다

## 컴포넌트 폴더

한 컴포넌트에 딸린 파일은 그 컴포넌트 이름(kebab-case)의 폴더 하나에 모은다(하네스 레포 ADR-032 D5). 밖에서는 `index.ts`로만 가져온다.

```
features/add-note/ui/writing-form/
  writing-form.tsx            컴포넌트(늘)
  index.ts                    밖에 공개할 이름만(늘)
  writing-form.test.tsx       레이어 표(testing-fe.md)가 테스트를 요구할 때
  writing-form.stories.tsx    장부 「스토리 대상 자리」 안일 때
  writing-form.type.ts        이 컴포넌트만 쓰는 타입
  writing-form.constant.ts    이 컴포넌트만 쓰는 상수
```

- 모으지 않는 것: 훅(이 컴포넌트만 써도 슬라이스 `model/`) · Props 타입(컴포넌트 파일) · `model`이 쓰는 타입(`model/`) · 두 곳 이상이 쓰는 상수(슬라이스 `config/`) · 보조 컴포넌트(같은 파일이 기본) · MSW 핸들러(흉내 내는 요청 함수 옆 `api/`, `testing-fe.md` 「MSW」)
- 스타일은 아래 「스타일 (tailwind)」 절을 따른다. 기존 레포가 스타일 파일을 쓰면 장부 「스타일 방식」대로 이 폴더에 둔다
- FSD가 아닌 레포는 그 레포의 컴포넌트 폴더(예: `components/<이름>/`)에 같은 묶음을 둔다. 기존 레포의 다른 꼴은 장부에 적고 과제마다 옮기지 않는다

## 스타일 (tailwind)

새 레포의 기본이다. 기존 레포는 장부 「스타일 방식」을 따른다. 아래는 쓰는 법이다. 토큰 이름 · 값은 디자인 시스템이 정하고 여기 적지 않는다.

- 유틸리티 클래스로 쓴다. 컴포넌트 스타일 파일을 두지 않는다. 전역 CSS는 `app/styles/index.css` 하나다(Next는 `nextjs.md` 「Next에서 FSD를 쓸 때」)
- 색 · 간격 · 글자 크기는 테마 토큰(`@theme` 변수가 만든 클래스)으로만 쓴다. 대괄호 임의 값(`w-[123px]` 같은 것)은 이유를 주석으로 단 예외만
- 조건부 클래스는 `shared/lib/cn.ts`의 `cn()`(`clsx` + `tailwind-merge`의 `twMerge`) 하나로 합친다. 클래스 문자열을 직접 이어 붙이지 않는다
- 변형(크기 · 강조 같은 것)이 있는 부품은 변형 함수(`class-variance-authority`의 `cva`)로 컴포넌트 파일 한 곳에 정의한다
- `@apply`를 쓰지 않는다. 긴 클래스가 반복되면 컴포넌트로 뺀다
- 표시 부품은 자기 바깥 여백(`m-*`)을 갖지 않는다. 배치 · 간격은 부모가 정한다. 부품은 `className`을 받아 `cn()`으로 자기 클래스 뒤에 합친다
- 클래스 순서는 `prettier-plugin-tailwindcss`가 정한다. 손으로 정렬하지 않는다

## 로딩 · 에러 경계

- 섹션은 `useSuspenseQuery`로 읽는다. 따로 로딩되는 섹션마다 경계를 두고, 페이지와 앱 최상단에도 경계를 둔다
- 경계는 `shared/ui/async-boundary`의 `AsyncBoundary`(`pendingFallback` · `rejectedFallback({ error, reset })`) 하나로 쓴다. `AsyncBoundary`는 TanStack Query `QueryErrorResetBoundary` · `@suspensive/react` `ErrorBoundary` · `Suspense`를 묶는다. 다시 시도하면 쿼리 에러도 같이 지운다
- 에러 경계의 세부는 `@suspensive/react`를 쓴다: `ErrorBoundary`(`resetKeys` · `shouldCatch` · `onError`) · 여러 경계를 한 번에 되돌리는 `ErrorBoundaryGroup`(`blockOutside`로 바깥 그룹의 되돌리기를 막는다)
- 인증 에러(401 같은 것)는 섹션 경계가 잡지 않고 위로 던져 전역에서 처리한다(`shouldCatch`로 거른다)

## 폼

- 폼은 react-hook-form + zod 리졸버(`@hookform/resolvers/zod`의 `zodResolver`)로 쓴다
- 폼 스키마는 `features/<행동>/model/`에 둔다. 폼 값 타입과 API 요청 타입은 따로 두고, 바꾸는 함수(`model/`)로 잇는다
- 제출은 뮤테이션 훅(`hooks.md` 「서버 상태 쓰기와 무효화」)으로 한다
- 서버가 돌려준 필드 에러(problem+json)는 `setError("<필드>", { type: "server", message })`로 그 칸에 붙인다. 칸이 없는 서버 에러는 `setError("root.serverError", …)`

## 린트가 막는 것 · 못 막는 것

막는다(기준: stack-kits v0.5.0 `react-vite/eslint.config.js`): 렌더 중 시각 · 난수(`react-hooks/purity`) · 파생 값을 effect로 맞추기(`react-hooks/set-state-in-effect`) · 상태 원본 변경(`local/no-mutation-in-set-state` · `react-hooks/immutability`) · JSX 속성의 여러 줄 화살표 · 화살표 함수 · 콜백 순서(`no-restricted-syntax`) · 300줄(`max-lines`, 경고) · 표시 부품(`shared/ui` · `entities/*/ui`)의 서버 상태 도구 import(`no-restricted-imports`, `@tanstack/react-query` · `swr`. `shared/ui`의 `AsyncBoundary`가 쓰는 `QueryErrorResetBoundary`만 허용한다. 데이터를 가져오지 않고 실패한 쿼리를 되돌리기만 해서다) · 표시 부품의 zustand 스토어 import(`no-restricted-imports`) · 딸린 파일은 한 폴더 · 파일 이름 = 폴더 이름(`local/component-folder`) · 밖에서는 `index.ts`로만(`local/relative-import` · `no-restricted-imports`) · 접근성 권장 규칙(`eslint-plugin-jsx-a11y`의 `flatConfigs.recommended`). 렌더 경로 `try/catch`는 자식 오류를 잡는 경우만 막는다(`react-hooks/error-boundaries`).

못 막는다(리뷰로 본다): 규칙을 `model`로 빼는 것 · 습관적 `memo` · `useCallback` · 쪼갤 신호 — 무엇이 규칙인지, 비싼지 판단이 든다. 「스타일 (tailwind)」 절의 쓰는 법(토큰만 · `cn()` · 변형 함수 · `@apply` · 바깥 여백) — kit에 tailwind 린트가 없다.
