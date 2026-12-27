// @vitest-environment node
import { ESLint } from "eslint";
import path from "node:path";
import { describe, expect, it } from "vitest";

// eslint.config.mjs 가 막을 것만 막는지, 실제 설정으로 일부러 위반한 가상 파일을 lint 해 본다
const eslint = new ESLint({ cwd: path.join(import.meta.dirname, "..") });

const errorsOf = async (code, filePath) => {
  const [result] = await eslint.lintText(code, { filePath });
  return result.messages.map((m) => m.ruleId);
};

describe("FSD 린트(레이어 _app · _pages)", () => {
  it("아래 레이어가 위 레이어를 import 하면 막힌다", async () => {
    expect(
      await errorsOf(
        'import { HomePage } from "@/_pages/home";\nexport const a = HomePage;\n',
        "src/entities/article/model/x.ts",
      ),
    ).toEqual(
      expect.arrayContaining([
        "no-restricted-imports",
        "boundaries/dependencies",
      ]),
    );
  });

  it("위 레이어가 아래 레이어 public API 를 import 하는 건 통과한다", async () => {
    expect(
      await errorsOf(
        'import { statusLabel } from "@/entities/article";\nexport const a = statusLabel;\n',
        "src/_pages/home/model/x.ts",
      ),
    ).toEqual([]);
  });

  it("슬라이스 안쪽 파일을 import 하면 막힌다", async () => {
    expect(
      await errorsOf(
        'import { statusLabel } from "@/entities/article/model/status";\nexport const a = statusLabel;\n',
        "src/_pages/home/model/x.ts",
      ),
    ).toContain("no-restricted-imports");
  });

  it("서버 전용 public API(index.server)는 통과한다", async () => {
    expect(
      await errorsOf(
        'import { getArticles } from "@/entities/article/index.server";\nexport const a = getArticles;\n',
        "src/_pages/home/model/x.ts",
      ),
    ).toEqual([]);
  });

  it("같은 레이어의 다른 슬라이스를 import 하면 막힌다", async () => {
    expect(
      await errorsOf(
        'import { statusLabel } from "@/entities/article";\nexport const a = statusLabel;\n',
        "src/entities/user/model/x.ts",
      ),
    ).toContain("boundaries/dependencies");
  });

  it("상대 경로로 슬라이스 밖을 import 하면 막힌다", async () => {
    expect(
      await errorsOf(
        'import { cn } from "../../../shared/lib";\nexport const a = cn;\n',
        "src/entities/article/model/x.ts",
      ),
    ).toContain("local/relative-import");
  });

  it("컴포넌트 폴더에 정해진 종류 밖의 파일을 두면 막힌다", async () => {
    expect(
      await errorsOf(
        "export const a = 1;\n",
        "src/entities/article/ui/status-badge/helper.ts",
      ),
    ).toContain("local/component-folder");
  });

  it("짝 구현 파일이 없는 테스트 파일은 막힌다", async () => {
    expect(
      await errorsOf(
        'import { it } from "vitest";\nit("x", () => {});\n',
        "src/entities/article/model/nothing.test.ts",
      ),
    ).toContain("local/colocated-test");
  });

  it("파일 하나에 export 컴포넌트가 둘이면 막힌다", async () => {
    expect(
      await errorsOf(
        "export const A = () => <p />;\nexport const B = () => <p />;\n",
        "src/shared/ui/two.tsx",
      ),
    ).toContain("local/one-exported-component");
  });

  it("src 안의 export default 는 막히고, 루트 app/ 라우트 파일은 통과한다", async () => {
    expect(
      await errorsOf("export default 1;\n", "src/shared/lib/x.ts"),
    ).toContain("no-restricted-syntax");
    expect(
      await errorsOf(
        'export { HomePage as default } from "@/_pages/home";\n',
        "app/page.tsx",
      ),
    ).toEqual([]);
  });

  it("폴더 이름 _pages 는 통과하고, kebab-case 가 아닌 폴더는 막힌다", async () => {
    expect(
      await errorsOf("export const a = 1;\n", "src/_pages/home/model/a.ts"),
    ).toEqual([]);
    expect(
      await errorsOf("export const a = 1;\n", "src/_pages/HomeX/model/a.ts"),
    ).toContain("check-file/folder-naming-convention");
  });

  it("env.ts 밖에서 process.env 를 읽으면 막힌다", async () => {
    expect(
      await errorsOf(
        "export const a = process.env.API_BASE_URL;\n",
        "src/shared/lib/x.ts",
      ),
    ).toContain("no-restricted-syntax");
  });
});

describe("루트 app/ 라우트 파일", () => {
  it("슬라이스 안쪽 파일을 import 하면 막힌다", async () => {
    expect(
      await errorsOf(
        'export { statusLabel as default } from "@/entities/article/model/status";\n',
        "app/probe/page.tsx",
      ),
    ).toContain("no-restricted-imports");
  });

  it("process.env 를 읽으면 막힌다", async () => {
    expect(
      await errorsOf(
        "export const a = process.env.SECRET_KEY;\n",
        "app/probe/x.ts",
      ),
    ).toContain("no-restricted-syntax");
  });
});

describe("디버그 출력(no-console)", () => {
  it("console.log 는 막힌다", async () => {
    expect(
      await errorsOf(
        'export const a = () => console.log("x");\n',
        "src/shared/lib/x.ts",
      ),
    ).toContain("no-console");
  });

  it("console.error 와 console.warn 은 통과한다", async () => {
    expect(
      await errorsOf(
        'export const a = () => console.error("x");\nexport const b = () => console.warn("x");\n',
        "src/shared/lib/x.ts",
      ),
    ).toEqual([]);
  });

  it("app/ 아래 파일의 console.log 도 막힌다", async () => {
    expect(
      await errorsOf(
        'export const a = () => console.log("x");\n',
        "app/probe/x.ts",
      ),
    ).toContain("no-console");
  });
});

describe("접근성(jsx-a11y recommended)", () => {
  it("eslint-config-next 가 켜지 않던 규칙도 에러로 잡는다", async () => {
    expect(
      await errorsOf(
        "export const A = () => <div onClick={() => {}} />;\n",
        "src/shared/ui/a.tsx",
      ),
    ).toEqual(
      expect.arrayContaining([
        "jsx-a11y/click-events-have-key-events",
        "jsx-a11y/no-static-element-interactions",
      ]),
    );
  });

  it("next/image 의 Image 도 alt 를 본다", async () => {
    expect(
      await errorsOf(
        'import Image from "next/image";\nexport const A = () => <Image src="/a.png" width={1} height={1} />;\n',
        "src/shared/ui/a.tsx",
      ),
    ).toContain("jsx-a11y/alt-text");
  });
});
