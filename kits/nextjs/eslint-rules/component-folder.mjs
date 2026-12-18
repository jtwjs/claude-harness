import path from "node:path";

import { fsdUnit, srcParts } from "./fsd-path.mjs";

// ui 세그먼트의 파일은 컴포넌트 폴더 ui/<이름>/ 하나에 모으고, 파일 이름은 폴더 이름을 따른다.
// 딸린 파일은 아래 여섯 종류(MSW 핸들러는 흉내 내는 요청 함수 옆 api/). 밖에서 index.ts 로만 가져오는 것은 local/relative-import(intoModule) 와 public API 규칙이 막는다
const allowedFiles = (name) => [
  "index.ts",
  `${name}.tsx`,
  `${name}.test.tsx`,
  `${name}.stories.tsx`,
  `${name}.type.ts`,
  `${name}.constant.ts`,
];

export const componentFolder = {
  meta: {
    type: "problem",
    docs: {
      description: "ui 파일은 컴포넌트 폴더 하나에, 이름은 폴더 이름으로",
    },
    schema: [],
    messages: {
      notInFolder:
        "ui 파일은 ui/<컴포넌트>/ 폴더 하나에 둔다(바로 아래 · 더 깊은 폴더 금지) — 딸린 파일이 흩어지면 컴포넌트를 고치거나 지울 때 못 찾는다",
      wrongName:
        "{{ file }} 대신 폴더 이름을 딴 {{ allowed }} 중 하나로 쓴다 — 이름이 폴더와 같아야 파일만 보고 컴포넌트를 찾는다. 훅은 model/, 두 곳 이상이 쓰는 상수는 config/",
    },
  },
  create(context) {
    const parts = srcParts(context.filename);
    const where = parts && fsdUnit(parts);
    if (!where || where.segment !== "ui") return {};
    const ui = parts.indexOf("ui", where.unit.length - 1);
    const rest = parts.slice(ui + 1);
    return {
      Program(node) {
        if (rest.length !== 2) {
          context.report({ node, messageId: "notInFolder" });
          return;
        }
        const [name, file] = rest;
        const allowed = allowedFiles(name);
        if (!allowed.includes(file))
          context.report({
            node,
            messageId: "wrongName",
            data: { file: path.basename(file), allowed: allowed.join(" · ") },
          });
      },
    };
  },
};
