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
const modelToUiRule = {
  regex: "^(\\.\\./)+ui(/|$)",
  message:
    "model 에서 ui 를 import 하지 말고 필요한 타입·계산을 model 로 옮긴다 — model 은 화면 없이 테스트하는 층이라 ui 를 알면 순수 계산이 화면에 묶인다",
};

// no-restricted-imports 는 뒤 설정이 앞 설정을 덮어쓰므로(병합 안 됨) 레이어×(본문|model|테스트) 조합마다 한 블록씩 만든다
const restrictions = LAYERS.flatMap((layer) => {
  const upper = LAYERS.indexOf(layer) > 0 ? [layerRule(layer)] : [];
  const body = [...upper, fixtureRule, publicApiRule(layer), generatedRule];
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
    },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    plugins: { boundaries, "import-x": importX, local },
    settings: {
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
      "local/relative-import": "error",
      "local/component-folder": "error",
      "local/colocated-test": "error",
    },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    ignores: TEST_FILES,
    rules: {
      "no-restricted-syntax": [
        "error",
        noExportDefault,
        noExportAll,
        noProcessEnv,
      ],
    },
  },
  {
    // 환경 값을 읽는 단 한 곳
    files: ["src/shared/config/env.ts"],
    rules: { "no-restricted-syntax": ["error", noExportDefault, noExportAll] },
  },
  {
    files: ["src/**/*.tsx"],
    ignores: TEST_FILES,
    rules: { "local/one-exported-component": "error" },
  },
  {
    files: TEST_FILES.map((t) => `src/${t}`),
    rules: { "no-restricted-syntax": ["error", noExportAll, noProcessEnv] },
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
        {
          selector:
            "CallExpression:matches([callee.name=/^(describe|it|test)$/], [callee.object.name=/^(describe|it|test)$/]) > Literal.arguments:first-child[value=/^(Given|When|Then):/]",
          message:
            "테스트 이름에 Given: · When: · Then: 접두를 붙이지 말고 문장으로 쓴다 — describe · it 계층이 이미 전제 · 결과를 나눈다",
        },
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
    files: ["e2e/specs/**/*.ts"],
    rules: {
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "@playwright/test",
              message:
                "스펙은 @playwright/test 대신 e2e/fixtures 에서 test · expect 를 받는다 — fixture 를 거쳐야 Page Object 가 주입되고 스텁 누락 검사가 돈다",
            },
          ],
        },
      ],
    },
  },
]);

export default eslintConfig;
