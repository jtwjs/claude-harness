import js from "@eslint/js";
import boundaries from "eslint-plugin-boundaries";
import checkFile from "eslint-plugin-check-file";
import { createTypeScriptImportResolver } from "eslint-import-resolver-typescript";
import { importX } from "eslint-plugin-import-x";
import jsxA11y from "eslint-plugin-jsx-a11y";
import reactHooks from "eslint-plugin-react-hooks";
import reactRefresh from "eslint-plugin-react-refresh";
import storybook from "eslint-plugin-storybook";
import testingLibrary from "eslint-plugin-testing-library";
import { defineConfig, globalIgnores } from "eslint/config";
import globals from "globals";
import tseslint from "typescript-eslint";

import { local } from "./eslint-rules/index.js";

// FSD 레이어. 위가 아래를 import 한다 — 아래가 위를 import 하면 lint 에러.
const LAYERS = ["app", "pages", "widgets", "features", "entities", "shared"];
// 슬라이스가 있는 레이어. 같은 레이어의 다른 슬라이스는 import 하지 않는다(entities 는 @x 슬롯만 예외)
const SLICED = ["pages", "widgets", "features", "entities"];
// *.msw.* 는 테스트·스토리가 쓰는 MSW 핸들러. 픽스처를 import 하고 번들에 들어가지 않는다
const TEST_FILES = ["**/*.test.*", "**/*.stories.*", "**/*.msw.*"];
// 300줄 경고에서 빼는 것: 테스트·스토리·MSW + 큰 픽스처 데이터
const MAX_LINES_IGNORES = [...TEST_FILES, "**/fixtures.ts", "**/*.fixture.ts"];

const layerRule = (layer) => ({
  group: LAYERS.slice(0, LAYERS.indexOf(layer)).flatMap((upper) => [
    `@/${upper}`,
    `@/${upper}/**`,
    `**/${upper}`,
    `**/${upper}/**`,
  ]),
  message: `FSD: ${layer} 는 위 레이어(${LAYERS.slice(0, LAYERS.indexOf(layer)).join(", ")})를 import 하지 않는다.`,
});
const fixtureRule = {
  group: [
    "**/fixtures",
    "**/fixtures.*",
    "**/fixtures/**",
    "**/*.msw",
    "**/*.msw.*",
  ],
  message:
    "픽스처·MSW 핸들러는 *.test.* · *.stories.* · *.msw.* 에서만 import 한다.",
};
// @x 슬롯 예외는 entities 안에서만. 다른 레이어가 @x 경로로 들어오면 깊은 import 로 막힌다
const publicApiRule = (layer) => ({
  group: [
    ...SLICED.map((sliced) => `@/${sliced}/*/**`),
    "@/shared/*/*/**",
    ...(layer === "entities" ? ["!@/entities/*/@x", "!@/entities/*/@x/*"] : []),
  ],
  message:
    "슬라이스 안쪽 파일 대신 슬라이스의 index.ts(public API)에서 import 한다(shared 는 @/shared/<segment>/<module> 까지) — 안쪽 경로에 기대면 슬라이스 안을 고칠 때마다 바깥이 깨진다. entities 교차 import 는 @/entities/<provider>/@x/<consumer> 로",
});
const generatedRule = {
  group: ["@/shared/api/generated", "**/api/generated", "**/api/generated.*"],
  message:
    "계약 생성 파일을 직접 import 하지 말고 @/shared/api 가 다시 내보낸 이름을 쓴다 — 생성물이 바뀌어도 고칠 곳이 shared/api 한 곳이다",
};
// 표시 부품(shared/ui · entities/*/ui)은 데이터를 props 로 받는다.
// QueryErrorResetBoundary 는 데이터를 가져오지 않고 실패한 쿼리를 되돌리기만 해서 shared/ui/async-boundary 가 쓴다
const serverStateRule = {
  group: ["@tanstack/react-query", "@tanstack/react-query/**", "swr", "swr/**"],
  allowImportNames: ["QueryErrorResetBoundary"],
  message:
    "표시 부품(shared/ui · entities/*/ui)에서 서버 상태 도구를 쓰지 말고 데이터를 props 로 받는다 — 표시 부품이 데이터를 가져오면 스토리 · 다른 화면에서 못 쓴다. 쿼리는 화면 · 섹션이나 model/ 훅이 쥔다",
};
const clientStateRule = {
  group: ["zustand", "zustand/**"],
  message:
    "표시 부품(shared/ui · entities/*/ui)에서 zustand 스토어를 쓰지 말고 값을 props 로 받는다 — 표시 부품이 스토어를 읽으면 스토리 · 다른 화면에서 못 쓴다. 스토어는 화면 · 섹션이나 model/ 훅이 읽는다",
};
const modelToUiRule = {
  regex: "^(\\.\\./)+ui(/|$)",
  message:
    "model 에서 ui 를 import 하지 말고 필요한 타입·계산을 model 로 옮긴다 — model 은 화면 없이 테스트하는 층이라 ui 를 알면 순수 계산이 화면에 묶인다",
};

