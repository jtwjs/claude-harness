import { existsSync } from "node:fs";
import path from "node:path";

// x.test.ts(x) · x.stories.tsx 는 대상 x.ts · x.tsx 와 같은 폴더에 둔다
const PAIRED = /^(?<base>.+)\.(test|stories)\.tsx?$/;

export const colocatedTest = {
  meta: {
    type: "problem",
    docs: { description: "테스트 · 스토리는 대상 파일 옆에" },
    schema: [],
    messages: {
      noTarget:
        "{{ file }} 옆에 대상 {{ base }}.ts · {{ base }}.tsx 가 없다. 대상과 같은 폴더 · 같은 이름으로 둔다 — 짝이 떨어져 있으면 대상을 옮길 때 같이 안 간다",
    },
  },
  create(context) {
    const file = path.basename(context.filename);
    const base = PAIRED.exec(file)?.groups?.base;
    if (!base) return {};
    const dir = path.dirname(context.filename);
    return {
      Program(node) {
        if (
          existsSync(path.join(dir, `${base}.ts`)) ||
          existsSync(path.join(dir, `${base}.tsx`))
        )
          return;
        context.report({ node, messageId: "noTarget", data: { file, base } });
      },
    };
  },
};
