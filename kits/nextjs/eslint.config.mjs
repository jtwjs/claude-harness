import boundaries from "eslint-plugin-boundaries";
import checkFile from "eslint-plugin-check-file";
import { createTypeScriptImportResolver } from "eslint-import-resolver-typescript";
import { importX } from "eslint-plugin-import-x";
import jsxA11y from "eslint-plugin-jsx-a11y";
import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

import { local } from "./eslint-rules/index.mjs";

// FSD 레이어(src/). Next 라우트 폴더 app/ 은 루트에 있고 FSD 밖이다. 레이어 이름 _app · _pages 는 Next 폴더와 겹치지 않게 바꾼 것
// 위가 아래를 import 한다 — 아래가 위를 import 하면 lint 에러.
const LAYERS = ["_app", "_pages", "widgets", "features", "entities", "shared"];
// 슬라이스가 있는 레이어. 같은 레이어의 다른 슬라이스는 import 하지 않는다(entities 는 @x 슬롯만 예외)
const SLICED = ["_pages", "widgets", "features", "entities"];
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
// @x 슬롯 예외는 entities 안에서만. 다른 레이어가 @x 경로로 들어오면 깊은 import 로 막힌다.
// index.server.ts 는 서버 전용 모듈(server-only)의 public API 다 — index.ts 에 섞으면 클라이언트 컴포넌트가 슬라이스를 import 할 때 서버 코드가 번진다
const publicApiRule = (layer) => ({
  group: [
    ...SLICED.map((sliced) => `@/${sliced}/*/**`),
    ...SLICED.map((sliced) => `!@/${sliced}/*/index.server`),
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
  const upper = LAYERS.indexOf(layer) > 0 ? [layerRule(layer)] : [];
  const body = [...upper, fixtureRule, publicApiRule(layer), generatedRule];
  const uiFiles = {
    entities: "src/entities/*/ui/**/*.{ts,tsx}",
    shared: "src/shared/ui/**/*.{ts,tsx}",
  }[layer];
  return [
    {
      files: [`src/${layer}/**/*.{ts,tsx}`],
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

const noExportDefault = {
  selector: "ExportDefaultDeclaration",
  message:
    "export default 대신 이름 있는 export 를 쓴다 — 이름이 하나로 고정돼 검색 · 리팩터링이 쉽다. Next 가 default export 를 요구하는 라우트 파일은 루트 app/ 에서 _pages 를 다시 내보낸다",
};
const noExportAll = {
  selector: "ExportAllDeclaration",
  message:
    "export * 대신 공개할 이름을 하나씩 다시 내보낸다 — export * 면 안쪽 파일에 export 를 더하는 순간 저절로 공개된다",
};

const noProcessEnv = {
  selector: "MemberExpression[object.name='process'][property.name='env']",
  message:
    "process.env 를 직접 읽지 말고 @/shared/config/env 의 env 를 쓴다 — 한 곳(server-only)에서 zod 로 검사해야 값이 빠졌을 때 첫 화면 전에 실패하고 비밀값이 클라이언트로 번지지 않는다",
};

const callbackLastInProps = {
  selector:
    ":matches(VariableDeclarator[id.name=/^([A-Z]|use[A-Z])/] > ArrowFunctionExpression, VariableDeclarator[id.name=/^[A-Z]/] > CallExpression > ArrowFunctionExpression) > ObjectPattern > Property[key.name=/^on[A-Z]/] ~ Property[key.name!=/^on[A-Z]/]",
  message:
    "컴포넌트 · 훅 파라미터에서 on* 콜백을 중간에 두지 말고 구조 분해 맨 뒤로 모은다 — 값과 이벤트가 섞이지 않아 props 를 한눈에 읽는다",
};
const callbackLastInInterface = {
  selector:
    "TSInterfaceDeclaration[id.name=/(Props|Options)$/] > TSInterfaceBody > TSPropertySignature[key.name=/^on[A-Z]/] ~ TSPropertySignature[key.name!=/^on[A-Z]/]",
  message:
    "Props · Options interface 에서 on* 콜백 필드를 중간에 두지 말고 맨 뒤로 모은다 — 값과 이벤트가 섞이지 않아 규격을 한눈에 읽는다",
};
const noFunctionDeclaration = {
  selector: "FunctionDeclaration",
  message:
    "function 선언 대신 const 화살표 함수를 쓴다 — 함수 모양이 하나면 호이스팅 · this 바인딩 차이를 신경 쓸 일이 없다",
};
const noFunctionExpression = {
  selector:
    "FunctionExpression:not(MethodDefinition > FunctionExpression):not(Property[method=true] > FunctionExpression):not(Property[kind=/^(get|set)$/] > FunctionExpression)",
  message:
    "function 표현식 대신 화살표 함수를 쓴다 — 함수 모양이 하나면 this 바인딩 차이를 신경 쓸 일이 없다",
};
const noLifecycleHook = {
  selector:
    ":matches(VariableDeclarator, FunctionDeclaration) > Identifier.id[name=/^(useMount|useUnmount|useUpdateEffect|useEffectOnce)$/]",
  message:
    "useMount · useUnmount · useUpdateEffect · useEffectOnce 같은 생명주기 훅을 만들지 않는다 — effect 의존성을 숨긴다. 무엇과 맞추는지 이름 붙인 훅(useChatRoom)이나 useEffect 를 그대로 쓴다",
};
const noHookOutsideModel = {
  selector:
    ":matches(VariableDeclarator, FunctionDeclaration) > Identifier.id[name=/^use[A-Z]/]",
  message:
    "훅(use*)을 ui · api · lib · config 에 두지 말고 그 슬라이스의 model/ 에 둔다(범용 훅은 shared/model) — 훅 자리가 하나라야 찾기 쉽고 테스트 대상을 자리로 정한다",
};
const noMultilineJsxArrow = {
  selector:
    "JSXAttribute > JSXExpressionContainer > ArrowFunctionExpression > BlockStatement",
  message:
    "JSX 속성에 여러 줄 화살표를 쓰지 않는다 — 이름 있는 핸들러로 뺀다(한 줄 위임 () => f(id) 은 허용)",
};
const noGivenWhenThenPrefix = {
  selector:
    "CallExpression:matches([callee.name=/^(describe|context|it|test)$/], [callee.object.name=/^(describe|context|it|test)$/]) > Literal.arguments:first-child[value=/^(Given|When|Then):/]",
  message:
    "테스트 이름에 Given: · When: · Then: 접두를 붙이지 말고 문장으로 쓴다 — describe · context · it 계층이 이미 뜻을 나눈다",
};

// no-restricted-syntax 도 뒤 설정이 앞 설정을 덮어쓰므로 파일 종류마다 전체 목록을 만든다
const COMMON_SYNTAX = [
  callbackLastInProps,
  callbackLastInInterface,
  noFunctionDeclaration,
  noFunctionExpression,
  noExportAll,
  noLifecycleHook,
];
const restrictedSyntaxWithEnv = (...extra) => [
  "error",
  ...COMMON_SYNTAX,
  ...extra,
];
const restrictedSyntax = (...extra) =>
  restrictedSyntaxWithEnv(noProcessEnv, ...extra);

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  // Override default ignores of eslint-config-next.
  globalIgnores([
    // Default ignores of eslint-config-next:
    ".next/**",
    "out/**",
    "build/**",
    "next-env.d.ts",
  ]),
  {
    // 접근성 권장 규칙(jsx-a11y recommended). 플러그인은 eslint-config-next 가 이미 등록했고, 규칙 6개만 warn 으로 켠다 — 나머지를 더한다
    files: ["**/*.{jsx,tsx}"],
    rules: {
      ...jsxA11y.flatConfigs.recommended.rules,
      // next/image 의 Image 도 alt 를 본다(eslint-config-next 설정을 잇는다)
      "jsx-a11y/alt-text": ["error", { elements: ["img"], img: ["Image"] }],
    },
  },
  ...restrictions,
  {
    // 루트 app/ 라우트 파일도 FSD 레이어를 public API 로만 쓰고, process.env 를 직접 읽지 않는다
    files: ["app/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-imports": [
        "error",
        { patterns: [fixtureRule, publicApiRule("app"), generatedRule] },
      ],
      "no-restricted-syntax": ["error", noProcessEnv],
      "no-console": ["error", { allow: ["warn", "error"] }],
    },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    plugins: { boundaries, "import-x": importX, local },
    settings: {
      ...importX.flatConfigs.typescript.settings,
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
        { type: "_app", pattern: "src/_app" },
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
          // 막음이 기본이다. 허용 정책에 없는 레이어 사이 import 는 모두 막힌다(루트 app/ 같은 레이어 밖 파일 · 바깥 패키지는 보지 않는다)
          default: "disallow",
          message:
            "{{ from.element.type }} 는 {{ to.element.type }} 를 import 하지 않는다 — 위 레이어가 아래 레이어만 쓴다(_app → _pages → widgets → features → entities → shared). 아래가 위를 알면 위를 고칠 때 아래가 같이 깨진다",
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
      "no-restricted-syntax": restrictedSyntax(noExportDefault),
    },
  },
  {
    // 호출 자리는 "이름 있는 함수 하나 부르기"만. 여러 줄 로직은 핸들러로 뺀다(harness rules react-named-handler)
    files: ["src/**/*.tsx"],
    ignores: TEST_FILES,
    rules: {
      "no-restricted-syntax": restrictedSyntax(
        noExportDefault,
        noMultilineJsxArrow,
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
        noExportDefault,
        noHookOutsideModel,
      ),
    },
  },
  {
    files: ["src/**/{ui,api,lib,config}/**/*.tsx"],
    ignores: TEST_FILES,
    rules: {
      "no-restricted-syntax": restrictedSyntax(
        noExportDefault,
        noMultilineJsxArrow,
        noHookOutsideModel,
      ),
    },
  },
  {
    // 환경 값을 읽는 단 한 곳(harness rules fsd-env-one-place)
    files: ["src/shared/config/env.ts"],
    rules: {
      "no-restricted-syntax": restrictedSyntaxWithEnv(
        noExportDefault,
        noHookOutsideModel,
      ),
    },
  },
  {
    files: ["src/**/*.stories.*", "src/**/*.msw.*"],
    rules: { "no-restricted-syntax": restrictedSyntax() },
  },
  {
    // 테스트 세 층(harness rules test-name-layers). local 규칙 셋은 E2E 스펙도 본다
    files: ["**/*.{test,spec}.{ts,tsx}"],
    plugins: { local },
    rules: {
      "no-restricted-syntax": ["error", noGivenWhenThenPrefix],
      "local/test-condition-in-context": "error",
      "local/test-describe-target": "error",
      "local/test-it-only": "error",
    },
  },
  {
    // 세 층 블록이 덮은 목록을 src · app 테스트에서 전체로 되돌린다
    files: ["src/**/*.test.*", "src/**/*.spec.{ts,tsx}"],
    rules: { "no-restricted-syntax": restrictedSyntax(noGivenWhenThenPrefix) },
  },
  {
    files: ["app/**/*.{test,spec}.{ts,tsx}"],
    rules: {
      "no-restricted-syntax": ["error", noProcessEnv, noGivenWhenThenPrefix],
    },
  },
  {
    // 폴더 · 파일 이름은 kebab-case — 대소문자만 다른 이름이 생기면 대소문자를 안 가리는 파일 시스템에서 git 이 꼬인다.
    // 루트 app/ 은 Next 파일 규칙([id] · (group) · _private)을 따르므로 보지 않는다
    files: ["src/**/*.{ts,tsx}", "e2e/**/*.ts"],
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
          ignoreWords: ["@x", "_app", "_pages"],
          errorMessage:
            "폴더 이름 {{ target }} 을 kebab-case 로 쓴다(entities 의 @x 슬롯 · 레이어 _app · _pages 만 예외) — 대소문자만 다른 이름이 생기면 대소문자를 안 가리는 파일 시스템에서 git 이 꼬인다",
        },
      ],
    },
  },
  {
    // E2E 스펙 · POM · fixture (기준: react-vite kit 의 같은 블록)
    files: ["e2e/**/*.ts"],
    rules: {
      "no-restricted-syntax": [
        "error",
        noGivenWhenThenPrefix,
        {
          selector:
            "CallExpression[callee.type='MemberExpression'][callee.property.name='route'] > :matches(Literal:not([regex]), TemplateLiteral).arguments:first-child",
          message:
            'page.route 에 URL glob 문자열을 넘기지 말고 (url) => url.pathname.startsWith("/api/") 처럼 경로로 거른다 — glob 은 개발 서버가 내려주는 소스 모듈 경로까지 잡아 오류 없이 빈 화면만 뜰 수 있다. 서버 컴포넌트의 fetch 는 page.route 로 못 가로채니 e2e/setup/stub-api.ts 에 더한다',
        },
      ],
    },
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
                "스펙은 @playwright/test 대신 e2e/fixtures 에서 describe · context · it · expect 를 받는다 — fixture 를 거쳐야 Page Object 가 주입되고 스텁 누락 검사가 돈다",
            },
          ],
        },
      ],
    },
  },
]);

export default eslintConfig;
