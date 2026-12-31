---
paths: ["src/**"]
checked: 2026-12-20
retired: ["fsd-helper-same-file"]
---

# FSD 레이어 규칙

> Next의 레이어 이름은 `nextjs.md`에 있다. ⏬ `app/` · 라우터 · 개발용 가짜 API · 경계 린트를 만지거나 파일 자리를 정할 때 `.claude/references/fsd-layout.md`를 연다. 장치가 적힌 줄도 이 레포의 `eslint.config.*`가 막는지 먼저 본다. 안 막으면 글대로 지킨다.

## 1. 방향

- **[dep-down-only]** 위에서 아래로만 import 한다: `app → pages → widgets → features → entities → shared`. 거꾸로면 위를 고칠 때 아래가 깨진다 (냄새 `inverted_dependency`) (장치: eslint `boundaries/dependencies` @ `**/*.ts*`)
- **[dep-no-sibling-slice]** 같은 레이어의 다른 슬라이스를 import 하지 않고 아래로 내린다. entity끼리는 아래 조건에 맞을 때만 `entities/{제공}/@x/{소비}.ts`로 연다 (냄새 `insider_trading`) (장치: eslint `boundaries/dependencies` @ `**/*.ts*`)
- **[dep-no-cycle]** 순환 import를 만들지 않는다. 만들면 순서에 따라 값이 비어 온다 (냄새 `cyclic_dependency`) (장치: eslint `import-x/no-cycle` @ `**/*.ts*`)
- **[dep-public-api]** 슬라이스 밖에서는 `index.ts`만 import 한다. 안 그러면 안을 고칠 때 밖이 깨진다 (냄새 `insider_trading`) (장치: eslint `no-restricted-imports` "@/entities/*/**" @ `**/*.ts*`)
- **[dep-alias-outside]** 슬라이스 밖은 `@/` 별칭, 안은 상대 경로다. 상대 경로로 나가면 경계 검사를 피한다 (장치: eslint `local/relative-import` @ `**/*.ts*`)
- **[dep-named-exports]** `export default` · `export *`를 쓰지 않는다(예외: Storybook이 요구하는 `*.stories.tsx` · `.storybook/`). 쓰면 안쪽 이름이 저절로 공개된다 (장치: eslint `no-restricted-syntax` "ExportDefaultDeclaration" @ `**/*.ts*` · eslint `no-restricted-syntax` "ExportAllDeclaration" @ `**/*.ts*`)
- **[dep-no-test-data]** 본문 코드에서 픽스처 · MSW 핸들러를 import 하지 않는다. 예외는 `app/main.tsx`가 개발 환경일 때만(`import.meta.env.DEV`) 하는 동적 import 하나다. 그 밖에서 하면 가짜 데이터가 운영에 나간다 (장치: eslint `no-restricted-imports` "fixtures" @ `**/*.ts*`)

entity끼리 여는 자리는 `entities/{제공}/@x/{소비}.ts` 하나다. 한 방향이고, 한 도메인의 규칙이 다른 도메인 없이 성립하지 않을 때만 연다. 그 밖에 두 도메인을 같이 읽는 일은 위 레이어에서 조립한다

위 레이어는 아래 레이어를 건너뛰어 써도 된다(`pages` → `entities`). 두 슬라이스가 서로 필요하면 경계를 다시 가른다. (냄새 예외 `leaky_boundary`)

린트 설정을 고치면 일부러 어긴 코드를 넣어 실제로 막는지 본다. 뒤 블록이 앞 블록의 금지를 통째로 덮어 조용히 꺼진다.

## 2. 레이어에 두는 것

`app` 진입점 · `pages` 화면 하나(화면 필터와 저장 형식 사이 변환도) · `widgets` 여러 화면이 쓰는 블록 · `features` 사용자 행동 하나 · `entities` 도메인 하나.

- **[fsd-write-in-features]** 쓰기(뮤테이션)는 `features/`, 읽기 · 규칙 · 계산은 `entities/`에 둔다. 무효화할 자리가 한 곳이다
- **[fsd-shared-no-domain]** `shared`에 도메인 문구 · 규칙을 넣지 않는다. 공용으로 올리는 때는 냄새 `duplicated_code`다
- **[fsd-page-assembles]** 화면 파일은 조립만 한다(섹션 배치 · 데이터 훅 연결 · 라우트 파라미터). 본문은 `ui/<섹션>/`, 계산은 `model/`로 뺀다
- **[fsd-thin-route]** 라우트 파일(`src/routes/`)은 화면 붙이기 · 검색 파라미터 검증 · 미리 불러오기(entities의 `queryOptions`로)만 한다
- **[fsd-generated-routes]** 생성되는 `src/routeTree.gen.ts`를 손으로 고치지 않는다. 고쳐도 다음 생성 때 사라진다
- **[fsd-widget-no-router]** `widgets`는 라우터를 부르지 않고 콜백으로 알린다

## 3. 세그먼트

`ui` · `model`(타입 · 계산 · 훅) · `api`(요청 · 쿼리 키 · `queryOptions` · MSW 핸들러. 훅은 안 둔다) · `lib`(훅이 아닌 유틸) · `config`. 쓰는 것만 만든다. 안쪽 방향은 `ui` → `model` → `api` → `lib` · `config`다.

- **[dep-model-not-ui]** `model`은 `ui`를 import 하지 않는다. 타입 하나도 같다. 그 타입을 `model`로 옮긴다. 안 그러면 계산을 시험할 때 화면이 딸려 온다 (냄새 `inverted_dependency`) (장치: eslint `no-restricted-imports` "ui(/" @ `src/**/model/**/*.ts*`)
- **[contract-generated-types]** 계약 타입은 `shared/api`가 다시 내보낸 이름으로 쓴다. 생성 파일의 자리가 바뀌어도 `shared/api`만 고친다 (냄새 `shotgun_surgery` · `leaky_boundary`) (장치: eslint `no-restricted-imports` "api/generated" @ `**/*.ts*`)
- **[fsd-env-one-place]** 환경 변수는 `shared/config/env.ts`에서만 읽고 시작할 때 검사한다(예외: 위의 `import.meta.env.DEV`. Next의 서버 값은 `next-server-only`). 빠진 값을 먼저 안다 (장치: eslint `no-restricted-syntax` "name='env'" @ `src/{pages,_pages,widgets,features,entities}/**/*.ts*`)

## 4. 이름 · 파일

- **[fsd-kebab-case]** 폴더 · 파일은 kebab-case다(예외: 라우트 파일 · `_app` · `_pages` · `@x`). 대소문자만 다르면 git이 꼬인다 (장치: eslint `check-file/filename-naming-convention` @ `src/{app,_app,pages,_pages,widgets,features,entities,shared}/**/*.ts*`)
- 컴포넌트 이름은 PascalCase다. 테스트 · 스토리는 대상 파일 옆에 둔다(`test-beside-target`)
- **[fsd-slice-names]** entity는 단수 명사, feature는 `{대상}-{행동}`이다(`article-create`)
- **[fsd-one-component]** 파일 하나에 export 컴포넌트는 하나다 (장치: eslint `local/one-exported-component` @ `src/**/*.tsx`)
