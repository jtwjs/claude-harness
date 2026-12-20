---
paths: ["src/**"]
checked: 2026-12-20
---

# FSD 레이어 규칙

> 자리와 린트의 자세한 것은 `.claude/references/fsd-layout.md`에, Next의 레이어 이름은 `nextjs.md`에 있다.

## 1. 방향

- **[dep-down-only]** 위에서 아래로만 import 한다: `app → pages → widgets → features → entities → shared`. 거꾸로면 위를 고칠 때 아래가 깨진다 (장치: eslint `boundaries/dependencies` @ `**/*.ts*`)
- **[dep-no-sibling-slice]** 같은 레이어의 다른 슬라이스를 import 하지 않고 아래로 내린다. entity끼리는 한 방향일 때만 `entities/{제공}/@x/{소비}.ts`로 연다 (장치: eslint `boundaries/dependencies` @ `**/*.ts*`)
- **[dep-no-cycle]** 순환 import를 만들지 않는다. 불러오는 순서에 따라 값이 비어 온다 (장치: eslint `import-x/no-cycle` @ `**/*.ts*`)
- **[dep-public-api]** 슬라이스 밖에서는 `index.ts`만 import 한다. 안을 고칠 때 밖이 깨진다 (장치: eslint `no-restricted-imports` "@/entities/*/**" @ `**/*.ts*`)
- **[dep-alias-outside]** 슬라이스 밖은 `@/` 별칭, 안은 상대 경로다. 상대 경로로 나가면 경계 검사를 피한다 (장치: eslint `local/relative-import` @ `**/*.ts*`)
- **[dep-named-exports]** `export default` · `export *`를 쓰지 않는다. 안쪽 이름이 저절로 공개된다 (장치: eslint `no-restricted-syntax` "ExportDefaultDeclaration" @ `**/*.ts*` · eslint `no-restricted-syntax` "ExportAllDeclaration" @ `**/*.ts*`)
- **[dep-no-test-data]** 본문 코드에서 픽스처 · MSW 핸들러를 import 하지 않는다. 가짜 데이터가 운영에 나간다 (장치: eslint `no-restricted-imports` "fixtures" @ `**/*.ts*`)

## 2. 레이어에 두는 것

`app` 진입점 · `pages` 화면 하나 · `widgets` 여러 화면이 쓰는 블록 · `features` 사용자 행동 하나 · `entities` 도메인 하나 · `shared` 도메인과 무관한 것.

- **[fsd-write-in-features]** 쓰기(뮤테이션)는 `features/`, 읽기 · 규칙 · 계산은 `entities/`에 둔다. 무효화할 자리가 한 곳이다
- **[fsd-shared-no-domain]** `shared`에 도메인 문구 · 규칙을 넣지 않는다. 공용으로 올리는 때는 `dep-share-at-third`다
- **[fsd-page-assembles]** 화면 파일은 조립만 한다. 본문은 `ui/<섹션>/`, 계산은 `model/`로 뺀다
- **[fsd-thin-route]** 라우트 파일은 화면 붙이기 · 검색 파라미터 검증 · 미리 불러오기만 한다
- **[fsd-widget-no-router]** `widgets`는 라우터를 부르지 않고 콜백으로 알린다

## 3. 세그먼트

`ui` · `model`(타입 · 계산 · 훅) · `api`(요청 · 쿼리 키 · MSW 핸들러) · `lib`(훅이 아닌 유틸) · `config`. 쓰는 것만 만든다.

- **[dep-model-not-ui]** `model`은 `ui`를 import 하지 않는다. 계산을 시험할 때 화면이 딸려 온다 (장치: eslint `no-restricted-imports` "ui(/" @ `src/**/model/**`)
- **[contract-generated-types]** 계약 타입은 `shared/api`가 다시 내보낸 이름으로 쓴다. 생성물이 바뀌어도 한 곳만 고친다 (장치: eslint `no-restricted-imports` "api/generated" @ `**/*.ts*`)
- **[fsd-env-one-place]** 환경 변수는 `shared/config/env.ts`에서만 읽고 시작할 때 검사한다. 빠진 값을 첫 화면 전에 안다 (장치: eslint `no-restricted-syntax` "name='env'" @ `src/{pages,_pages,widgets,features,entities}/**`)

## 4. 이름 · 파일

- **[fsd-kebab-case]** 폴더 · 파일은 kebab-case다. 대소문자만 다르면 git이 꼬인다 (장치: eslint `check-file/filename-naming-convention` @ `src/{app,_app,pages,_pages,widgets,features,entities,shared}/**`)
- **[fsd-slice-names]** entity는 단수 명사, feature는 `{대상}-{행동}`이다(`article-create`)
- **[fsd-one-component]** 파일 하나에 내보내는 컴포넌트는 하나다 (장치: eslint `local/one-exported-component` @ `src/**/*.tsx`)
- **[fsd-helper-same-file]** 내보내지 않는 보조 컴포넌트는 같은 파일에 둔다. 두 곳이 쓰거나, 상태 · 훅이 있거나, 300줄을 넘을 때만 뺀다. 작은 파일이 쏟아진다
