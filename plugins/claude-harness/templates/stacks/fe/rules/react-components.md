---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx"]
checked: 2026-12-20
retired: ["fail-catch-in-handler"]
---

# React 컴포넌트

> 화면 조립은 `fsd.md`, 훅은 `hooks.md`가 맡는다. ⏬ 컴포넌트 폴더 · 경계 · `cn()`을 새로 만들 때 `.claude/references/react-ui.md`를 연다. 장치가 적힌 줄도 이 레포의 `eslint.config.*`가 막는지 먼저 본다. 안 막으면 글대로 지킨다.

## 렌더

- **[calc-render-pure]** 렌더 중에 시각 · 난수 · 전역을 읽지 않고 props로 받는다. 안 그러면 스토리와 테스트가 매번 다른 화면을 낸다 (냄새 `side_effects_in_calculation` · `referential_opacity`) (장치: eslint `react-hooks/purity`)
- **[react-actions-outside]** 쿼리 · 뮤테이션 · effect는 화면 · 섹션이 쥐고, 표시 부품은 props만 받는다. 안 그러면 다른 화면과 스토리에서 못 쓴다
- **[react-display-props-only]** `shared/ui` · `entities/*/ui`에서는 쿼리 도구(TanStack Query · swr)와 스토어를 import 하지 않는다. `AsyncBoundary`의 `QueryErrorResetBoundary`만 된다. 안 그러면 부품이 데이터에 묶인다 (장치: eslint `no-restricted-imports` "@tanstack/react-query" @ `src/{shared/ui,entities/*/ui}/**` · eslint `no-restricted-imports` "zustand" @ `src/{shared/ui,entities/*/ui}/**`)
- **[calc-no-derived-effect]** 다른 state에서 나오는 값은 렌더 중에 계산한다. `useEffect`로 맞추면 화면이 한 박자 늦는다 (냄새 `duplicated_source_of_truth`) (장치: eslint `react-hooks/set-state-in-effect`)
- **[calc-rules-in-model]** 필터 · 정렬 · 집계 · 표시 규칙은 `model/`의 순수 함수로 뺀다(업무를 모르는 계산은 `lib/`). 무엇을 테스트할지는 `testing.md`와 `testing-fe.md`의 표가 정한다. 컴포넌트에는 조립만 둔다. 안 그러면 규칙을 시험하려면 화면을 띄워야 한다
- **[state-copy-update]** 상태는 복사본으로 바꾼다. `prev.push`면 화면이 그대로다 (냄새 `mutable_data`) (장치: eslint `local/no-mutation-in-set-state` @ `src/**`)
- **[react-no-habit-memo]** (권함) `memo` · `useMemo` · `useCallback`은 계산이 비쌀 때만 쓴다

## 로딩과 실패

Next에서는 바로 아래 두 줄(`fail-boundary` · `fail-boundary-places`) 대신 `nextjs.md`의 `next-loading-error`를 따른다.

- **[fail-boundary]** 섹션은 `useSuspenseQuery`로 읽고, 로딩 · 실패 화면은 `shared/ui`의 `AsyncBoundary`가 맡는다. 다시 시도하면 쿼리 에러도 지운다. 섹션마다 `isError`로 나누면 실패 화면이 빠진다 (냄새 `inconsistent_failures`)
- **[fail-boundary-places]** 따로 로딩되는 섹션마다, 그리고 페이지와 앱 최상단에 경계를 둔다. 그래야 하나가 실패해도 나머지 화면이 남는다
- **[fail-auth-upward]** 인증 에러(401)는 섹션 경계에서 잡지 않고 위로 던진다(`shouldCatch`). 로그인 이동은 한 곳이 맡는다
- **[fail-no-catch-in-render]** `try/catch`는 렌더 중에는 쓰지 않는다. 자식의 오류를 못 잡는다 (냄새 `inconsistent_failures`)

## 쓰는 꼴