// no-restricted-imports 는 뒤 설정이 앞 설정을 덮어쓰므로(병합 안 됨) 레이어×(본문|model|테스트) 조합마다 한 블록씩 만든다
const restrictions = LAYERS.flatMap((layer) => {
  const files = [`src/${layer}/**/*.{ts,tsx}`];
  const upper = LAYERS.indexOf(layer) > 0 ? [layerRule(layer)] : [];
  const body = [...upper, fixtureRule, publicApiRule(layer), generatedRule];
  const uiFiles = {
    entities: "src/entities/*/ui/**/*.{ts,tsx}",
    shared: "src/shared/ui/**/*.{ts,tsx}",
  }[layer];
  return [
    {
      files,
      ignores: TEST_FILES,
      rules: { "no-restricted-imports": ["error", { patterns: body }] },
    },
    {
      files: [`src/${layer}/**/model/**/*.{ts,tsx}`],
      ignores: TEST_FILES,
      rules: {
        "no-restricted-imports": [
          "error",
          { patterns: [...body, modelToUiRule] },
        ],
      },
    },
    ...(uiFiles
      ? [
          {
            files: [uiFiles],
            ignores: TEST_FILES,
            rules: {
              "no-restricted-imports": [
                "error",
                { patterns: [...body, serverStateRule, clientStateRule] },
              ],
            },
          },
        ]
      : []),
    {
      files: TEST_FILES.map((t) => `src/${layer}/${t}`),
      rules: {
        "no-restricted-imports": [
          "error",
          { patterns: [...upper, generatedRule] },
        ],
      },
    },
  ];
});

// 라우트 파일(src/routes, TanStack Router 파일 기반)은 FSD 레이어 밖이다. pages · entities 의 public API 만 가져와 붙인다
const routeRestrictions = {
  files: ["src/routes/**/*.{ts,tsx}"],
  rules: {
    "no-restricted-imports": [
      "error",
      { patterns: [fixtureRule, publicApiRule("routes"), generatedRule] },
    ],
  },
};

