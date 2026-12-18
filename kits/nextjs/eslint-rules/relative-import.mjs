import path from "node:path";

import { appParts, fsdUnit, srcParts, startsWith } from "./fsd-path.mjs";

// 상대 경로 import 는 @/ 경로 규칙(no-restricted-imports)에 안 걸린다. 그 빈칸 둘을 막는다.
// outsideUnit: 상대 경로가 슬라이스(shared 는 세그먼트, app 은 레이어) 밖으로 나간다
// intoModule: 이웃 모듈 폴더의 안쪽 파일로 들어간다 — 모듈 폴더(index.ts)까지만 가리킨다
export const relativeImport = {
  meta: {
    type: "problem",
    docs: { description: "상대 경로는 슬라이스 안, 이웃 모듈은 index 까지만" },
    schema: [],
    messages: {
      outsideUnit:
        "상대 경로로 {{ unit }} 밖을 import 하지 말고 @/ 경로로 쓴다 — 슬라이스 밖은 @/ 라야 레이어 · public API 규칙이 검사한다",
      intoModule:
        "이웃 모듈의 안쪽 파일({{ source }}) 대신 모듈 폴더 {{ module }} 를 import 한다 — index.ts 가 공개한 이름만 써야 모듈 안을 고쳐도 바깥이 안 깨진다",
    },
  },
  create(context) {
    const from = srcParts(context.filename);
    const where = from && fsdUnit(from);
    if (!where) return {};
    const { unit, moduleDepth } = where;

    const check = (node, source) => {
      if (typeof source !== "string" || !source.startsWith(".")) return;
      const target = appParts(
        path.resolve(path.dirname(context.filename), source),
      );
      if (!startsWith(target, unit)) {
        context.report({
          node,
          messageId: "outsideUnit",
          data: { unit: unit.join("/") },
        });
        return;
      }
      const moduleParts = target.slice(0, unit.length + moduleDepth);
      const rest = target.slice(moduleParts.length);
      if (moduleParts.length < unit.length + moduleDepth) return;
      if (rest.length === 0 || (rest.length === 1 && rest[0] === "index"))
        return;
      if (startsWith(from, moduleParts)) return;
      context.report({
        node,
        messageId: "intoModule",
        data: { source, module: moduleParts.join("/") },
      });
    };

    return {
      ImportDeclaration: (node) => check(node.source, node.source.value),
      ExportNamedDeclaration: (node) =>
        node.source && check(node.source, node.source.value),
      ExportAllDeclaration: (node) => check(node.source, node.source.value),
      ImportExpression: (node) =>
        node.source.type === "Literal" && check(node.source, node.source.value),
    };
  },
};
