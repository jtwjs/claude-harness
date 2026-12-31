import { Linter } from "eslint";
import path from "node:path";
import tseslint from "typescript-eslint";
import { describe, expect, it } from "vitest";

import {
  testConditionInContext,
  testDescribeTarget,
  testItOnly,
} from "./test-layers.js";

const context = describe;

const CWD = path.resolve("/repo");
const ID = {
  it: "local/test-it-only",
  target: "local/test-describe-target",
  condition: "local/test-condition-in-context",
};

const messagesOf = (
  code,
  { file = "src/shared/lib/a.test.ts", options = [] } = {},
) =>
  new Linter({ cwd: CWD }).verify(
    code,
    [
      {
        files: ["**/*.ts", "**/*.tsx"],
        languageOptions: { parser: tseslint.parser },
        plugins: {
          local: {
            rules: {
              "test-it-only": testItOnly,
              "test-describe-target": testDescribeTarget,
              "test-condition-in-context": testConditionInContext,
            },
          },
        },
        rules: {
          [ID.it]: ["error", ...options],
          [ID.target]: ["error", ...options],
          [ID.condition]: ["error", ...options],
        },
      },
    ],
    { filename: path.join(CWD, file) },
  );
const rulesOf = (code, opts) => messagesOf(code, opts).map((m) => m.ruleId);

const VITEST =
  'import { describe, it, test } from "vitest";\nimport { context } from "@/shared/test/bdd";\n';
const inDescribe = (body) => `${VITEST}describe("목록", () => { ${body} });`;
const itNamed = (name) => inDescribe(`it("${name}", () => {});`);

describe("local/test-condition-in-context", () => {
  context("context 밖의 it 이름에 상황이 섞인 경우", () => {
    it.each([
      "기록이 없으면 안내를 보인다",
      "목록에 들어가면 이름을 낸다",
      "기록이 있을 때만 낸다",
      "실패한 경우에는 다시 부른다",
      "화면이 없으면 안내를 낸다",
      "부를 때마다 세고 없으면 0을 낸다",
      "성공인데 본문이 없으면(204) 에러를 던진다",
    ])("막는다: %s", (name) => {
      expect(rulesOf(itNamed(name))).toEqual([ID.condition]);
    });

    it("템플릿 글자는 아는 부분만 보고 막는다", () => {
      expect(
        rulesOf(inDescribe("it(`${name}이 없으면 404로 답한다`, () => {});")),
      ).toEqual([ID.condition]);
    });

    it("겹친 describe 는 상황 층으로 세지 않는다", () => {
      expect(
        rulesOf(
          inDescribe(
            'describe("표", () => { it("없으면 안내를 낸다", () => {}); });',
          ),
        ),
      ).toEqual([ID.condition]);
    });

    it("it.skip 과 이름을 바꿔 가져온 it 도 막는다", () => {
      expect(
        rulesOf(
          'import { describe, it as check } from "vitest";\ndescribe("목록", () => { check.skip("없으면 안내를 낸다", () => {}); });',
        ),
      ).toEqual([ID.condition]);
    });

    it("spec 파일과 가져오지 않은 전역 it 도 막는다", () => {
      expect(
        rulesOf(
          'describe("GET /articles", () => { it("없으면 404로 답한다", () => {}); });',
          { file: "src/articles.spec.ts" },
        ),
      ).toEqual([ID.condition]);
    });

    it("오류 글이 context 로 빼는 법을 말한다", () => {
      expect(messagesOf(itNamed("없으면 안내를 낸다"))[0].message).toContain(
        "상황을 context로 빼고 it에는 결과만 남긴다",
      );
    });
  });

  context("이름에 상황이 없는 경우", () => {
    it.each([
      "프로젝트마다 이름을 낸다",
      "폴더의 경로를 싣지 않는다",
      "화면 이름을 낸다",
      "장면 셋을 낸다",
      "측면 길이를 낸다",
      "부를 때마다 하나씩 센다",
      "행동의 때를 낸다",
      "비밀값을 실으면 안 된다",
      "모든 경우를 다룬다",
      "올 때까지 기다린다",
      "읽으면서 센다",
    ])("통과한다: %s", (name) => {
      expect(rulesOf(itNamed(name))).toEqual([]);
    });
  });

  context("it 이 context 안에 있는 경우", () => {
    it.each([
      'context("열린 경우", () => { it("다시 누르면 닫는다", () => {}); });',
      'context.each([1])("%s개인 경우", () => { it("누르면 닫는다", () => {}); });',
      'context("열린 경우", () => { describe("단추", () => { it("누르면 닫는다", () => {}); }); });',
    ])("통과한다: %s", (body) => {
      expect(rulesOf(inDescribe(body))).toEqual([]);
    });

    it("describe 를 context 로 바꿔 가져와도 상황 층으로 센다", () => {
      expect(
        rulesOf(
          'import { describe, describe as context, it } from "vitest";\ndescribe("목록", () => { context("열린 경우", () => { it("누르면 닫는다", () => {}); }); });',
        ),
      ).toEqual([]);
    });
  });

  context("it.each 로 쓴 표인 경우", () => {
    it("이름에 상황이 있어도 통과한다", () => {
      expect(
        rulesOf(inDescribe('it.each([[1, 2]])("%s이면 %s를 낸다", () => {});')),
      ).toEqual([]);
      expect(
        rulesOf(inDescribe('it.each`a\n${1}`("$a이면 낸다", () => {});')),
      ).toEqual([]);
    });
  });
});

