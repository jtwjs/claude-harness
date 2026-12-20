---
paths: ["**/src/**/*.tsx", "**/app/**/*.tsx"]
checked: 2026-12-20
---

# React 컴포넌트

> 화면 조립은 `fsd.md`, 훅은 `hooks.md`가 맡는다. 자세한 것은 `.claude/references/react-ui.md`에 있다.

## 렌더

- **[calc-render-pure]** 렌더 중에 시각 · 난수 · 전역을 읽지 않고 props로 받는다. 스토리와 테스트가 매번 다른 화면을 낸다 (장치: eslint `react-hooks/purity`)
- **[react-display-props-only]** 표시 부품(`shared/ui` · `entities/*/ui`)은 props만 받고 쿼리 · 스토어를 읽지 않는다. 다른 화면과 스토리에서 못 쓴다 (장치: eslint `no-restricted-imports` "@tanstack/react-query" @ `src/{shared/ui,entities/*/ui}/**` · eslint `no-restricted-imports` "zustand" @ `src/{shared/ui,entities/*/ui}/**`)
- **[calc-no-derived-effect]** 다른 state에서 나오는 값은 렌더 중에 계산한다. `useEffect`로 맞추면 화면이 한 박자 늦는다 (장치: eslint `react-hooks/set-state-in-effect`)
- **[calc-rules-in-model]** 필터 · 정렬 · 집계 · 표시 규칙은 `model/`의 순수 함수로 뺀다. 화면 없이 시험할 수 있다
- **[state-copy-update]** 상태는 복사본으로 바꾼다. `prev.push`면 화면이 그대로다 (장치: eslint `local/no-mutation-in-set-state` @ `src/**`)
- **[react-no-habit-memo]** (권함) `memo` · `useMemo` · `useCallback`은 계산이 비쌀 때만 쓴다

## 로딩과 실패

Next는 `nextjs.md`를 따른다.

- **[fail-boundary]** 섹션은 `useSuspenseQuery`로 읽고, 로딩 · 실패 화면은 `shared/ui`의 `AsyncBoundary`가 맡는다. 섹션마다 `isError`로 나누면 실패 화면이 빠진다
- **[fail-boundary-places]** 섹션 · 페이지 · 앱 최상단마다 경계를 둔다. 나머지 화면이 남는다
- **[fail-auth-upward]** 인증 에러(401)는 섹션 경계에서 잡지 않고 위로 던진다(`shouldCatch`). 로그인 이동은 한 곳이 맡는다
- **[fail-catch-in-handler]** `try/catch`는 이벤트 핸들러에만 쓴다. 렌더 경로에서는 자식의 오류를 못 잡는다

## 쓰는 꼴

- **[react-named-handler]** JSX 속성에는 이름 있는 함수나 한 줄 위임만 넘긴다 (장치: eslint `no-restricted-syntax` "BlockStatement" @ `src/**`)
- **[react-arrow]** 컴포넌트와 파일 안 헬퍼는 화살표 함수로 쓴다 (장치: eslint `no-restricted-syntax` "FunctionDeclaration" @ `src/**`)
- **[react-callbacks-last]** props 구조 분해와 `*Props`의 `on*` 콜백은 맨 뒤에 모은다 (장치: eslint `no-restricted-syntax` "^on[A-Z]" @ `src/**`)
- **[react-300-lines]** 파일이 300줄을 넘으면 섹션 · 훅 · 계산을 뺀다 (장치: eslint `max-lines` @ `src/**`)
- **[react-one-folder]** 컴포넌트에 딸린 파일은 그 이름의 폴더 하나에 모은다 (장치: eslint `local/component-folder` @ `src/**`)
- **[react-a11y]** `eslint-plugin-jsx-a11y` 권장 규칙을 지킨다. 키보드로도 쓸 수 있다 (장치: eslint `jsx-a11y/alt-text` · eslint `jsx-a11y/click-events-have-key-events`)

## 스타일 (tailwind)

기존 레포는 장부 「스타일 방식」을 따른다.

- **[style-tokens]** 색 · 간격 · 글자 크기는 테마 토큰 클래스로만 쓴다. 임의 값(`w-[123px]`)은 이유를 PR에 쓴다
- **[style-cn]** 조건부 클래스는 `cn()`으로 합친다. 문자열로 이으면 무엇이 이길지 모른다
- **[style-no-outer-margin]** 표시 부품은 바깥 여백(`m-*`)을 갖지 않고 `className`을 받는다. 간격은 부모가 정한다
- **[style-variants]** 크기 · 강조 같은 변형은 `cva`로 한 곳에 정의한다
- **[style-no-apply]** `@apply`와 스타일 파일을 쓰지 않는다. 되풀이되면 컴포넌트로 뺀다

## 폼

- **[form-schema-in-model]** 폼은 react-hook-form + zod로 쓰고 제출은 뮤테이션 훅으로 한다. 스키마는 `features/<행동>/model/`에, 폼 값과 요청 타입은 따로 둔다
- **[form-server-error]** 서버의 필드 에러는 `setError`로 그 칸에, 칸이 없으면 `root.serverError`에 붙인다
