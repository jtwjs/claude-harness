---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx", "**/src/**/model/**"]
---

# 커스텀 훅 분리 기준

react.dev 커스텀 훅 · 훅 규칙 · effect 이벤트 문서를 바탕으로 쓴다. 「(제안)」 표시 줄은 문서에 없고 하네스가 정한 줄이다.

| 축 | 기준 |
|---|---|
| 하나의 관심사 | 훅 하나는 이름 하나로 부를 수 있는 쓰임새 하나를 맡는다(`useOnlineStatus` · `useChatRoom`). 같이 바뀌는 상태 · effect는 한 훅에 둔다. 나눈 훅끼리 값을 주고받아야 하면 한 관심사다. 하는 일을 말할 때 「그리고」가 들어가면 나눈다(제안) |
| 뺄 때 | 외부 시스템과 맞추는 effect를 쓸 때, 쓰임새 이름의 훅으로 감쌀지 먼저 본다 · 같은 상태 로직이 두 곳 이상에서 필요할 때 · 상태 · effect가 섞여 화면 코드가 안 읽힐 때(제안) |
| 빼지 않을 때 | 작은 중복(`useState` 하나) · 훅을 부르지 않는 계산(`model/` 순수 함수, 범용 유틸은 `lib/`, 이름에 `use`를 붙이지 않는다) · `useEffect`만 감싼 생명주기 훅(`useMount` 등) · JSX를 돌려주는 것(컴포넌트로, 제안) |
| 이름 | `use` + 대문자. 무엇을 하는지 말하고 어떻게 하는지는 말하지 않는다(`useChatRoom` ✅ · `useIntervalEffect` ❌) |
| 상태 공유 | 훅은 로직을 나눠 쓰고 상태는 부르는 곳마다 따로다. 같은 값을 여러 곳이 봐야 하면 아래 「상태 공유」 절의 사다리로 둘 곳을 고른다 |
| 입력과 반환 | 입력은 원시값이나 `Options` interface 객체 하나(`typescript.md`). 반환은 값 하나면 그 값, 둘 이상이면 이름 있는 객체(`{ data, isLoading }`). 튜플은 부르는 쪽이 이름을 정하는 짝 둘일 때만(제안) |
| effect 감싸기 | 훅 안 effect 하나는 외부 시스템 하나와 맞춘다(제안). 받은 콜백을 effect 안에서 부르면 `useEffectEvent`로 감싸 deps에서 뺀다. Effect Event는 그 effect 옆에 두고 다른 곳에 넘기지 않는다 |
| 컴포넌트와 훅의 경계 | 훅은 상태 · effect · 이벤트 처리, 컴포넌트는 화면을 맡는다. 화면 · 섹션 컴포넌트는 데이터 동기화 effect를 직접 쓰지 않고 훅을 부른다. 표시 부품은 데이터를 props로 받는다(`react-components.md`) |
| 서버 상태 | 서버 상태는 TanStack Query로 다룬다. `useEffect`로 불러오지 않는다. 데이터와 무관한 effect(포커스 · 스크롤 같은 것)는 화면에 둬도 된다. 쿼리 키 · `queryOptions` 팩토리는 `entities/<도메인>/api/`, 그것을 부르는 훅은 `model/`. Next는 `nextjs.md` 「데이터」를 따른다(제안) |
| 자리 | 늘 그 슬라이스의 `model/`. 컴포넌트 하나만 써도, 서버 상태 훅도 `model/`이고 요청 함수는 `api/`. `lib/`은 훅이 아닌 유틸. 도메인과 무관한 범용 훅은 `shared/model`(하네스 레포 ADR-032 D4) |
| 테스트 | 훅 파일은 짝 단위 테스트를 강제하지 않는다. 그 훅을 쓰는 `features` · `widgets` 통합 테스트가 맡는다(하네스 레포 ADR-032 D4) |

## 서버 상태 쓰기와 무효화

- 쿼리 키는 `entities/<도메인>/api/`의 계층형 팩토리로 만든다: `all` → `lists` → `list(필터)` → `detail(id)`. 키를 다른 곳에서 손으로 다시 쓰지 않는다
- 뮤테이션 훅은 `features/<행동>/model/`, 요청 함수는 `features/<행동>/api/`
- 성공하면 영향받는 키를 접두사로 무효화한다(`invalidateQueries({ queryKey })`는 접두사로 맞춘다). 다른 도메인의 키도 영향받으면 같이 무효화한다
- 응답이 바뀐 대상을 돌려주면 상세는 `setQueryData`로 바로 넣고, 목록은 무효화한다
- 낙관적 업데이트는 즉시 반응이 필요한 곳만 쓴다. 실패하면 이전 값으로 되돌린다(`onMutate`에서 이전 값을 돌려주고 `onError`에서 되돌림)

## 상태 공유

같은 값을 두 곳 이상이 봐야 하면 위에서부터 맞는 칸 하나를 고른다(제안).

| 값의 성격 | 둘 곳 |
|---|---|
| 서버 데이터 | TanStack Query 캐시. 스토어에 복사하지 않는다 |
| 새로고침해도 남아야 하는 값(필터 · 페이지 번호) | URL |
| 한 컴포넌트만 쓰는 값 | `useState` |
| 가까운 부모 · 자식이 같이 쓰는 값 | props. 단계가 깊으면 `children` 조합으로 줄인다 |
| 다른 값에서 계산되는 값 | 저장하지 않고 렌더 중 계산 |
| 위 칸이 다 아니고, 도메인 상태를 먼 여러 곳이 읽고 쓴다 | zustand 스토어 |

- 자리: 스토어는 `entities/<도메인>/model/`. 도메인이 없으면 `shared/model/`. 모달 열림 · 탭 같은 UI 상태는 zustand에 넣지 않는다
- 범위 스토어(화면 · 위젯마다 따로 만드는 스토어): 만드는 함수(`createStore`) · Context · 읽기 훅(`useStore(store, selector)`)은 `entities/<도메인>/model/`에 둔다. Provider를 다는 것은 위 레이어(`pages` · `widgets`)다. Provider 자리는 스토어를 `useState(() => create…Store(props))`로 한 번만 만든다(zustand 공식 문서 「Initialize state with props」 꼴)
- 도메인끼리: 위 레이어에서 두 도메인을 같이 읽어 조립하는 것이 먼저다. `@x` 슬롯은 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다(`fsd.md` §2)
- 쓰는 법: selector로 필요한 조각만 구독한다 · 계산되는 값은 스토어에 저장하지 않는다 · 표시 부품은 스토어를 import 하지 않고 props로 받는다 · 테스트마다 스토어를 처음 상태로 되돌린다(`testing-fe.md`)

## 훅 규칙 기본

- 컴포넌트와 커스텀 훅의 맨 위에서, 일찍 return 하기 전에 부른다
- 반복문 · 조건 · 중첩 함수 · `try`/`catch` 안에서 부르지 않는다
- **훅 순서**: `useRef` → `useState` → 구독 · 데이터 훅(context · 라우터 · Query · 커스텀) → `useMemo` → `useCallback` → `useEffect`

## 함정 예시

기준의 근거가 아니다. 자주 보이는 모양이다.

- URL에서 만든 객체를 deps에 넣으면 참조가 매번 바뀌어 effect가 다시 돈다. 원시값이나 모듈 상수를 넣는다
- 필드마다 setter 훅을 두면 stale closure가 생긴다. 스키마 하나에 patch 한다
- 필터 변경은 history replace, 화면 이동은 push 한다

## 린트가 막는 것 · 못 막는 것

막는다(기준: stack-kits v0.5.0 `react-vite/eslint.config.js`): 훅 규칙 기본(`react-hooks/rules-of-hooks`) · 훅 순서(`local/hooks-order`) · 생명주기 훅 이름(`useMount` · `useUnmount` · `useUpdateEffect` · `useEffectOnce`) 선언 · `ui` · `api` · `lib` · `config` 파일의 `use[A-Z]` 선언(`no-restricted-syntax`).

못 막는다(리뷰로 본다): 하나의 관심사 · 이름이 하는 일을 말하는지 — 뜻 판단이 든다. 생명주기 훅 목록 밖 이름이나 `use`로 시작하지 않는 훅 — 이름으로만 잡는다. `useEffect`로 서버 데이터를 불러오는 것 · 상태 공유 사다리 — kit에 린트가 없다.