// no-restricted-syntax 도 덮어쓰므로 파일 종류마다 전체 목록을 만든다
const syntax = {
  propsInterface: {
    selector:
      "TSTypeAliasDeclaration[id.name=/(Props|Options)$/] > TSTypeLiteral",
    message:
      "Props · Options 는 type 객체 대신 interface 로 쓴다 — 컴포넌트 · 훅과 호출자 사이의 약속(규격)이라서. 교차 · 유니온이 필요할 때만 type",
  },
  callbackLastInProps: {
    selector:
      ":matches(VariableDeclarator[id.name=/^([A-Z]|use[A-Z])/] > ArrowFunctionExpression, VariableDeclarator[id.name=/^[A-Z]/] > CallExpression > ArrowFunctionExpression) > ObjectPattern > Property[key.name=/^on[A-Z]/] ~ Property[key.name!=/^on[A-Z]/]",
    message:
      "컴포넌트 · 훅 파라미터에서 on* 콜백을 중간에 두지 말고 구조 분해 맨 뒤로 모은다 — 값과 이벤트가 섞이지 않아 props 를 한눈에 읽는다",
  },
  callbackLastInInterface: {
    selector:
      "TSInterfaceDeclaration[id.name=/(Props|Options)$/] > TSInterfaceBody > TSPropertySignature[key.name=/^on[A-Z]/] ~ TSPropertySignature[key.name!=/^on[A-Z]/]",
    message:
      "Props · Options interface 에서 on* 콜백 필드를 중간에 두지 말고 맨 뒤로 모은다 — 값과 이벤트가 섞이지 않아 규격을 한눈에 읽는다",
  },
  noFunctionDeclaration: {
    selector: "FunctionDeclaration",
    message:
      "function 선언 대신 const 화살표 함수를 쓴다 — 함수 모양이 하나면 호이스팅 · this 바인딩 차이를 신경 쓸 일이 없다",
  },
  noFunctionExpression: {
    selector:
      "FunctionExpression:not(MethodDefinition > FunctionExpression):not(Property[method=true] > FunctionExpression):not(Property[kind=/^(get|set)$/] > FunctionExpression)",
    message:
      "function 표현식 대신 화살표 함수를 쓴다 — 함수 모양이 하나면 this 바인딩 차이를 신경 쓸 일이 없다",
  },
  noTypeAssertion: {
    selector:
      "TSAsExpression > .typeAnnotation:not(TSTypeReference[typeName.name='const']), TSTypeAssertion",
    message:
      "as 단언 대신 타입 가드 · 좁히기(typeof · in · 판별 유니온)로 타입을 증명한다 — 단언은 컴파일러를 끄는 것이라 실제 값이 다르면 런타임에서야 터진다. as const 는 허용",
  },
  noExportDefault: {
    selector: "ExportDefaultDeclaration",
    message:
      "export default 대신 이름 있는 export 를 쓴다 — 이름이 하나로 고정돼 검색 · 리팩터링이 쉽고, 배럴이 그 이름을 그대로 하나씩 다시 내보낸다",
  },
  noExportAll: {
    selector: "ExportAllDeclaration",
    message:
      "export * 대신 공개할 이름을 하나씩 다시 내보낸다 — export * 면 안쪽 파일에 export 를 더하는 순간 저절로 공개된다",
  },
  noLifecycleHook: {
    selector:
      ":matches(VariableDeclarator, FunctionDeclaration) > Identifier.id[name=/^(useMount|useUnmount|useUpdateEffect|useEffectOnce)$/]",
    message:
      "useMount · useUnmount · useUpdateEffect · useEffectOnce 같은 생명주기 훅을 만들지 않는다 — effect 의존성을 숨긴다. 무엇과 맞추는지 이름 붙인 훅(useChatRoom)이나 useEffect 를 그대로 쓴다",
  },
  noHookOutsideModel: {
    selector:
      ":matches(VariableDeclarator, FunctionDeclaration) > Identifier.id[name=/^use[A-Z]/]",
    message:
      "훅(use*)을 ui · api · lib · config 에 두지 말고 그 슬라이스의 model/ 에 둔다(범용 훅은 shared/model) — 훅 자리가 하나라야 찾기 쉽고 테스트 대상을 자리로 정한다",
  },
  noPageRouteGlob: {
    selector:
      "CallExpression[callee.type='MemberExpression'][callee.property.name='route'] > :matches(Literal:not([regex]), TemplateLiteral).arguments:first-child",
    message:
      'page.route 에 URL glob 문자열을 넘기지 말고 (url) => url.pathname.startsWith("/api/") 처럼 경로로 거른다 — glob 은 개발 서버가 내려주는 소스 모듈 경로(/src/shared/api/…)까지 잡아 오류 없이 빈 화면만 뜬다',
  },
  noMultilineJsxArrow: {
    selector:
      "JSXAttribute > JSXExpressionContainer > ArrowFunctionExpression > BlockStatement",
    message:
      "JSX 속성에 여러 줄 화살표를 쓰지 않는다 — 이름 있는 핸들러로 뺀다(한 줄 위임 () => f(id) 은 허용)",
  },
  noImportMetaEnv: {
    selector:
      "MemberExpression[object.type='MetaProperty'][property.name='env']",
    message:
      "import.meta.env 를 직접 읽지 말고 @/shared/config 의 env 를 쓴다 — 값 검사(zod)가 shared/config/env.ts 한 곳이라야 값이 빠졌을 때 첫 화면 전에 실패한다",
  },
  // app/main.tsx 의 개발 서버 가짜 API 시작만 import.meta.env.DEV 를 읽는다(빌드 때 상수로 바뀌어 운영 번들에서 MSW 가 빠진다)
  noImportMetaEnvExceptDev: {
    selector:
      "MemberExpression[object.type='MetaProperty'][property.name='env']:not(MemberExpression[property.name='DEV'] > MemberExpression.object)",
    message:
      "import.meta.env 는 개발 서버 가짜 API 시작(import.meta.env.DEV)만 읽는다. 다른 값은 @/shared/config 의 env 를 쓴다",
  },
  noGivenWhenThenPrefix: {
    selector:
      "CallExpression:matches([callee.name=/^(describe|context|it|test)$/], [callee.object.name=/^(describe|context|it|test)$/]) > Literal.arguments:first-child[value=/^(Given|When|Then):/]",
    message:
      "테스트 이름에 Given: · When: · Then: 접두를 붙이지 말고 문장으로 쓴다 — describe · context · it 계층이 이미 뜻을 나눈다",
  },
};
const COMMON_SYNTAX = [
  syntax.propsInterface,
  syntax.callbackLastInProps,
  syntax.callbackLastInInterface,
  syntax.noFunctionDeclaration,
  syntax.noFunctionExpression,
  syntax.noTypeAssertion,
  syntax.noExportAll,
  syntax.noLifecycleHook,
  syntax.noImportMetaEnv,
];
const restrictedSyntax = (...extra) => ["error", ...COMMON_SYNTAX, ...extra];
const restrictedSyntaxWithoutEnv = (...extra) => [
  "error",
  ...COMMON_SYNTAX.filter((rule) => rule !== syntax.noImportMetaEnv),
  ...extra,
];

