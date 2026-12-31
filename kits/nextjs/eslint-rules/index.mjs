// 키트 로컬 ESLint 규칙(FSD · 훅). react-vite kit 의 eslint-rules 에서 옮겼고, 레이어 이름만 다르다(fsd-path.mjs).
// 키트는 폴더 하나만 복사되므로 패키지로 빼지 않고 키트 안에 둔다.
import { colocatedTest } from "./colocated-test.mjs";
import { componentFolder } from "./component-folder.mjs";
import { hooksOrder } from "./hooks-order.mjs";
import { noMutationInSetState } from "./no-mutation-in-set-state.mjs";
import { oneExportedComponent } from "./one-exported-component.mjs";
import { relativeImport } from "./relative-import.mjs";
import {
  testConditionInContext,
  testDescribeTarget,
  testItOnly,
} from "./test-layers.mjs";

export const local = {
  meta: { name: "local" },
  rules: {
    "colocated-test": colocatedTest,
    "component-folder": componentFolder,
    "hooks-order": hooksOrder,
    "no-mutation-in-set-state": noMutationInSetState,
    "one-exported-component": oneExportedComponent,
    "relative-import": relativeImport,
    "test-condition-in-context": testConditionInContext,
    "test-describe-target": testDescribeTarget,
    "test-it-only": testItOnly,
  },
};
