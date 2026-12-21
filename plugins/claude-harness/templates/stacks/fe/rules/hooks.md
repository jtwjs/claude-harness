---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx", "**/src/**/model/**"]
checked: 2026-12-20
---

# 훅 규칙

> ⏬ 훅의 입력과 반환을 정하거나 범위 스토어를 만들 때 `.claude/references/react-ui.md`를 연다. 장치가 적힌 줄도 이 레포의 `eslint.config.*`가 막는지 먼저 본다. 안 막으면 글대로 지킨다.

## 훅

- **[hook-rules-basic]** 훅은 컴포넌트와 훅의 맨 위에서, 일찍 return 하기 전에 부른다. 조건 · 반복문 · 중첩 함수 · `try` 안이면 상태가 뒤바뀐다 (장치: eslint `react-hooks/rules-of-hooks` @ `**/*.{ts,tsx}`)
- **[hook-call-order]** 훅은 `useRef` → `useState` → 구독 · 데이터 훅(context · 라우터 · Query · 커스텀) → `useMemo` → `useCallback` → `useEffect` 순서로 부른다 (장치: eslint `local/hooks-order` @ `src/**/*.{ts,tsx}`)
- **[hook-in-model]** 훅은 그 슬라이스의 `model/`에, 도메인과 무관하면 `shared/model`에 둔다. 컴포넌트 하나만 써도 같다 (장치: eslint `no-restricted-syntax` "^use[A-Z]" @ `src/**/ui/**/*.tsx`)
- **[hook-no-lifecycle]** `useMount`처럼 `useEffect`만 감싼 훅을 만들지 않는다. 만들면 무엇과 맞추는지가 숨는다 (냄새 `lazy_element`) (장치: eslint `no-restricted-syntax` "useMount" @ `src/**/*.{ts,tsx}`)
- **[hook-named-by-purpose]** 훅 이름은 무엇을 하는지로 짓는다(`useChatRoom`). 훅을 안 부르는 계산에는 `use`를 붙이지 않고 `model/`이나 `lib/`에 둔다 (냄새 `mysterious_name`)
- **[hook-extract-when]** 같은 상태 로직이 두 곳에서 필요하면 훅으로 뺀다. 복사한 effect가 따로 바뀌면 두 화면이 다르게 움직여서, 세 곳째를 기다리지 않는다. 상태 · effect가 섞여 화면 코드가 안 읽힐 때도 뺀다. `useState` 하나는 빼지 않는다 (냄새 예외 `duplicated_code`)
- **[hook-effect-in-hook]** 화면 · 섹션 컴포넌트는 데이터를 맞추는 effect를 직접 쓰지 않고 훅을 부른다. 훅이 상태 · effect · 이벤트 처리를, 컴포넌트가 화면을 맡는다. 데이터와 무관한 effect(포커스 · 스크롤 같은 것)는 둬도 된다. 다른 외부 시스템과 맞추는 effect는 훅으로 감쌀지 먼저 본다
- **[hook-effect-event]** 받은 콜백을 effect 안에서 부르면 `useEffectEvent`로 감싸 deps에서 빼고, 그 effect 옆에 두고 다른 곳에 넘기지 않는다. 안 그러면 콜백이 바뀔 때마다 effect가 다시 돈다
- **[hook-stable-deps]** URL에서 만든 객체를 deps에 넣지 않고, 거기서 꺼낸 원시값을 넣는다. 객체는 매번 새것이라 effect가 되풀이해서 돈다
- **[hook-patch-one-schema]** 여러 필드를 고칠 때 필드마다 setter 훅을 두지 않고 스키마 하나에 patch 한다. 잇달아 바꾸면 앞 변경이 옛 값으로 덮인다
- **[hook-one-concern]** (권함) 훅 하나는 쓰임새 하나, effect 하나는 외부 시스템 하나를 맡는다. 같이 바뀌는 상태 · effect는 한 훅에 두고, 하는 일에 「그리고」가 들어가면 나눈다. JSX를 돌려주면 컴포넌트로 만든다

훅은 로직만 나눠 쓴다. 상태는 부르는 곳마다 따로다. 훅 파일에는 짝 단위 테스트를 강제하지 않는다. 그 훅을 쓰는 통합 테스트가 맡는다.

## 서버 상태 쓰기와 무효화

Next에서 TanStack Query를 어디에 쓸지는 `nextjs.md`의 `next-read-on-server`가 정한다. 쓰는 곳에는 아래 규칙이 똑같이 걸린다.

- **[state-server-in-query]** 서버 상태는 TanStack Query로 다룬다. `useEffect`로 불러오거나 스토어에 복사하지 않는다. 캐시가 둘이면 어긋난다 (냄새 `duplicated_source_of_truth`)
- **[state-query-key-factory]** 쿼리 키와 `queryOptions`는 `entities/<도메인>/api/`의 팩토리에서만 만든다: `all` → `lists` → `list(필터)` → `detail(id)`. 손으로 쓴 키는 무효화에서 빠진다
- **[state-mutation-place]** 뮤테이션 훅은 `features/<행동>/model/`, 요청 함수는 `features/<행동>/api/`에 둔다
- **[state-invalidate]** 성공하면 영향받는 키를 접두사로 무효화한다. 다른 도메인의 키도 같다. 바뀐 대상이 응답에 오면 상세는 `setQueryData`로 넣고 목록은 무효화한다
- **[state-optimistic-rollback]** 낙관적 업데이트는 바로 반응해야 하는 곳에만 쓰고, 실패하면 이전 값으로 되돌린다. 안 그러면 실패한 값이 화면에 남는다

## 상태를 둘 곳

- **[state-place-ladder]** (권함) 여러 곳이 보는 값은 위에서부터 맞는 첫 칸에 둔다 (냄새 예외 `global_data`)

| 값 | 둘 곳 |
|---|---|
| 서버 데이터 | Query 캐시(Next는 `next-read-on-server`) |
| 새로고침해도 남을 값(필터 · 페이지) | URL |
| 한 컴포넌트만 쓰는 값 | `useState` |
| 가까운 부모 · 자식이 쓰는 값 | props. 깊으면 `children` 조합 |
| 다른 값에서 나오는 값 | 렌더 중 계산 |
| 위가 다 아니고, 먼 여러 곳이 읽고 쓰는 도메인 상태 | zustand 스토어 |

- **[state-url-history]** 필터 변경은 history replace, 화면 이동은 push로 쓴다. 필터까지 push면 뒤로 가기가 필터마다 걸린다
- **[state-store-place]** 스토어는 `entities/<도메인>/model/`에, 도메인이 없으면 `shared/model/`에 둔다. 범위 스토어는 `useState(() => create…Store(props))`로 한 번만 만든다. 렌더마다 만들면 상태가 날아간다 (냄새 예외 `global_data`)
- **[state-store-selector]** 스토어는 selector로 필요한 조각만 구독한다. 계산되는 값과 UI 상태(모달 · 탭)는 넣지 않는다. 안 그러면 상관없는 변경에 다시 그린다 (냄새 `duplicated_source_of_truth`)
- **[state-cross-domain]** 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다. `@x`는 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다
