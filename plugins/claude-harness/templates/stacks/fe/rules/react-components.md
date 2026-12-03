---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx"]
---

# React 컴포넌트 — 함수형 판정을 컴포넌트 자리에

`functional-programming.md`의 판정 6개를 컴포넌트로 옮긴 것만 적는다. 화면 조립 · 보조 컴포넌트 자리는 `fsd.md` §6, 훅은 `hooks.md`가 맡는다.

| 판정 | 컴포넌트에서 | ✅ | ❌ | 없으면 나빠지는 것 |
|---|---|---|---|---|
| 렌더 = 계산 (판정 1·3) | 같은 props · state면 같은 화면. 렌더 중에 현재 시각 · 난수 · 전역을 읽지 않는다 | `<Clock now={now} />` (위에서 받음) | 렌더 안 `Date.now()` · `Math.random()` | 스토리 · 테스트가 매번 다른 화면을 낸다 |
| 액션은 바깥으로 (판정 2) | 쿼리 · 뮤테이션 · effect는 화면 · 섹션이 쥐고, 표시 부품은 props만 받는다 | `ArticleTable rows={rows}` | 표시 부품 안 `useQuery` | 부품을 스토리 · 다른 화면에서 못 쓴다 |
| 파생 값은 계산 | 다른 state에서 나오는 값은 렌더 중 계산 또는 `model/` 함수. state + `useEffect`로 동기화하지 않는다 | `const total = sumAmounts(rows)` | `useEffect(() => setTotal(…), [rows])` | 한 박자 늦은 화면 · 이중 렌더 |
| 규칙은 model로 (판정 6) | 필터 · 정렬 · 집계 · 표시 규칙은 `model/` 순수 함수 + 단위 테스트. 컴포넌트엔 조립만 | `visibleRows(rows, filter)` | JSX 안 `.filter().sort()` 체인 | 규칙을 테스트하려면 화면을 띄워야 한다 |
| 실패는 값 (판정 4) | 쿼리의 error 상태로 분기. `try/catch`는 이벤트 핸들러 경계에서만 | `if (query.isError) return <ErrorState />` | 렌더 경로의 `try/catch` | 실패 화면이 흩어지고 빠진다 |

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
  writing-form.msw.ts         스토리 · 테스트용 MSW 핸들러
```

- 모으지 않는 것: 훅(이 컴포넌트만 써도 슬라이스 `model/`) · Props 타입(컴포넌트 파일) · `model`이 쓰는 타입(`model/`) · 두 곳 이상이 쓰는 상수(슬라이스 `config/`) · 보조 컴포넌트(같은 파일이 기본)
- 스타일 파일은 레포 방식을 따르고, 파일로 두면 이 폴더에 둔다
- FSD가 아닌 레포는 그 레포의 컴포넌트 폴더(예: `components/<이름>/`)에 같은 묶음을 둔다. 기존 레포의 다른 꼴은 장부에 적고 과제마다 옮기지 않는다

## 린트가 막는 것 · 못 막는 것

막는다(기준: stack-kits main c761456 `react-vite/eslint.config.js`): 렌더 중 시각 · 난수(`react-hooks/purity`) · 파생 값을 effect로 맞추기(`react-hooks/set-state-in-effect`) · 상태 원본 변경(`local/no-mutation-in-set-state` · `react-hooks/immutability`) · JSX 속성의 여러 줄 화살표 · 화살표 함수 · 콜백 순서(`no-restricted-syntax`) · 300줄(`max-lines`, 경고). 렌더 경로 `try/catch`는 자식 오류를 잡는 경우만 막는다(`react-hooks/error-boundaries`).

kit에 아직 없음: 표시 부품의 서버 상태 도구 import · 딸린 파일은 한 폴더 · 파일 이름 = 폴더 이름.

못 막는다(리뷰로 본다): 규칙을 `model`로 빼는 것 · 습관적 `memo` · `useCallback` · 쪼갤 신호 — 무엇이 규칙인지, 비싼지 판단이 든다.