export default defineConfig([
  globalIgnores([
    "dist",
    "playwright-report",
    "test-results",
    "storybook-static",
    "src/shared/api/generated.ts",
    "src/routeTree.gen.ts",
    "public/mockServiceWorker.js",
  ]),
  {
    files: ["**/*.{ts,tsx}"],
    extends: [
      js.configs.recommended,
      tseslint.configs.recommended,
      reactHooks.configs.flat.recommended,
      reactRefresh.configs.vite,
    ],
    languageOptions: { globals: globals.browser },
  },
  ...storybook.configs["flat/recommended"],
  ...restrictions,
  routeRestrictions,
  {
    files: ["src/**/*.{ts,tsx}"],
    plugins: { boundaries, "import-x": importX, local },
    settings: {
      ...importX.flatConfigs.typescript.settings,
      "import/resolver": { typescript: { project: "./tsconfig.json" } },
      "import-x/resolver-next": [
        createTypeScriptImportResolver({ project: "./tsconfig.json" }),
      ],
      "boundaries/files": [
        {
          category: "x-slot",
          pattern: "src/entities/*/@x/*.ts",
          capture: ["provider", "consumer"],
        },
      ],
      "boundaries/elements": [
        { type: "app", pattern: "src/app" },
        ...SLICED.map((layer) => ({
          type: layer,
          pattern: `src/${layer}/*`,
          capture: ["slice"],
        })),
        { type: "shared", pattern: "src/shared/*", capture: ["segment"] },
      ],
    },
    rules: {
      "boundaries/dependencies": [
        "error",
        {
          // 막음이 기본이다. 허용 정책에 없는 레이어 사이 import 는 모두 막힌다(src/routes 처럼 레이어 밖 파일 · 바깥 패키지는 보지 않는다)
          default: "disallow",
          message:
            "{{ from.element.type }} 는 {{ to.element.type }} 를 import 하지 않는다 — 위 레이어가 아래 레이어만 쓴다(app → pages → widgets → features → entities → shared). 아래가 위를 알면 위를 고칠 때 아래가 같이 깨진다",
          policies: [
            ...LAYERS.map((layer, i) => ({
              from: { element: { type: layer } },
              allow: { to: { element: { types: LAYERS.slice(i + 1) } } },
            })),
            {
              from: { element: { type: "shared" } },
              allow: { to: { element: { type: "shared" } } },
            },
            {
              from: { element: { types: SLICED } },
              disallow: {
                to: {
                  element: {
                    type: "{{ from.element.types.[0] }}",
                    captured: { slice: "!{{ from.element.captured.slice }}" },
                  },
                },
              },
              message:
                "같은 레이어의 다른 슬라이스({{ to.element.captured.slice }})를 import 하지 말고 공용 부분을 아래 레이어로 내린다 — 슬라이스끼리 엮이면 하나를 고칠 때 옆 슬라이스가 같이 깨진다. entities 는 @/entities/<provider>/@x/<consumer> 슬롯으로만",
            },
            {
              from: { element: { type: "entities" } },
              allow: {
                to: {
                  file: {
                    categories: "x-slot",
                    captured: {
                      consumer: "{{ from.element.captured.slice }}",
                    },
                  },
                },
              },
            },
          ],
        },
      ],
      "import-x/no-cycle": "error",
      // boundaries 는 경로 해석에 실패한 import 를 조용히 통과시킨다. 해석 실패를 여기서 에러로 드러낸다
      "import-x/no-unresolved": "error",
      "@typescript-eslint/no-explicit-any": "error",
      "local/no-comments": "error",
      "local/hooks-order": "error",
      "local/no-mutation-in-set-state": "error",
      "local/relative-import": "error",
      "local/component-folder": "error",
      "local/colocated-test": "error",
    },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    ignores: TEST_FILES,
    rules: {
      "no-console": ["error", { allow: ["warn", "error"] }],
      "no-restricted-syntax": restrictedSyntax(syntax.noExportDefault),
    },
  },
  {
    // 호출 자리는 "이름 있는 함수 하나 부르기"만. 여러 줄 로직은 핸들러로 뺀다(harness rules react-named-handler)
    files: ["src/**/*.tsx"],
    ignores: TEST_FILES,
    rules: {
      "no-restricted-syntax": restrictedSyntax(
        syntax.noExportDefault,
        syntax.noMultilineJsxArrow,
      ),
      "local/one-exported-component": "error",
    },
  },
  {
    // 훅 자리는 슬라이스 model/ 하나(harness rules hook-in-model)
    files: ["src/**/{ui,api,lib,config}/**/*.ts"],
    ignores: TEST_FILES,
    rules: {
      "no-restricted-syntax": restrictedSyntax(
        syntax.noExportDefault,
        syntax.noHookOutsideModel,
      ),
    },
  },
  {
    files: ["src/**/{ui,api,lib,config}/**/*.tsx"],
    ignores: TEST_FILES,
    rules: {
      "no-restricted-syntax": restrictedSyntax(
        syntax.noExportDefault,
        syntax.noMultilineJsxArrow,
        syntax.noHookOutsideModel,
      ),
    },
  },
  {
    // import.meta.env 를 읽는 곳은 값 검사 파일 하나(harness rules fsd-env-one-place)
    files: ["src/shared/config/env.ts"],
    rules: {
      "no-restricted-syntax": restrictedSyntaxWithoutEnv(
        syntax.noExportDefault,
        syntax.noHookOutsideModel,
      ),
    },
  },
  {
    files: ["src/app/main.tsx"],
    rules: {
      "no-restricted-syntax": restrictedSyntaxWithoutEnv(
        syntax.noImportMetaEnvExceptDev,
        syntax.noExportDefault,
        syntax.noMultilineJsxArrow,
      ),
    },
  },
  {
    files: ["src/**/*.msw.*"],
    rules: { "no-restricted-syntax": restrictedSyntax(syntax.noExportDefault) },
  },
  {
    // 테스트 세 층(harness rules test-name-layers). local 규칙 셋은 E2E 스펙도 본다
    files: ["**/*.{test,spec}.{ts,tsx}"],
    plugins: { local },
    rules: {
      "no-restricted-syntax": ["error", syntax.noGivenWhenThenPrefix],
      "local/test-condition-in-context": "error",
      "local/test-describe-target": "error",
      "local/test-it-only": "error",
    },
  },
  {
    files: ["src/**/*.test.*"],
    ...testingLibrary.configs["flat/react"],
  },
  {
    // 세 층 블록이 덮은 목록을 src 테스트에서 전체로 되돌린다
    files: ["src/**/*.test.*", "src/**/*.spec.{ts,tsx}"],
    rules: {
      "no-restricted-syntax": restrictedSyntax(
        syntax.noExportDefault,
        syntax.noGivenWhenThenPrefix,
      ),
    },
  },
  {
    // 스토리는 Storybook CSF 가 default export(meta)를 요구해서 export default 만 허용한다
    files: ["src/**/*.stories.*"],
    rules: { "no-restricted-syntax": restrictedSyntax() },
  },
  {
    // 폴더 · 파일 이름은 kebab-case — 대소문자만 다른 이름이 생기면 대소문자를 안 가리는 파일 시스템에서 git 이 꼬인다
    // 라우트 파일(src/routes)은 TanStack Router 이름 규칙(__root.tsx · $ 파라미터 · _ 접두)을 따른다
    files: ["src/**/*.{ts,tsx}", "e2e/**/*.ts"],
    ignores: ["src/routes/**"],
    plugins: { "check-file": checkFile },
    rules: {
      "check-file/filename-naming-convention": [
        "error",
        { "**/*.{ts,tsx}": "KEBAB_CASE" },
        {
          ignoreMiddleExtensions: true,
          errorMessage:
            "파일 이름 {{ target }} 을 kebab-case 로 쓴다 — 대소문자만 다른 이름이 생기면 대소문자를 안 가리는 파일 시스템에서 git 이 꼬인다",
        },
      ],
      "check-file/folder-naming-convention": [
        "error",
        { "src/**/": "KEBAB_CASE", "e2e/**/": "KEBAB_CASE" },
        {
          ignoreWords: ["@x"],
          errorMessage:
            "폴더 이름 {{ target }} 을 kebab-case 로 쓴다(entities 의 @x 슬롯만 예외) — 대소문자만 다른 이름이 생기면 대소문자를 안 가리는 파일 시스템에서 git 이 꼬인다",
        },
      ],
    },
  },
  {
    // E2E 스펙 · POM · fixture
    files: ["e2e/**/*.ts"],
    rules: {
      "no-restricted-syntax": [
        "error",
        syntax.noGivenWhenThenPrefix,
        syntax.noPageRouteGlob,
      ],
    },
  },
  {
    files: ["e2e/specs/**/*.ts"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "@playwright/test",
              message:
                "스펙은 @playwright/test 대신 e2e/fixtures 에서 describe · context · it · expect 를 받는다 — fixture 를 거쳐야 Page Object 가 주입된다",
            },
          ],
        },
      ],
    },
  },
  {
    // 접근성 권장 규칙(jsx-a11y recommended)
    files: ["src/**/*.tsx"],
    ...jsxA11y.flatConfigs.recommended,
  },
  {
    // 300줄(빈 줄·주석 제외) 넘으면 경고만 — 섹션·훅·model 계산을 뺄 신호다(harness rules react-300-lines)
    files: ["src/**/*.{ts,tsx}"],
    ignores: MAX_LINES_IGNORES,
    rules: {
      "max-lines": [
        "warn",
        { max: 300, skipBlankLines: true, skipComments: true },
      ],
    },
  },
]);
