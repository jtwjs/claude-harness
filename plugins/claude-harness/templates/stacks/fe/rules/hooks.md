---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx", "**/src/**/model/**"]
checked: 2026-12-20
---

# 훅 규칙

> 범위 스토어를 만드는 법, 훅의 입력과 반환, 자주 보는 함정은 `.claude/references/react-ui.md`에 있다.

## 훅

- **[hook-rules-basic]** 훅은 컴포넌트와 훅의 맨 위에서, 일찍 return 하기 전에 부른다. 조건 · 반복문 · `try` 안이면 상태가 뒤바뀐다 (장치: eslint `react-hooks/rules-of-hooks` @ `**/*.{ts,tsx}`)
- **[hook-call-order]** 훅은 `useRef` → `useState` → 구독 · 데이터 훅 → `useMemo` → `useCallback` → `useEffect` 순서로 부른다 (장치: eslint `local/hooks-order` @ `src/**/*.{ts,tsx}`)
- **[hook-in-model]** 훅은 그 슬라이스의 `model/`에, 도메인과 무관하면 `shared/model`에 둔다. 컴포넌트 하나만 써도 같다 (장치: eslint `no-restricted-syntax` "^use[A-Z]" @ `src/**/ui/**/*.tsx`)
- **[hook-no-lifecycle]** `useMount`처럼 `useEffect`만 감싼 훅을 만들지 않는다. 무엇과 맞추는지가 숨는다 (장치: eslint `no-restricted-syntax` "useMount" @ `src/**/*.{ts,tsx}`)
- **[hook-named-by-purpose]** 훅 이름은 무엇을 하는지로 짓는다(`useChatRoom`). 훅을 안 부르는 계산에는 `use`를 붙이지 않는다
- **[hook-extract-when]** 같은 상태 로직이 두 곳에서 필요하면 훅으로 뺀다. 복사한 effect가 따로 바뀌면 두 화면이 다르게 움직여서, 세 곳째를 기다리지 않는다. `useState` 하나는 빼지 않는다
- **[hook-effect-in-hook]** 외부 시스템과 맞추는 effect는 컴포넌트에 두지 않고 쓰임새 이름의 훅으로 감싼다. 포커스 · 스크롤은 둬도 된다
- **[hook-effect-event]** 받은 콜백을 effect 안에서 부르면 `useEffectEvent`로 감싸고 그 effect 옆에만 둔다. 콜백이 바뀔 때마다 effect가 다시 돈다
- **[hook-one-concern]** (권함) 훅 하나는 쓰임새 하나, effect 하나는 외부 시스템 하나를 맡는다. JSX를 돌려주면 컴포넌트로 만든다

훅 파일에는 짝 단위 테스트를 강제하지 않는다. 그 훅을 쓰는 통합 테스트가 맡는다.

## 서버 상태

Next는 `nextjs.md`의 「데이터」를 따른다.

- **[state-server-in-query]** 서버 상태는 TanStack Query로 다룬다. `useEffect`로 불러오거나 스토어에 복사하지 않는다. 캐시가 둘이면 어긋난다
- **[state-query-key-factory]** 쿼리 키와 `queryOptions`는 `entities/<도메인>/api/`의 팩토리에서만 만든다: `all` → `lists` → `list(필터)` → `detail(id)`. 손으로 쓴 키는 무효화에서 빠진다
- **[state-mutation-place]** 뮤테이션 훅은 `features/<행동>/model/`, 요청 함수는 `features/<행동>/api/`에 둔다
- **[state-invalidate]** 성공하면 영향받는 키를 접두사로 무효화한다. 다른 도메인의 키도 같다. 바뀐 대상이 응답에 오면 상세는 `setQueryData`로 넣는다
- **[state-optimistic-rollback]** 낙관적 업데이트는 바로 반응해야 하는 곳에만 쓰고, 실패하면 이전 값으로 되돌린다. 실패한 값이 화면에 남는다

## 상태를 둘 곳

- **[state-place-ladder]** (권함) 여러 곳이 보는 값은 위에서부터 맞는 첫 칸에 둔다

| 값 | 둘 곳 |
|---|---|
| 서버 데이터 | Query 캐시 |
| 새로고침해도 남을 값(필터 · 페이지) | URL |
| 한 컴포넌트만 쓰는 값 | `useState` |
| 가까운 부모 · 자식이 쓰는 값 | props. 깊으면 `children` 조합 |
| 다른 값에서 나오는 값 | 렌더 중 계산 |
| 나머지 도메인 상태 | zustand, `entities/<도메인>/model/`(도메인이 없으면 `shared/model/`) |

- **[state-store-selector]** 스토어는 selector로 필요한 조각만 구독한다. 계산되는 값과 UI 상태(모달 · 탭)는 넣지 않는다. 상관없는 변경에 다시 그린다
- **[state-cross-domain]** 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다. `@x`는 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다
