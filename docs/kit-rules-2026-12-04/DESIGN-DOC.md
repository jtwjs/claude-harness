# 하네스 규칙을 stack-kits v0.4.0에 맞추고 스킬 글의 ADR 번호를 정리하는 설계 문서 (kit-rules)

> 트랙 `kit-rules` · 시작점 main 35cfa71 · 2026-12-04 · 쓴 쪽: 검증 세션(나눔 모드). 이슈 없음(사용자 승인 2026-12-04). 기준 kit: stack-kits 태그 v0.4.0(커밋 53293d2). 이 트랙은 stack-kits를 읽기만 한다. 하네스 규칙이 정본이고 kit이 따른다(사용자, 2026-12-04). 열린 질문 답: 1 · 7(새) 사용자 2026-12-04. 2 · 3 · 4~6은 답 대기.

## 가설

- 가설: 프론트 규칙의 린트 절을 kit v0.4.0 실물에 맞추고 플러그인 글의 ADR 번호를 검사 테스트로 지키면, kit으로 시작한 레포에서 규칙과 린트 · 예제가 다른 말을 하는 곳이 없어지고, 번호만 적힌 하네스 ADR이 PR 전에 잡힌다
- 재는 법: 「kit에 아직 없음」 줄 수(지금 fe 규칙 5줄 + nextjs 1줄 → kit에 정말 없는 nextjs 1줄) · 검사 출력(지금 스킬 글 78건 → 0건) · 재발은 미측정: 머지 뒤 30일 동안 검사가 PR 전에 잡은 건수와 리뷰 · 회고에서 따로 나온 건수 / 2027-01-04
- 틀린 신호: 검사가 통과했는데 리뷰 · 회고에서 번호만 적힌 하네스 ADR이 또 나온다(검사의 빈틈), 또는 kit 레포에서 규칙대로 쓴 코드가 kit 린트에 막힌다

## 간단히

### 1. 한 줄 요약

제안했다: 프론트 규칙 5파일의 린트 절을 kit v0.4.0에 맞춰 고치고, 화면 파일 이름의 옛 꼴(`-screen`)을 지우고 React `app/` 아래 구조를 규칙에 적고, 규칙과 kit이 어긋난 나머지는 열린 질문으로 정하고 kit 쪽 할 일은 「stack-kits에서 바꿀 것」으로 넘기고, 스킬 글 78곳에 「하네스 레포」를 붙이고 같은 실수를 검사 테스트로 막고, 상시 비용 표에 0.54.0 줄을 더한다.

### 2. 문제

- 새 레포가 kit v0.4.0을 받으면 kit 린트는 `export *` · 상대 경로 · 컴포넌트 폴더 · E2E 스펙을 막는데, 하네스 규칙은 같은 항목을 「kit에 아직 없음」이라고 적는다. 에이전트는 막힌다고 믿지 않고 리뷰로 다시 보거나, 반대로 규칙이 낡았다고 판단한다
- 규칙 `fsd.md` §6은 화면 파일을 `pages/<화면>/ui/<화면>-screen.tsx`로 두라고 한다. kit 린트(`local/component-folder`)는 `ui/` 바로 아래 파일을 막는다. 규칙대로 쓰면 kit 레포에서 린트가 실패한다. 이 줄은 하네스 자기 규칙(「컴포넌트 폴더」, ADR-032 D5)과도 어긋난 규칙 오류다(사용자 판단, 2026-12-04)
- 규칙 `fsd.md`는 `app/`에 「라우터 · 전역 프로바이더 · 전역 스타일 · 진입점」을 둔다고만 적는다. 그 안을 어떻게 나누는지, 아래 레이어가 링크를 만들 때 경로 상수를 어디서 가져오는지 정해져 있지 않다
- 같은 실수가 세 번째다: 깐 레포에는 하네스 레포 ADR이 없는데, 플러그인 글이 하네스 ADR을 번호만으로 가리킨다. 템플릿에서 두 번 고쳤고(0.53.0), 스킬 글에는 아직 78곳이 남았다

### 맥락

