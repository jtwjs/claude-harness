import { ESLint } from "eslint";
import path from "node:path";
import { describe, expect, it } from "vitest";

// eslint.config.js 의 셀렉터 · import 패턴이 막을 것만 막는지, 실제 설정으로 가상 파일을 lint 해 본다(리뷰 회귀 픽스처)
const eslint = new ESLint({
  cwd: path.join(import.meta.dirname, ".."),
});

const errorsOf = async (code, filePath) => {
  const [result] = await eslint.lintText(code, { filePath });
  return result.messages.map((m) => m.ruleId);
};

describe("eslint.config.js", () => {
  it("setTimeout 안에서 ref 를 바꾸는 건 통과한다", async () => {
    expect(
      await errorsOf(
        "export const tick = () => setTimeout(() => { ref.current = 1; }, 10);\n",
        "src/shared/lib/tick.ts",
      ),
    ).toEqual([]);
  });

  it("@x 슬롯 경로는 entities 밖에서 깊은 import 로 막힌다", async () => {
    expect(
      await errorsOf(
        'import { a } from "@/entities/user/@x/order";\nexport const b = a;\n',
        "src/features/order-create/model/x.ts",
      ),
    ).toContain("no-restricted-imports");
  });

  it("entities 안의 @x 슬롯 경로는 public API 규칙을 통과한다", async () => {
    expect(
      await errorsOf(
        'import { a } from "@/entities/user/@x/order";\nexport const b = a;\n',
        "src/entities/order/model/x.ts",
      ),
    ).not.toContain("no-restricted-imports");
  });

  it("model 하위 폴더에서 ../../ui 를 import 하면 막힌다", async () => {
    expect(
      await errorsOf(
        'import { List } from "../../ui";\nexport const b = List;\n',
        "src/entities/article/model/sub/x.ts",
      ),
    ).toContain("no-restricted-imports");
  });

  it("객체 메서드 축약은 화살표 함수 규칙에 걸리지 않는다", async () => {
    expect(
      await errorsOf(
        "export const api = { load() { return 1; }, get size() { return 0; } };\n",
        "src/shared/lib/api.ts",
      ),
    ).toEqual([]);
  });

  it("function 표현식은 여전히 막힌다", async () => {
    expect(
      await errorsOf(
        "export const load = function () { return 1; };\n",
        "src/shared/lib/load.ts",
      ),
    ).toContain("no-restricted-syntax");
  });

  it("on* 맨 뒤 규칙은 컴포넌트 · 훅 파라미터에서만 본다", async () => {
    expect(
      await errorsOf(
        "export const pick = (m: { onSuccess: () => void; data: number }) => { const { onSuccess, data } = m; return [onSuccess, data]; };\nexport interface Item { onSale: boolean; price: number; }\n",
        "src/shared/lib/pick.ts",
      ),
    ).toEqual([]);
  });

  it("컴포넌트 파라미터 · Props interface 에서 on* 이 중간이면 막는다", async () => {
    expect(
      await errorsOf(
        "export interface RowProps { onClick: () => void; label: string; }\nexport const Row = ({ onClick, label }: RowProps) => <button onClick={onClick}>{label}</button>;\n",
        "src/shared/ui/row/row.tsx",
      ),
    ).toEqual(["no-restricted-syntax", "no-restricted-syntax"]);
  });

  it("useX 훅 · memo 컴포넌트 파라미터도 본다", async () => {
    expect(
      (
        await errorsOf(
          'import { memo } from "react";\nexport const useRow = ({ onLoad, id }: { onLoad: () => void; id: string }) => [onLoad, id];\nexport const Cell = memo(({ onClick, label }: { onClick: () => void; label: string }) => <i onClick={onClick}>{label}</i>);\n',
          "src/shared/model/cell.tsx",
        )
      ).filter((rule) => rule === "no-restricted-syntax"),
    ).toHaveLength(2);
  });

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

  describe("하네스 프론트 팩 넘김 목록(KIT-HANDOFF) — 일부러 위반한 코드", () => {
    it("1-1 배럴의 export * 를 막는다", async () => {
      expect(
        await errorsOf(
          'export * from "./model/status";\n',
          "src/entities/article/index.ts",
        ),
      ).toContain("no-restricted-syntax");
    });

    it("1-2 상대 경로로 슬라이스 밖에 닿으면 막는다", async () => {
      expect(
        await errorsOf(
          'import { ArticleList } from "../../article";\nexport const a = ArticleList;\n',
          "src/entities/user/model/x.ts",
        ),
      ).toContain("local/relative-import");
    });

    it("1-3 상대 경로로 이웃 모듈의 안쪽 파일에 들어가면 막고, 모듈 폴더까지는 통과한다", async () => {
      expect(
        await errorsOf(
          'export { ArticleList } from "./ui/article-list/article-list";\n',
          "src/entities/article/index.ts",
        ),
      ).toContain("local/relative-import");
      expect(
        await errorsOf(
          'export { ArticleList } from "./ui/article-list";\n',
          "src/entities/article/index.ts",
        ),
      ).not.toContain("local/relative-import");
    });

    it("1-4 계약 생성 파일을 shared/api 밖에서 직접 import 하면 막는다", async () => {
      expect(
        await errorsOf(
          'import type { paths } from "@/shared/api/generated";\nexport type P = paths;\n',
          "src/entities/article/model/x.ts",
        ),
      ).toContain("no-restricted-imports");
      expect(
        await errorsOf(
          'import type { paths } from "../api/generated";\nexport type P = paths;\n',
          "src/shared/lib/x.ts",
        ),
      ).toContain("no-restricted-imports");
    });

    it("1-5 폴더 · 파일 이름이 kebab-case 가 아니면 막는다", async () => {
      expect(
        await errorsOf("export const a = 1;\n", "src/shared/lib/formatDate.ts"),
      ).toContain("check-file/filename-naming-convention");
      expect(
        await errorsOf(
          "export const a = 1;\n",
          "src/entities/userProfile/model/x.ts",
        ),
      ).toContain("check-file/folder-naming-convention");
      expect(
        await errorsOf(
          "export const a = 1;\n",
          "src/entities/user/@x/order.ts",
        ),
      ).not.toContain("check-file/folder-naming-convention");
    });

    it("1-6 테스트 · 스토리 옆에 대상 파일이 없으면 막는다", async () => {
      expect(
        await errorsOf(
          'import { it } from "vitest";\nit("돈다", () => {});\n',
          "src/shared/lib/missing.test.ts",
        ),
      ).toContain("local/colocated-test");
      expect(
        await errorsOf(
          'import { it } from "vitest";\nit("돈다", () => {});\n',
          "src/shared/lib/format.test.ts",
        ),
      ).not.toContain("local/colocated-test");
    });

    it("1-7 표시 부품(entities ui · shared ui)에서 서버 상태 도구를 import 하면 막는다", async () => {
      const code =
        'import { useQuery } from "@tanstack/react-query";\nexport const q = useQuery;\n';
      expect(
        await errorsOf(
          code,
          "src/entities/article/ui/article-list/article-list.constant.ts",
        ),
      ).toContain("no-restricted-imports");
      expect(
        await errorsOf(code, "src/shared/ui/button/button.constant.ts"),
      ).toContain("no-restricted-imports");
      expect(
        await errorsOf(code, "src/entities/article/model/x.ts"),
      ).not.toContain("no-restricted-imports");
    });

    it("1-8 ui 파일이 컴포넌트 폴더 밖(ui 바로 아래)에 있으면 막는다", async () => {
      expect(
        await errorsOf(
          "export const a = 1;\n",
          "src/entities/article/ui/article-card.tsx",
        ),
      ).toContain("local/component-folder");
    });

    it("1-9 컴포넌트 파일 이름이 폴더 이름과 다르면 막는다", async () => {
      expect(
        await errorsOf(
          "export const a = 1;\n",
          "src/entities/article/ui/article-list/list.tsx",
        ),
      ).toContain("local/component-folder");
    });

    it("1-10 E2E 스펙 이름의 Given/When/Then 접두를 막는다(test.describe 포함)", async () => {
      expect(
        await errorsOf(
          'import { test } from "../fixtures";\ntest.describe("Given: 목록", () => {\n  test("Then: 보인다", async () => {});\n});\n',
          "e2e/specs/x.spec.ts",
        ),
      ).toEqual(["no-restricted-syntax", "no-restricted-syntax"]);
    });

    it("1-11 E2E 스펙이 @playwright/test 를 직접 import 하면 막는다", async () => {
      expect(
        await errorsOf(
          'import { test } from "@playwright/test";\ntest("보인다", async () => {});\n',
          "e2e/specs/x.spec.ts",
        ),
      ).toContain("no-restricted-imports");
      expect(
        await errorsOf(
          'import { test as base } from "@playwright/test";\nexport const test = base;\n',
          "e2e/fixtures/x.ts",
        ),
      ).not.toContain("no-restricted-imports");
    });

    it("1-12 page.route 에 URL glob 문자열을 넘기면 막고, 경로 판정 함수는 통과한다", async () => {
      expect(
        await errorsOf(
          'import { test } from "../fixtures";\ntest("a", async ({ page }) => { await page.route("**/api/**", (r) => r.abort()); });\n',
          "e2e/specs/x.spec.ts",
        ),
      ).toContain("no-restricted-syntax");
      expect(
        await errorsOf(
          'import { test } from "../fixtures";\ntest("a", async ({ page }) => { await page.route((url) => url.pathname.startsWith("/api/"), (r) => r.abort()); });\n',
          "e2e/specs/x.spec.ts",
        ),
      ).toEqual([]);
    });

    it("1-13 생명주기 훅 이름의 선언을 막는다", async () => {
      expect(
        await errorsOf(
          'import { useEffect } from "react";\nexport const useMount = (f: () => void) => useEffect(f, []);\n',
          "src/shared/model/use-mount.ts",
        ),
      ).toContain("no-restricted-syntax");
    });

    it("1-14 ui · api · lib · config 파일의 use* 선언을 막고, model 은 통과한다", async () => {
      const code =
        'import { useState } from "react";\nexport const useOpen = () => useState(false);\n';
      expect(await errorsOf(code, "src/shared/lib/open.ts")).toContain(
        "no-restricted-syntax",
      );
      expect(
        await errorsOf(code, "src/entities/article/api/open.ts"),
      ).toContain("no-restricted-syntax");
      expect(
        await errorsOf(code, "src/entities/article/model/use-open.ts"),
      ).toEqual([]);
    });

    it("상위 폴더(모노레포 루트 · 에디터 워크스페이스)에서 돌려도 로컬 경로 규칙이 꺼지지 않는다", async () => {
      const appDir = path.join(import.meta.dirname, "..");
      const fromParent = new ESLint({ cwd: path.dirname(appDir) });
      const [result] = await fromParent.lintText(
        'import { y } from "../../article/model/y";\nexport const a = y;\n',
        {
          filePath: path.join(
            path.basename(appDir),
            "src/entities/user/ui/user-card.tsx",
          ),
        },
      );
      expect(result.messages.map((m) => m.ruleId)).toEqual(
        expect.arrayContaining([
          "local/relative-import",
          "local/component-folder",
        ]),
      );
    });

    it("2-2 경계 규칙: 해석되는 같은 레이어 슬라이스 import 는 막힌다", async () => {
      expect(
        await errorsOf(
          'import { ArticleList } from "@/entities/article";\nexport const a = ArticleList;\n',
          "src/entities/user/model/x.ts",
        ),
      ).toContain("boundaries/dependencies");
    });

    it("2-2 경계 규칙: 해석이 실패한 import 는 boundaries 가 아니라 no-unresolved 가 막는다", async () => {
      const rules = await errorsOf(
        'import { Ghost } from "@/entities/ghost";\nexport const a = Ghost;\n',
        "src/entities/user/model/x.ts",
      );
      expect(rules).not.toContain("boundaries/dependencies");
      expect(rules).toContain("import-x/no-unresolved");
    });
  });

  describe("하네스 FE 스택 규칙(2026-12-04) — 일부러 위반한 코드", () => {
    it("경계 규칙은 막음이 기본이라 아래 레이어가 위 레이어를 import 하면 막고, 위에서 아래는 통과한다", async () => {
      expect(
        await errorsOf(
          'import { ArticlesPage } from "@/pages/articles";\nexport const a = ArticlesPage;\n',
          "src/entities/article/model/x.ts",
        ),
      ).toContain("boundaries/dependencies");
      expect(
        await errorsOf(
          'import { cn } from "@/shared/lib";\nimport { ArticleList } from "@/entities/article";\nexport const a = [cn, ArticleList];\n',
          "src/pages/articles/model/x.ts",
        ),
      ).toEqual([]);
    });

    it("shared/config/env.ts 밖에서 import.meta.env 를 읽으면 막는다", async () => {
      const code = "export const e = import.meta.env.VITE_API_URL;\n";
      expect(await errorsOf(code, "src/shared/lib/e.ts")).toContain(
        "no-restricted-syntax",
      );
      expect(await errorsOf(code, "src/shared/config/env.ts")).toEqual([]);
    });

    it("app/main.tsx 는 import.meta.env.DEV 만 읽는다", async () => {
      expect(
        await errorsOf(
          "export const dev = import.meta.env.DEV;\n",
          "src/app/main.tsx",
        ),
      ).toEqual([]);
      expect(
        await errorsOf(
          "export const url = import.meta.env.VITE_API_URL;\n",
          "src/app/main.tsx",
        ),
      ).toContain("no-restricted-syntax");
    });

    it("표시 부품(entities ui · shared ui)에서 zustand 를 import 하면 막는다", async () => {
      const code =
        'import { create } from "zustand";\nexport const c = create;\n';
      expect(
        await errorsOf(
          code,
          "src/entities/article/ui/article-list/article-list.constant.ts",
        ),
      ).toContain("no-restricted-imports");
      expect(
        await errorsOf(code, "src/shared/ui/button/button.constant.ts"),
      ).toContain("no-restricted-imports");
      expect(
        await errorsOf(code, "src/entities/article/model/x.ts"),
      ).not.toContain("no-restricted-imports");
    });

    it("표시 부품은 QueryErrorResetBoundary 만 가져올 수 있고 useQuery 는 막힌다", async () => {
      expect(
        await errorsOf(
          'import { QueryErrorResetBoundary } from "@tanstack/react-query";\nexport const b = QueryErrorResetBoundary;\n',
          "src/shared/ui/button/button.constant.ts",
        ),
      ).toEqual([]);
      expect(
        await errorsOf(
          'import { QueryErrorResetBoundary, useQuery } from "@tanstack/react-query";\nexport const b = [QueryErrorResetBoundary, useQuery];\n',
          "src/shared/ui/button/button.constant.ts",
        ),
      ).toContain("no-restricted-imports");
    });

    it("접근성 권장 규칙(jsx-a11y)이 켜져 있다", async () => {
      expect(
        await errorsOf(
          'export const Pic = () => <img src="a.png" />;\n',
          "src/shared/ui/pic/pic.tsx",
        ),
      ).toContain("jsx-a11y/alt-text");
    });

    it("라우트 파일은 kebab-case · 경계 규칙 밖이고, 슬라이스 안쪽 파일은 막힌다", async () => {
      expect(
        await errorsOf(
          'import { createFileRoute } from "@tanstack/react-router";\nimport { ArticlesPage } from "@/pages/articles";\nexport const Route = createFileRoute("/posts/$postId")({ component: ArticlesPage });\n',
          "src/routes/posts.$postId.tsx",
        ),
      ).toEqual([]);
      expect(
        await errorsOf(
          'import { createFileRoute } from "@tanstack/react-router";\nimport { ArticlesPage } from "@/pages/articles/ui/articles-page";\nexport const Route = createFileRoute("/posts/$postId")({ component: ArticlesPage });\n',
          "src/routes/posts.$postId.tsx",
        ),
      ).toContain("no-restricted-imports");
    });

    it("컴포넌트 폴더에 MSW 핸들러(.msw.ts)를 두면 막는다", async () => {
      expect(
        await errorsOf(
          "export const a = 1;\n",
          "src/entities/article/ui/article-list/article-list.msw.ts",
        ),
      ).toContain("local/component-folder");
    });
  });
});
