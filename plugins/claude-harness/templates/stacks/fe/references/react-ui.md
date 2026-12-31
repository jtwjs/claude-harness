# 컴포넌트 폴더 · 경계 · 스타일 · 훅의 자세한 것

> 자동으로 실리지 않는다. `react-components.md`와 `hooks.md`가 가리킬 때 연다.

## 컴포넌트 폴더

```
features/add-note/ui/writing-form/
  writing-form.tsx            컴포넌트(늘)
  index.ts                    밖에 공개할 이름만(늘)
  writing-form.test.tsx       testing-fe.md의 표가 테스트를 요구할 때
  writing-form.stories.tsx    Storybook을 쓰는 레포에서, 재사용 컴포넌트이고 상태가 둘 이상일 때
  writing-form.type.ts        이 컴포넌트만 쓰는 타입
  writing-form.constant.ts    이 컴포넌트만 쓰는 상수
```

모으지 않는 것

| 무엇 | 자리 |
|---|---|
| 훅(이 컴포넌트만 써도) · `model`이 쓰는 타입 | 슬라이스 `model/` |
| Props 타입 · 보조 컴포넌트 | 컴포넌트 파일 |
| 두 곳 이상이 쓰는 상수 | 슬라이스 `config/` |
| MSW 핸들러 | 흉내 내는 요청 함수 옆 `api/` |

FSD가 아닌 레포는 그 레포의 컴포넌트 폴더(예: `components/<이름>/`)에 같은 묶음을 둔다. 기존 레포의 다른 꼴은 그대로 두고 과제마다 옮기지 않는다.

300줄을 셀 때 빈 줄 · 주석 · 테스트 · 스토리 · 생성물은 뺀다. 파일을 나눌 신호: 관심사가 둘 이상이다 · 리뷰가 벅차다. 너무 잘게 나누면 찾기 어렵다.

## 경계

`AsyncBoundary`는 `pendingFallback`과 `rejectedFallback({ error, reset })`을 받고 TanStack Query `QueryErrorResetBoundary` · `@suspensive/react` `ErrorBoundary` · `Suspense`를 묶는다. 다시 시도하면 쿼리 에러도 같이 지운다. 표시 부품 가운데 이것만 Query의 것을 부른다. 데이터를 가져오지 않고 실패한 쿼리를 되돌리기만 해서다.

에러 경계의 세부는 `@suspensive/react`를 쓴다: `ErrorBoundary`(`resetKeys` · `shouldCatch` · `onError`), 여러 경계를 한 번에 되돌리는 `ErrorBoundaryGroup`(`blockOutside`로 바깥 그룹의 되돌리기를 막는다).

## 스타일

- `cn()`은 `shared/lib/cn.ts`의 `clsx` + `tailwind-merge`다
- 토큰은 `@theme` 변수가 만든 클래스다. 이름과 값은 디자인 시스템이 정한다
- 전역 CSS는 `app/styles/index.css` 하나다. Next는 `nextjs.md`를 따른다
- 클래스 순서는 `prettier-plugin-tailwindcss`가 정한다. 손으로 정렬하지 않는다

## 범위 스토어

화면이나 위젯마다 따로 만드는 스토어다. 만드는 함수(`createStore`) · Context · 읽기 훅(`useStore(store, selector)`)은 `entities/<도메인>/model/`에 두고, Provider는 위 레이어(`pages` · `widgets`)가 단다. 스토어는 `useState(() => create…Store(props))`로 한 번만 만든다(zustand 공식 문서 「Initialize state with props」).

## 훅의 입력과 반환

- 입력은 원시값이나 `Options` 객체 하나다
- 반환은 값 하나면 그 값, 둘 이상이면 이름 있는 객체(`{ data, isLoading }`)다. 튜플은 부르는 쪽이 이름을 정하는 짝 둘일 때만 쓴다
- 훅은 로직을 나눠 쓰고, 상태는 부르는 곳마다 따로다
- 나눈 훅끼리 값을 주고받아야 하면 한 관심사다

## 훅에서 자주 보는 함정

- URL에서 만든 객체를 deps에 넣으면 참조가 매번 바뀌어 effect가 다시 돈다. 원시값이나 모듈 상수를 넣는다
- 필드마다 setter 훅을 두면 옛 값을 잡은 채로 쓴다. 스키마 하나에 patch 한다
- 필터 변경은 history replace, 화면 이동은 push다