- 사용자 결정(2026-12-04, 지휘가 넘긴 사실): 이 트랙의 할 일 네 가지 · 이슈 없이 진행 · kit을 고쳐야 하는 쪽이 고르면 이 트랙은 kit을 고치지 않고 「stack-kits에서 바꿀 것」만 보고한다 · 스킬 description은 바꾸지 않는다. 검사 스크립트로 막는 것은 사용자가 2026-12-03에 「다음 하네스 정리 때」로 정했다
- 지휘가 넘긴 기준(2026-12-04, 사용자 지적): 하네스 규칙이 정본이고 kit이 따른다(kit이 더 낡았다). 어긋난 곳을 「하네스를 kit에 맞출까」로 묻지 않는다. 사용자 스택은 TanStack Query · zustand · tailwind · vitest · msw이고, 서버 상태를 `useEffect`로 불러오는 코드는 쓰지 않는다. kit v0.4.0에는 이 중 vitest · msw만 있다(지휘 확인. 검증 세션도 `react-vite/package.json`에서 `msw`만 찾았고 `@tanstack/*` · `zustand` · `tailwindcss` · 라우터는 없었다)
- 사용자 결정(2026-12-04, 채팅, 지휘가 넘긴 사실)
  - 화면 파일 이름: `-screen` 접미사는 규칙 오류라 없앤다. `pages/`의 페이지 컴포넌트는 `-page`를 붙인다: `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(export `<화면>Page`, kit v0.4.0 꼴). `fsd.md` §6 옛 줄을 이 꼴로 고친다. 주체: 사용자
  - React `app/` 아래 구조(새 결정): 세그먼트 폴더로 나눈다. `app/main.tsx`(진입점) · `app/app.tsx`(프로바이더 + 라우터 조립) · `app/providers/app-providers.tsx`(`QueryClientProvider` 등) · `app/routes/router.tsx`(라우트 트리, `pages`의 `*-page`를 lazy import) · `app/styles/index.css`(tailwind 진입). 경로 상수는 `shared/config/routes.ts`(아래 레이어도 링크를 만들어야 하고 `app` import는 금지라서). zustand 도메인 스토어는 슬라이스 `model/`, 앱 전체 상태만 `app/` 또는 `shared/model`. 라우터 라이브러리는 미정(구조는 둘 다 맞다). Next는 자체 라우팅 구조를 따른다(nextjs 규칙에 한 줄). 주체: 사용자(AI 추천 수용)
  - 두 결정을 `fsd.md`(React 쪽 `app` 줄)에 넣고, kit 쪽은 「stack-kits에서 바꿀 것」에 올린다
- kit `app/`(확인함, v0.4.0): `src/app/main.tsx`(진입점) · `src/app/app.tsx`(`ArticlesPage` 하나를 그대로 그림). `providers/` · `routes/` · `styles/` 폴더와 `shared/config/`는 없다
- kit에서 확인한 사실(확인함: `gh api`, 태그 v0.4.0 → 커밋 53293d2. 아래 줄 번호는 kit 파일 기준)
  - 단독 `react-vite/eslint.config.js`와 `fullstack/apps/web/eslint.config.js`는 글자까지 같다(diff 0)
  - kit 테스트 `react-vite/eslint-rules/config.test.js:99-277`이 넘김 목록 1-1 ~ 1-14를 일부러 위반한 코드로 하나씩 확인한다. 2-2는 `:298-307`
  - `nextjs/eslint.config.mjs`는 여전히 `eslint-config-next`만 쓴다. FSD 린트가 없다
  - 넘김 목록에서 v0.4.0에 안 들어간 것: 2-3(nextjs FSD 린트) · 2-4(버전: kit은 Storybook 10.6.7 · Next 16.4.6, 하네스 팩은 Storybook 11 · Next 16.5) · 2-6(훅 예제. kit 소스에 훅 파일이 아직 없다)
  - `eslint-plugin-react-hooks` 범위는 c761456과 v0.4.0 모두 `^7.1.1`이다. 그래서 지금 규칙 글의 `react-hooks/*` 규칙 이름은 그대로 둔다
- 지시문의 11곳을 kit 실물과 대조한 표(하네스 줄 번호는 35cfa71 기준, `plugins/claude-harness/templates/stacks/fe/rules/` 아래)

  | # | 위치 | 지금 | v0.4.0에서 확인한 것 | 처리 |
  |---|---|---|---|---|
  | 1 | `fsd.md:52` | 막는다(기준 c761456) | 더할 것: `export *`(`no-restricted-syntax`, `eslint.config.js:165-169,208`) · 슬라이스 밖 상대 경로 · 이웃 모듈 안쪽 파일(`local/relative-import`, `eslint-rules/relative-import.js:5-49`, `eslint.config.js:297`) · 생성 파일 직접 import(`no-restricted-imports`, `:55-59,76`) · 폴더 · 파일 kebab-case(`check-file/filename-naming-convention` · `check-file/folder-naming-convention`, `:361-385`) · 테스트 · 스토리가 대상 옆(`local/colocated-test`, `:299`) · 해석 실패 import(`import-x/no-unresolved`, `:291-292`) | 고침. 기준을 v0.4.0으로 |
  | 2 | `fsd.md:54` | kit에 아직 없음 6개 | 6개 모두 1번 줄에 들어간다(`config.test.js:100-180`) | 줄을 지움 |
  | 3 | `fsd.md:61` | 지금 61줄은 빈 줄이다. 아래 단락(58줄 「경계 린트는 기본을 막음으로 둬야 동작한다」 · 60-72줄 kit 없는 레포 예시)로 받았다(추정) | kit은 `boundaries/dependencies`를 `default: "allow"`로 두고(`:256-259`) 해석 실패를 `import-x/no-unresolved`로 막는다(`:291-292`, `config.test.js:298-307`). model → ui는 정규식으로 깊이와 상관없이 막는다(`:66-70`). 하네스 예시는 glob 세 개라 2단계 깊이까지만 막는다 | 열린 질문 3 |
  | 4 | `react-components.md:47` | 막는다(기준 c761456) | 더할 것: 표시 부품의 서버 상태 도구 import(`no-restricted-imports`, `shared/ui` · `entities/*/ui`, `@tanstack/react-query` · `swr`만, `:60-65,97-110`) · 딸린 파일은 한 폴더 · 파일 이름 = 폴더 이름(`local/component-folder`, `eslint-rules/component-folder.js:7-15,39-50`, `:298`) · 밖에서는 `index.ts`로만(`local/relative-import` + public API 규칙, `component-folder.js:6`) | 고침 |
  | 5 | `react-components.md:49` | kit에 아직 없음 3개 | 3개 모두 4번 줄에 들어간다(`config.test.js:181-215`) | 줄을 지움 |
  | 6 | `hooks.md:38` | 막는다(기준 c761456) | 더할 것: 생명주기 훅 이름 선언(`no-restricted-syntax`, `:170-175,209`) · `ui` · `api` · `lib` · `config` 파일의 `use[A-Z]` 선언(`no-restricted-syntax`, `:176-181,319-340`) | 고침 |
  | 7 | `hooks.md:40` | kit에 아직 없음 2개 + 한계 문장 | 2개 모두 6번 줄에 들어간다(`config.test.js:255-277`). 「목록 밖 이름 · `use`로 시작하지 않는 훅은 못 잡는다」는 그대로 맞다 | 줄을 지우고 한계 문장은 「못 막는다」 줄로 옮김 |
  | 8 | `testing-fe.md:67` | 막는다(기준 c761456) | 더할 것: E2E(`e2e/**/*.ts`)의 Given/When/Then 접두(`no-restricted-syntax`, `:386-396`) · 테스트 · 스토리가 대상 옆(`local/colocated-test`, `:299`) | 고침 |
  | 9 | `testing-fe.md:69` | kit에 아직 없음 2개 | 2개 모두 8번 줄에 들어간다(`config.test.js:166-180,216-224`) | 줄을 지움 |
  | 10 | `e2e.md:61` | 막는다: 없음(c761456은 `e2e/**`를 린트하지 않음) | v0.4.0은 `e2e/**/*.ts`를 린트한다: 스펙의 `@playwright/test` 직접 import(`no-restricted-imports`, `e2e/specs/**`, `:397-413`) · `page.route` 첫 인자의 문자열 glob(`no-restricted-syntax`, `:182-187,393`) · Given/When/Then 접두(`:392`) | 고침 |
  | 11 | `e2e.md:63` | kit에 아직 없음 3개 | 3개 모두 10번 줄에 들어간다(`config.test.js:216-254`) | 줄을 지움 |
  | 더함 | `../nextjs/rules/nextjs.md:52` | 「stack-kits main c761456」 · FSD 린트 kit에 아직 없음 | v0.4.0 `nextjs/eslint.config.mjs`도 FSD 린트가 없다 | 기준 글자만 v0.4.0으로. 표시는 남김 |

- 규칙과 kit이 어긋난 곳(확인함)
  - 화면 파일: 하네스 `fsd.md:76` `pages/<화면>/ui/<화면>-screen.tsx` · kit `react-vite/src/pages/articles/ui/articles-page/articles-page.tsx`(c761456부터 같은 꼴). kit 린트 `component-folder.js:39-41`은 `ui/` 아래 깊이가 2가 아닌 파일을 막는다. 그래서 하네스 꼴의 파일은 v0.4.0 린트에 막힌다. 하네스 `react-components.md:26-28` 「컴포넌트 폴더」도 폴더 꼴을 요구한다
  - 화면의 데이터 effect: kit `articles-page.tsx:13-28`이 화면 컴포넌트 안에서 `useEffect`로 `getArticles()`를 부르고 상태를 맞춘다. 하네스 `hooks.md:18` 「화면 · 섹션 컴포넌트는 데이터 동기화 effect를 직접 쓰지 않고 훅을 부른다」와 어긋난다. kit에는 서버 상태 도구가 없다(`react-vite/package.json`에 `@tanstack/react-query` · `swr` 없음)
  - 경계 린트 기본값: 위 표 3번
- 스킬 글의 ADR 번호(확인함: 35cfa71에서 스크래치 시제품으로 셈, 아래 「8. 상황별 동작」의 검사 규칙과 같은 기준)
  - `plugins/claude-harness/skills/**`: ADR 번호 88개 · 22파일 69줄. 「하네스 레포」가 붙은 것 4개. 예시로 백틱 안에 쓴 것 4개(`sdd-review/SKILL.md:26` · `sdd/references/design.md:188`)와 자리 표시 `ADR-00N` 1개. 주체 값 「트랙, ADR-026」 1개(`conductor/references/decisions.md:14`). 고칠 것 78개 · 22파일. 지시문의 「21파일 68곳」은 줄 수였고, 그 뒤 `explain/scripts/learn_path.py` 1줄이 더해져 22파일 69줄이 됐다(추정: 세는 법은 지휘 보고에 없었다)
  - `plugins/claude-harness/templates/**`: 고칠 것 0개(붙은 것 19개 · 예외 2개: `CLAUDE.md.tmpl:31` 백틱 예시 · `track-brief.md:41` 「트랙, ADR-026」). 0.53.0(#173)이 고친 그대로다
  - 같은 기준으로 다른 플러그인 폴더: `hooks/` 38개(주석) · `docs/` 1개(`principles/write-for-agents.md:18` 「하네스 ADR-019」) · `scripts/` 1개 · `agents/` 0개
  - 0.53.0의 처리 방식(#173 커밋 메시지): 번호마다 「하네스 레포」를 붙였다. 「트랙, ADR-026」은 `conductor` 스킬과 짝인 주체 값이라 그대로, `CLAUDE.md.tmpl`의 `ADR-003`은 레포 자기 ADR 예시라 대상이 아니라고 적었다
  - 이른 번호 ADR-001 · ADR-006은 하네스 레포 안에서도 두 폴더(`docs/single-conductor-2026-10-31` · `docs/desk-hypothesis-gate-2026-11-12`)가 따로 센다. 「하네스 레포」를 붙여도 하나로 정해지지 않는다(스킬 글 `conductor/scripts/tracks_status.py:18,32,175`)
- 테스트 장치(확인함): `hooks/test.sh`가 `hooks/tests/*.sh`를 차례로 source 한다(`hooks/test.sh:455-466`). 스킬 · 템플릿이 바뀌면 표가 `@docs` 묶음을 고른다(`hooks/test-map.tsv:22,58,60`). 문서를 글자로 검사하는 비슷한 테스트가 `hooks/tests/plugin-paths.sh`다
- 상시 비용 표: `docs/design-notes.md:28-36`. 0.54.0 값은 릴리스 스크립트 출력 `| 0.54.0 | 25 + 5 | 4,301 | 143.4 |`이다(지휘가 넘긴 사실)

### 3. 전체 구조

```mermaid
flowchart LR
  K[stack-kits v0.4.0<br/>린트 설정 · 로컬 규칙 · 예제<br/>읽기만] --> R[fe 규칙 린트 절<br/>5파일 + nextjs 기준]
  K --> Q{어긋난 곳 셋<br/>열린 질문 1~3}
  Q -- 하네스를 맞춤 --> F[fsd.md §5 · §6]
  Q -- kit을 맞춤 --> L[보고: stack-kits에서 바꿀 것]
  S[스킬 글 78곳] --> P[하네스 레포 붙이기]
  T[검사 테스트<br/>스킬 · 템플릿] -. 평소 검증 @docs .-> P
  D[design-notes 상시 비용 표] --> D2[0.54.0 줄]
```

- 바뀌는 파일: 규칙 템플릿(`templates/stacks/fe/**/rules/`) · 스킬 글 22파일 · 테스트 1개 더함 · 테스트 표 1줄 · `docs/design-notes.md` · 이 기능 폴더 문서
- 규칙 템플릿은 설치 레포의 `.claude/rules/`가 된다. 그래서 이 PR은 트랙이 머지하지 않는다

### 4. 고른 안과 버린 안

- kit-mismatch-screen-file(화면 파일 이름): `-screen` 접미사는 규칙 오류라 지운다. 페이지 컴포넌트는 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(export `<화면>Page`). 이유: 하네스 「컴포넌트 폴더」 규칙과 맞추는 하네스 안 정리이고, kit v0.4.0 예제 꼴과도 같다. 버린 안: 「이름은 `-screen`, 꼴만 폴더」(이름만 다른 규칙이 남는다) · 「kit 린트에 예외」(하네스 「컴포넌트 폴더」와 어긋난다). 주체: 사용자(2026-12-04)
- react-app-structure(React `app/` 아래 구조): 세그먼트 폴더 `main.tsx` · `app.tsx` · `providers/app-providers.tsx` · `routes/router.tsx` · `styles/index.css`, 경로 상수 `shared/config/routes.ts`, zustand 도메인 스토어는 슬라이스 `model/`(앱 전체 상태만 `app/` 또는 `shared/model`), 라우터 라이브러리는 미정. Next는 자체 라우팅 구조. 이유: 아래 레이어도 링크를 만들어야 하는데 `app` import는 금지라 경로 상수는 `shared`에 둔다. 주체: 사용자(AI 추천 수용, 2026-12-04)
- kit-mismatch-screen-effect(화면의 데이터 effect): 열린 질문 2. 지휘가 「하네스가 정본」 기준으로 고쳐 사용자에게 물었다. 주체: (답 뒤 채움)
- kit-mismatch-boundary-default(경계 린트 기본값 · kit 없는 레포 예시): 열린 질문 3. 지휘가 「하네스가 정본」 기준으로 고쳐 사용자에게 물었다. 주체: (답 뒤 채움)
- adr-check-scope(검사 범위): 열린 질문 4. 추천 A(스킬 + 템플릿). 주체: (답 뒤 채움)
- adr-check-unit-and-exceptions(붙이는 단위 · 예외): 열린 질문 5 · 6. 추천 번호마다 · 백틱 안 예시와 「트랙, ADR-026」만 예외. 주체: (답 뒤 채움)
- 정한 것(설계 결정 아님): kit은 고치지 않는다(지시문, 사용자 승인 2026-12-04) · 날짜 폴더의 넘김 목록(`docs/ledger-2026-12-03/KIT-HANDOFF.md`)은 고치지 않고 진행 상태는 이 설계서 맥락에 둔다(날짜 폴더 문서는 그 시점 기록) · `nextjs.md:52`의 기준 글자도 같이 고친다(규칙 글이 kit 기준 둘을 가리키지 않게). 주체: 트랙이 정함(하네스 레포 ADR-026)

### 5. 트레이드오프

- 린트 절을 kit 실물에 맞춘다. 얻는 것: 「막는다」 줄을 믿을 수 있고 리뷰가 같은 항목을 다시 보지 않는다. 잃는 것: kit 설정이 바뀌면 규칙 글이 또 낡는다. 기준 태그(v0.4.0)를 적어 어느 시점 사실인지 남기고, harness-doctor 7-a가 레포 설정에 없는 규칙 이름을 ⚠️로 낸다
- 검사는 글자 규칙이다. 얻는 것: 번호만 적힌 하네스 ADR이 평소 검증에서 바로 걸린다. 잃는 것: 번호 꼴이 아닌 가리킴(「결정 31」 · 경로 `docs/...`)과 예외로 둔 자리(백틱 안)는 못 잡는다. 「하네스 레포」를 붙여도 이른 번호의 겹침(ADR-001 · ADR-006)은 남는다
- 번호마다 붙인다(추천일 때). 얻는 것: 템플릿과 꼴이 같고 검사가 단순하다. 잃는 것: 스킬 글이 78곳 × 「하네스 레포 」만큼 길어진다. 스킬 본문은 부를 때만 실려서 상시 비용(description)은 그대로다

### 우리 칸

- 제약: stack-kits에 쓰지 않는다 · 스킬 description은 바꾸지 않는다 · 날짜 폴더 문서를 고치지 않는다 · 머지 · 릴리스 · 태그를 하지 않는다 · 공개 레포라 사람 이름 · 홈 경로를 쓰지 않는다 · 리뷰 지적은 손실 · 보안 · 세컨드브레인 쓰기 · 실제로 안 되는 것만 고친다
- 가정
  - 지시문의 「fsd.md 61」은 §5 아래 단락(58줄 · 60-72줄)이다(추정: 지금 61줄이 빈 줄이고, 그 단락이 kit 없는 레포 안내라 kit과 맞물린다). 확인 방법: 지휘 답(열린 질문 3)
  - kit의 `react-hooks/*` 규칙 이름은 c761456 때와 같다(추정: 두 커밋의 플러그인 범위가 `^7.1.1`로 같다. lock 파일의 실제 판은 보지 않았다)
  - 검사는 스킬 · 템플릿 폴더 전체를 1초 안에 돈다(추정: 파일 수백 개를 한 번 읽는다. 확인 방법: 구현 뒤 `time`으로 한 번 잰다)
  - kit 컴포넌트 폴더 규칙은 `.ts` 스타일 파일(`*.css.ts` 같은 것)을 허용 목록에 두지 않는다. kit에는 그런 스타일 도구가 없어 지금은 문제가 없다(추정 · 이번에 다루지 않음)
- 비기능 수치
  - 상시 비용: 바뀌지 않는다(description 0줄 변경)
  - 검사 실행 시간: 미측정(구현 뒤 한 번 잼)
- 사람이 볼 것: 👤 kit으로 시작한 레포에서 규칙 글의 「막는다」 줄과 kit 린트가 같은 말을 한다(규칙 diff를 kit 파일과 나란히 보고 판단)

## 자세히

### 6. 목표와 비목표

#### 목표

- fe 규칙 5파일의 린트 절이 kit v0.4.0 실물과 맞는다. 「kit에 아직 없음」은 kit에 정말 없는 nextjs FSD 린트 한 줄만 남는다
- 열린 질문 1~3의 답대로 규칙을 고치거나, kit 쪽이면 「stack-kits에서 바꿀 것」을 PR 본문과 지휘 보고에 싣는다
- `fsd.md` §6의 화면 파일 줄이 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(export `<화면>Page`) 꼴이고, `-screen`은 규칙 글 어디에도 남지 않는다
- `fsd.md`의 React `app` 줄에 사용자 결정 7의 구조(다섯 자리 · 경로 상수 자리 · zustand 스토어 자리 · 라우터 미정)가 있고, `nextjs.md`에 「Next는 자체 라우팅 구조를 따른다」 한 줄이 있다
- 「stack-kits에서 바꿀 것」 목록(지금까지, 단독 `react-vite`와 `fullstack/apps/web`을 같이)
  - `src/app/`을 결정 7의 구조로 나눈다: `providers/app-providers.tsx` · `routes/router.tsx`(라우터 라이브러리는 하네스에서 미정) · `styles/index.css`. 지금 `app.tsx`는 `ArticlesPage`를 바로 그린다
  - 경로 상수 `src/shared/config/routes.ts`를 둔다
  - 결정 7은 `QueryClientProvider` · tailwind 진입을 전제한다. kit에는 TanStack Query · tailwind가 없다(열린 질문 2의 답과 같이 정리한다)
  - 화면 파일 이름은 이미 결정 1의 꼴이다(`articles-page/articles-page.tsx`, export `ArticlesPage`). 바꿀 것 없음
- 스킬 글 78곳의 하네스 ADR 번호 앞에 「하네스 레포」가 있다. 뜻은 바꾸지 않는다
- 검사 테스트가 정한 범위에서 「하네스 레포」 없는 ADR 번호를 파일:줄로 잡고, 평소 검증에서 돈다
- 상시 비용 표에 0.54.0 줄이 있다

#### 비목표

- stack-kits 수정: 지시문. kit 쪽 할 일은 보고만 한다
- 다른 ADR을 가리킬 때 뜻을 괄호로 붙이는 일(`sdd` design.md 「다른 ADR을 가리킬 때 번호만 쓰지 않는다」): 이번 일은 「하네스 레포」 붙이기다. 뜻 붙이기까지 하면 78곳 글이 다 바뀐다. 다시 볼 조건: 깐 레포에서 번호의 뜻을 몰라 되물은 일이 1번 생긴다
- 훅 주석 · 플러그인 `docs/` · `scripts/`의 40곳(열린 질문 4가 A일 때): 깐 레포의 에이전트가 거의 읽지 않는 주석이 대부분이고, 훅 폴더는 리뷰 관문 경로라 PR이 커진다. 다시 볼 조건: 그 자리에서 번호만 적힌 하네스 ADR 때문에 생긴 문제가 1번 생긴다
- 이른 번호 겹침(ADR-001 · ADR-006) 풀기: 결정 기록 번호 체계 일이라 이 트랙 밖이다
- 린트 절 밖의 규칙과 kit 차이: E2E POM 파일 이름(하네스 `e2e/pom/<화면>.page.ts` · kit `e2e/pom/articles-page.ts`) · E2E 웹 서버 재사용(하네스 `reuseExistingServer: false` · kit `!process.env.CI`) · 팩 버전 줄(넘김 목록 2-4). 모두 v0.4.0 전부터 있던 차이라 지시문 범위 밖이다. 「하네스가 정본」 기준이면 하네스 글이 맞는지만 확인하고 kit 쪽 후보로 넘긴다. 지휘 보고에 「다음 정리 후보」로 넘긴다
- 넘김 목록 문서 갱신: 날짜 폴더 문서라 고치지 않는다
- `docs/changes/` 쓰기: 다음 버전 PR이 쓴다. 넣을 줄은 구현 보고 때 넘긴다

### 7. 대안 비교

1번 질문(화면 파일 이름)

| 기준 | A 하네스를 kit에 맞춤 | B 이름은 `-screen`, 꼴만 폴더 | C kit을 하네스에 맞춤 |
|---|---|---|---|
| kit 린트 | 그대로 통과 | 통과 | `local/component-folder`에 예외를 더해야 함 |
| kit 예제와 이름 | 같음(`articles-page`) | 다름 → stack-kits에서 바꿀 것 1건(예제 · POM 이름) | 다름 → stack-kits에서 바꿀 것(린트 규칙 + 예제) |
| 하네스 다른 규칙 | `react-components.md` 「컴포넌트 폴더」와 맞음 | 맞음 | 「컴포넌트 폴더」와 어긋남 |
| 고칠 하네스 글 | `fsd.md:76` 1줄 | `fsd.md:76` 1줄 | 없음 |

2번 질문(화면의 데이터 effect)

| 기준 | A kit을 고칠 것으로 보고 | B 하네스 규칙에 예외 | C 둘 다 두고 경고 한 줄 |
|---|---|---|---|
| 규칙 강도 | 그대로 | 약해짐(화면 effect 허용) | 그대로 |
| kit 예제가 규칙과 맞을 때 | stack-kits가 고친 뒤 | 바로 | 맞지 않음 |
| 이 트랙이 고칠 것 | 없음(보고 1건) | `hooks.md:18` | 규칙 글 1줄 |

3번 질문(fsd §5 아래 단락)

| 기준 | A 두 줄 다 kit에 맞춤 | B 58줄만 | C 그대로 |
|---|---|---|---|
| 규칙이 kit 설정을 틀렸다고 말하나 | 아니오 | 아니오 | 예(기본을 막음으로 둬야 한다고 말함) |
| kit 없는 레포 예시의 깊이 | 깊이 무관 | 2단계까지 | 2단계까지 |

4~6번 질문(검사)

| 기준 | 4A 스킬+템플릿 | 4B 플러그인 전체 | 4C 스킬만 |
|---|---|---|---|
| 이번에 고칠 곳 | 78 | 118(훅 주석 38 · docs 1 · scripts 1 더함) | 78 |
| 템플릿 세 번째 실수 | 잡음 | 잡음 | 못 잡음 |
| 리뷰 관문 경로(훅) 변경 | 없음 | 있음 | 없음 |

| 기준 | 5A 번호마다 | 5B 줄마다 한 번 |
|---|---|---|
| 템플릿 19곳과 꼴 | 같음 | 다름 |
| 검사가 놓치는 것 | 없음(번호 바로 앞만 봄) | 한 줄에 다른 뜻의 「하네스 레포」가 먼저 있으면 놓침 |
| 글 길이 | 78곳 × 7글자 늚 | 줄마다 한 번만 늚 |

| 기준 | 6A 백틱 안 + 「트랙, ADR-026」 | 6B 예시 번호를 자리 표시로 | 6C 허용 목록 파일 |
|---|---|---|---|
| 지금 예시 글 | 그대로 | 3줄 고침(설치 레포 `CLAUDE.md` 틀 포함) | 그대로 |
| 빈틈 | 백틱 안에 쓴 하네스 번호 | 없음(주체 값만 예외) | 목록에 적은 자리 |
| 글을 고칠 때 손볼 것 | 없음 | 없음 | 목록도 같이 |

### 8. 상황별 동작

검사(열린 질문 4~6이 추천대로일 때)

| 이럴 때 | 이렇게 |
|---|---|
| 스킬 · 템플릿 글에 `(ADR-031)`처럼 번호만 적은 줄이 있다 | 평소 검증의 `@docs` 묶음에서 검사가 실패하고 `파일:줄: ADR-031`을 보인다. `local-verify.sh`가 체크를 올리지 않는다 |
| 번호 바로 앞에 「하네스 레포 」가 있다 | 통과 |
| 백틱 안(인라인 코드 · 코드 울타리)에 쓴 번호 | 예시로 보고 건너뛴다 |
| 「트랙, ADR-026」 | 건너뛴다(주체 값) |
| `ADR-00N`처럼 숫자 뒤에 글자가 붙었다 | 번호로 보지 않는다 |
| 훅 · 플러그인 `docs/` · `scripts/` 글 | 검사하지 않는다 |
| 스킬 · 템플릿을 바꾸지 않은 PR | 표가 `@docs`를 고르지 않으면 돌지 않는다 |

규칙 글

| 이럴 때 | 이렇게 |
|---|---|
| kit 레포에서 규칙대로 화면 파일을 만든다 | `ui/<화면>-page/<화면>-page.tsx` 폴더 꼴이라 kit 린트(`local/component-folder`)를 통과한다 |
| 아래 레이어(`widgets` · `features`)가 화면 링크를 만든다 | 경로 상수를 `@/shared/config`에서 가져온다. `app`을 import 하지 않는다(레이어 역방향 린트가 막는다) |
| Next 레포 | `fsd.md`의 React `app/` 구조 대신 Next 자체 라우팅 구조를 따른다(`nextjs.md`) |
| 레포 설정에 「막는다」 줄의 규칙 이름이 없다 | harness-doctor 7-a가 ⚠️로 낸다(지금 동작) |
| kit 설정이 없는 레포 | 「막는다」 줄은 리뷰로 본다(지금 글 그대로) |

### 테스트 계획

새 테스트는 「필요한 테스트」(`docs/test-trim-2026-11-30/ADR.md`) 기준 (바) 「실제로 겪은 문제」에 맞는 검사만 쓴다. 같은 실수를 두 번 고쳤다(0.53.0 · 이 트랙). 막는 규칙이라 막을 입력과 통과시킬 입력을 하나씩 둔다. AC-4 ~ AC-9는 글 변경이라 테스트 파일이 아니라 검증 세션이 실물로 대조한다.

| AC | Given | When | Then |
|---|---|---|---|
| AC-1 | 이 브랜치의 `plugins/claude-harness/skills/**` · `templates/**` | 검사 테스트 | 「하네스 레포」 없는 ADR 번호가 0건이다(지금은 78건이라 실패) |
| AC-2 | 임시 폴더의 글 한 줄 `근거(ADR-031)` | 검사 테스트 | `파일:줄: ADR-031` 한 건을 잡는다 |
| AC-3 | 임시 폴더의 글 세 줄: `하네스 레포 ADR-031` · 백틱 안 `ADR-003(설정 스키마를 blocks 패키지에)` · 「트랙, ADR-026」 | 검사 테스트 | 0건이다 |
| AC-4 | fe 규칙 5파일 린트 절 | kit v0.4.0 `react-vite/eslint.config.js` · `eslint-rules/`와 대조 | 「막는다」 줄의 규칙 이름이 모두 kit에 있고, 기준이 v0.4.0이다 |
| AC-5 | `templates/stacks/fe/**` | 「kit에 아직 없음」을 찾는다 | `nextjs.md` 1줄만 나온다 |
| AC-6 | 열린 질문 1~3 · 7의 답 | 규칙 diff와 PR 본문을 본다 | 하네스 쪽 답은 규칙 글에, kit 쪽 할 일은 「stack-kits에서 바꿀 것」에 있다. `templates/**`에 `-screen`이 0건이다 |
| AC-7 | 스킬 글 diff | 단어 단위 diff를 본다 | 더한 글자가 「하네스 레포 」(「하네스 ADR」 자리는 「레포 」)뿐이고, `description:` 줄 변경이 0이다 |
| AC-8 | `docs/design-notes.md` §3 표 | 읽는다 | 0.53.0 줄 아래에 `| 0.54.0 | 25 + 5 | 4,301 | 143.4 |`가 있다 |
| AC-9 | `fsd.md` · `nextjs.md` | 읽는다 | `fsd.md`의 React `app` 줄에 다섯 자리(`main.tsx` · `app.tsx` · `providers/app-providers.tsx` · `routes/router.tsx` · `styles/index.css`) · 경로 상수 `shared/config/routes.ts` · zustand 도메인 스토어는 슬라이스 `model/`(앱 전체 상태만 `app/` 또는 `shared/model`) · 라우터 라이브러리 미정이 있다. `nextjs.md`에 「Next는 자체 라우팅 구조를 따른다」 한 줄이 있다 |

### 9. 열린 질문과 누가 정하나

정할 사람은 모두 사용자다(지휘가 중계). 1~6은 서로 기대지 않아 한 라운드로 물었다. 1~3은 규칙 diff가 걸린다. 지휘가 「하네스 규칙이 정본이고 kit이 따른다」 기준으로 1~3을 고쳐 사용자에게 다시 물었다(2026-12-04). 2026-12-04 답: 1 사용자 결정, 7은 그 답에서 나온 새 결정(사용자, AI 추천 수용). 2 · 3의 선택지는 처음 판이고, 고친 질문의 답이 오면 답대로 고친다. 4~6은 답 대기.

| # | 정할 것 | 선택지(고르면 생기는 일) | 추천 + 이유 체인 | 근거 파일:줄 | 개인 기록 관련 사실 | 주체 · 이유 |
|---|---|---|---|---|---|---|
| 1 | 🔴 화면 파일 이름: 하네스 `fsd.md` §6 `pages/<화면>/ui/<화면>-screen.tsx`와 kit의 컴포넌트 폴더 꼴(`ui/articles-page/articles-page.tsx`) 중 어디에 맞추나 | A 하네스를 kit에 맞춘다: `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(컴포넌트 폴더). kit 예제 · 린트와 바로 맞고 하네스 글 1줄만 고친다 / B 이름은 `-screen`으로 두고 꼴만 폴더로: `ui/<화면>-screen/<화면>-screen.tsx`. 린트는 통과하지만 kit 예제 이름과 달라 stack-kits에서 예제 · E2E POM 이름을 바꿔야 한다 / C kit을 하네스에 맞춘다: kit 린트 `local/component-folder`에 화면 파일 예외를 더해야 하고, 하네스 「컴포넌트 폴더」 규칙과도 어긋난다 | A: kit 린트가 이미 폴더 꼴만 통과시킨다 → 지금 §6대로 쓰면 kit 레포에서 린트가 실패한다 → 하네스 1줄만 고치면 규칙 · 린트 · 예제가 같은 말을 한다 → 궁극: 새 레포가 kit을 받자마자 규칙대로 쓴 화면이 린트를 통과한다(이 트랙 「문제」) | 하네스 `fsd.md:76` · `react-components.md:26-28` · kit `component-folder.js:39-41` · kit `src/pages/articles/ui/articles-page/` | 없음 | 사용자(2026-12-04): `-screen` 접미사는 규칙 오류라 지우고 `pages/<화면>/ui/<화면>-page/<화면>-page.tsx`(export `<화면>Page`)로. A와 같은 꼴이지만 이유는 「하네스 안 정리(ADR-032 D5 「컴포넌트 폴더」와 맞춤)」다 |
| 2 | kit 화면 컴포넌트(ArticlesPage)가 데이터 effect를 직접 쓰는 예제와 하네스 `hooks.md` 경계 규칙 중 어디를 고치나 | A kit을 고친다(하네스 그대로): kit 화면의 effect를 슬라이스 `model/` 훅(예: `entities/article/model/use-articles.ts`)으로 옮긴다. 이 트랙은 「stack-kits에서 바꿀 것」 1건만 보고한다. kit이 고칠 때까지 예제와 규칙이 다르다 / B 하네스를 고친다: `hooks.md`에 「서버 상태 도구가 없으면 화면 하나만 쓰는 조회는 화면 effect 허용」 같은 예외를 더한다. 예제와 바로 맞지만 규칙이 약해져 화면 effect가 늘 수 있다 / C 둘 다 두고 규칙 글에 「kit 예제는 이 줄을 아직 따르지 않는다」 한 줄을 단다 | A: 규칙의 근거는 react.dev 커스텀 훅 문서다(`hooks.md:7`) → 화면이 effect를 쥐면 경쟁 상태 · 정리 코드가 화면마다 복제된다 → kit 예제는 새 레포마다 복사되는 첫 코드라 에이전트가 그 꼴을 따라 한다(넘김 목록 2-5 이유) → 궁극: 예제를 규칙 쪽으로 옮겨야 새 레포의 첫 화면부터 규칙대로 시작한다 | kit `articles-page.tsx:13-28` · 하네스 `hooks.md:18-19` · 넘김 목록 2-6 | 없음 | (지휘가 「하네스가 정본」 기준으로 고쳐 물음, 답 대기) |
| 3 | `fsd.md` §5 아래 단락(지시문 「61」로 받은 곳, 추정)을 kit v0.4.0에 맞추나 | A 둘 다 맞춘다: 58줄을 「경계 린트는 경로 해석에 실패한 import를 조용히 통과시킨다. 해석 실패를 오류로 내는 규칙(kit: `import-x/no-unresolved`)을 켜거나 기본을 막음으로 둔다」로, 60-72줄 예시의 `modelToUi`를 kit의 정규식 꼴(깊이 무관)로 고친다 / B 58줄만 고치고 예시는 둔다. kit 없는 레포 예시는 2단계 깊이까지만 막는다 / C 그대로 둔다. 규칙이 kit 설정(`default: "allow"`)을 틀렸다고 말해, 에이전트가 kit 설정을 규칙대로 바꾸려 할 수 있다 | A: kit 테스트가 「해석되는 같은 레이어 import는 막히고, 해석 실패는 no-unresolved가 막는다」를 확인했다 → 「기본을 막음으로 둬야 동작한다」는 맞지 않는 말이 됐다 → 예시도 kit과 같은 정규식이면 「깊이 무관」이라는 1번 줄 설명과 맞는다 → 궁극: kit 없는 레포가 예시를 베껴도 kit 레포와 같은 것을 막는다 [추정] | 하네스 `fsd.md:52,58,60-72` · kit `eslint.config.js:66-70,256-259,291-292` · kit `config.test.js:298-307` | 없음 | (지휘가 「하네스가 정본」 기준으로 고쳐 물음, 답 대기) |
| 4 | 검사가 볼 폴더 | A `skills/**` + `templates/**`: 이번에 고칠 78곳과 두 번 고친 템플릿을 같이 지킨다. 훅 · 플러그인 `docs/` · `scripts/`의 40곳은 검사 밖에 남는다 / B 플러그인 전체: 그 40곳(훅 주석 38)도 이번에 고친다. 훅 폴더는 리뷰 관문 경로라 PR이 커진다 / C `skills/**`만: 지시문 글자 그대로. 템플릿에서 세 번째 실수가 나도 못 잡는다 | A: 실수가 난 두 곳이 스킬과 템플릿이다 → 두 곳을 다 보면 같은 실수가 다시 들어오는 길이 막힌다 → 훅 주석은 깐 레포의 에이전트가 거의 읽지 않아 지금 고칠 이유가 약하다 → 궁극: 사용자가 정한 「검사로 막는다」가 실제로 실수가 난 자리를 덮는다 | 맥락 「스킬 글의 ADR 번호」 · `hooks/test-map.tsv:58,60` · `.claude/harness.json` `review.gatePaths` | 없음 | (사람 답 뒤 채움) |
| 5 | 「하네스 레포」를 붙이는 단위 | A 번호마다: `(하네스 레포 ADR-022 D2 · 하네스 레포 ADR-031(…))`. 템플릿 19곳과 같은 꼴이고 검사는 번호 바로 앞만 본다. 글이 78곳 × 7글자 늘어난다 / B 줄마다 한 번: 줄에서 번호보다 앞에 「하네스 레포」가 한 번 있으면 통과. 글이 짧지만, 한 줄에 다른 뜻의 「하네스 레포」가 먼저 있으면 번호만 적힌 것을 놓친다 | A: 템플릿이 이미 번호마다 붙였다 → 스킬 글도 같은 꼴이면 읽는 쪽 · 쓰는 쪽이 규칙 하나만 안다 → 검사도 「번호 바로 앞」 하나만 보면 돼 빈틈이 적다 → 궁극: 깐 레포에서 어떤 번호든 하네스 레포 것인지 바로 안다 | `templates/**` 「하네스 레포 ADR」 19곳 · #173 커밋 메시지 | 없음 | (사람 답 뒤 채움) |
| 6 | 검사의 예외 | A 백틱 안(인라인 코드 · 코드 울타리)은 예시로 보고 건너뛰고, 글자 「트랙, ADR-026」 하나만 허용한다. 지금 예시 5곳을 고치지 않는다. 빈틈: 하네스 번호를 백틱 안에 쓰면 못 잡는다 / B 예외를 「트랙, ADR-026」 하나로 줄이고 예시 번호를 자리 표시(`ADR-NNN`)로 바꾼다. 빈틈이 없지만 예시 3줄(설치 레포 `CLAUDE.md` 틀 포함)을 고쳐 규칙 diff가 커진다 / C 허용 목록 파일에 자리를 다 적는다. 글을 고칠 때마다 목록도 고쳐야 한다 | A: 지금 하네스 번호를 백틱 안에 쓴 곳은 이미 「하네스 레포」가 붙은 1곳뿐이다 → 실수는 모두 본문 글에서 났다 → 예시 글을 건드리지 않아 규칙 diff가 늘지 않는다 → 궁극: 검사가 실제로 난 실수를 막으면서 예시는 읽기 쉬운 채로 남는다 [추정] | `sdd-review/SKILL.md:26` · `sdd/references/design.md:188` · `templates/CLAUDE.md.tmpl:31` · `templates/.claude/references/track-brief.md:41` · #173 커밋 메시지 | 없음 | (사람 답 뒤 채움) |
| 7 | React `app/` 아래 구조(1번 답에서 나온 새 결정) | 사용자 답에 지휘가 정리해 넘김(선택지 표 없음) | 세그먼트 폴더: `app/main.tsx` · `app/app.tsx` · `app/providers/app-providers.tsx` · `app/routes/router.tsx` · `app/styles/index.css`, 경로 상수 `shared/config/routes.ts`, zustand 도메인 스토어는 슬라이스 `model/` | 하네스 `fsd.md:13` · kit `src/app/app.tsx` · `src/app/main.tsx` | 사용자 스택: TanStack Query · zustand · tailwind · vitest · msw(지휘가 넘긴 사실) | 사용자(AI 추천 수용, 2026-12-04). 라우터 라이브러리는 미정. Next는 자체 라우팅 구조(`nextjs.md` 한 줄). kit 쪽은 「stack-kits에서 바꿀 것」 |

## 아주 자세히

### 10. 상세 설계

### 11. 공통 관심사

### 12. 배포와 롤백