- **[react-named-handler]** JSX 속성에는 이름 있는 함수나 한 줄 위임만 넘긴다 (장치: eslint `no-restricted-syntax` "BlockStatement" @ `src/**`)
- **[react-arrow]** 컴포넌트와 파일 안 헬퍼는 화살표 함수로 쓴다 (장치: eslint `no-restricted-syntax` "FunctionDeclaration" @ `src/**`)
- **[react-callbacks-last]** props 구조 분해와 `*Props`의 `on*` 콜백은 맨 뒤에 모은다 (장치: eslint `no-restricted-syntax` "^on[A-Z]" @ `src/**`)
- **[react-300-lines]** 파일이 300줄을 넘으면 섹션 · 훅 · 계산을 뺄 신호다. 막지는 않는다. 빈 줄 · 주석 · 테스트 · 스토리 · 픽스처 · 생성물은 안 센다 (냄새 `large_class`) (장치: eslint `max-lines` @ `src/**`)
- **[react-one-folder]** 컴포넌트에 딸린 파일은 그 이름(kebab-case)의 폴더 하나에 모은다. FSD가 아닌 레포는 그 레포의 컴포넌트 폴더에서 같은 묶음을 둔다(이미 있는 꼴은 옮기지 않는다) (냄새 예외 `inconsistent_patterns` · `leftover_code`) (장치: eslint `local/component-folder` @ `src/**`)
- **[react-folder-index]** 컴포넌트 폴더 밖에서는 그 폴더의 `index.ts`로만 가져온다. 안 그러면 안을 고칠 때 밖이 깨진다 (냄새 `insider_trading`)
- **[react-folder-outside]** 훅과 `model`이 쓰는 타입은 `model/`에, 두 곳 이상이 쓰는 상수는 `config/`에, 보조 컴포넌트는 같은 파일이 기본이다(두 곳이 쓰거나, 상태 · 훅이 있거나, 300줄을 넘으면 뺀다). 늘 빼면 작은 파일이 쏟아진다. 기존 레포의 다른 꼴은 그대로 두고 과제마다 옮기지 않는다 (냄새 예외 `inconsistent_patterns` · `leftover_code`)
- **[react-a11y]** `eslint-plugin-jsx-a11y` 권장 규칙을 지킨다. 안 그러면 키보드로 못 쓴다 (장치: eslint `jsx-a11y/alt-text` · eslint `jsx-a11y/click-events-have-key-events`)
- **[react-no-raw-html]** 남이 쓴 글(사용자 입력 · 외부 응답 · 로그)은 글자로 그린다. `dangerouslySetInnerHTML` · `innerHTML`로 넣어야 하면 거르는 함수 하나를 거친다. 안 그러면 그 글 안의 스크립트가 사용자 화면에서 돈다

## 스타일 (tailwind)

기존 레포가 tailwind를 쓰지 않으면 지금 코드의 방식을 따른다.

- **[style-tokens]** 색 · 간격 · 글자 크기는 테마 토큰 클래스로만 쓴다. 임의 값(`w-[123px]`)은 이유를 PR에 쓴다
- **[style-cn]** 조건부 클래스는 `shared/lib/cn.ts`의 `cn()` 하나로 합친다. 문자열로 이으면 무엇이 이길지 모른다
- **[style-no-outer-margin]** 표시 부품은 바깥 여백(`m-*`)을 갖지 않는다. 간격은 부모가 정한다. `className`을 받아 `cn()`으로 자기 클래스 뒤에 합친다. 앞에 두면 부모가 준 클래스가 진다
- **[style-variants]** 크기 · 강조 같은 변형은 `cva`로 한 곳에 정의한다
- **[style-no-apply]** `@apply`와 컴포넌트 스타일 파일을 쓰지 않는다. 전역 CSS는 하나다. 되풀이되면 컴포넌트로 뺀다

## 폼

- **[form-schema-in-model]** 폼은 react-hook-form + zod로 쓰고 제출은 뮤테이션 훅으로 한다. 스키마는 `features/<행동>/model/`에, 폼 값과 요청 타입은 따로 두고 `model/`의 함수로 바꾼다
- **[form-server-error]** 서버의 필드 에러는 `setError`로 그 칸에, 칸이 없으면 `root.serverError`에 붙인다
- **[form-submit-once]** 제출하는 동안 같은 제출을 다시 보내지 못하게 막고, 계약에 멱등 키가 있으면 같이 보낸다. 안 그러면 두 번 누른 버튼이 주문을 두 번 만든다
- **[form-server-dedupes]** (사람) 두 번 처리되면 안 되는 제출을 만들 때, 서버가 두 번째 요청을 막는지 모르면 묻는다. 화면에서 막아도 새로 고침과 재전송은 남아서, 마지막으로 막는 쪽은 서버다