describe("local/test-it-only", () => {
  context("test 로 쓴 경우", () => {
    it.each([
      'test("이름을 낸다", () => {});',
      'test.each([1])("%s를 낸다", () => {});',
      'test.skip("이름을 낸다", () => {});',
    ])("막는다: %s", (body) => {
      expect(rulesOf(inDescribe(body))).toEqual([ID.it]);
    });

    it("다른 이름으로 가져와도 막는다", () => {
      expect(
        rulesOf(
          'import { test as check } from "bun:test";\ncheck("이름을 낸다", () => {});',
        ),
      ).toEqual([ID.it]);
    });

    it("test 를 it 이라는 이름으로 가져와도 막는다", () => {
      expect(
        rulesOf(
          'import { test as it } from "vitest";\nit("이름을 낸다", () => {});',
        ),
      ).toEqual([ID.it]);
    });
  });

  context("e2e 폴더 밖에서 fixture 를 거친 스펙인 경우", () => {
    it("막고, 오류 글이 옵션에 폴더를 더하는 법을 말한다", () => {
      const [message] = messagesOf(
        'import { test } from "../fixtures";\ntest("목록을 연다", () => {});',
        { file: "browser/specs/a.spec.ts" },
      );
      expect(message.ruleId).toBe(ID.it);
      expect(message.message).toContain("e2eFolders");
    });
  });
});

describe("local/test-describe-target", () => {
  context("describe 이름이 상황으로 끝나는 경우", () => {
    it.each(["기록이 없는 경우", "목록이 비었을 때", "저장할 때"])(
      "막는다: %s",
      (name) => {
        expect(rulesOf(`${VITEST}describe("${name}", () => {});`)).toEqual([
          ID.target,
        ]);
      },
    );
  });

  context("describe 이름이 대상을 말하는 경우", () => {
    it.each(['"로그인한 사용자"', '"행동의 때"', "name"])(
      "통과한다: %s",
      (name) => {
        expect(rulesOf(`${VITEST}describe(${name}, () => {});`)).toEqual([]);
      },
    );
  });
});

describe("E2E 예외", () => {
  const BODY =
    'describe("없는 경우", () => { it("없으면 낸다", () => {}); test("연다", () => {}); });';
  const ALL = [ID.target, ID.condition, ID.it];

  context("E2E 파일인 경우", () => {
    it("@playwright/test 를 가져오면 세 규칙이 모두 보지 않는다", () => {
      expect(
        rulesOf(`import { test } from "@playwright/test";\n${BODY}`),
      ).toEqual([]);
    });

    it("e2e 폴더의 파일은 세 규칙이 모두 보지 않는다", () => {
      expect(
        rulesOf(`import { test } from "../fixtures";\n${BODY}`, {
          file: "apps/web/e2e/specs/a.spec.ts",
        }),
      ).toEqual([]);
    });

    it("옵션에 더한 폴더도 보지 않는다", () => {
      expect(
        rulesOf(BODY, {
          file: "browser/a.spec.ts",
          options: [{ e2eFolders: ["browser"] }],
        }),
      ).toEqual([]);
    });
  });

  context("E2E 와 이름만 비슷한 경우", () => {
    it.each([
      ["src/e2e-report/a.test.ts", ""],
      ["src/a.test.ts", 'import { mount } from "@playwright/test-utils";\n'],
    ])("그대로 막는다: %s", (file, head) => {
      expect(rulesOf(head + BODY, { file })).toEqual(ALL);
    });
  });
});
