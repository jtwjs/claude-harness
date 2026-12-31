// 키트 로컬 ESLint 규칙. 기존 규칙(no-restricted-syntax 등)으로 못 막는 것만 여기 둔다.
// 키트는 폴더 하나만 복사되므로 패키지로 빼지 않고 키트 안에 둔다.
import { colocatedTest } from "./colocated-test.js";
import { componentFolder } from "./component-folder.js";
import { hooksOrder } from "./hooks-order.js";
import { noComments } from "./no-comments.js";
import { noMutationInSetState } from "./no-mutation-in-set-state.js";
import { oneExportedComponent } from "./one-exported-component.js";
import { relativeImport } from "./relative-import.js";
import {
  testConditionInContext,
  testDescribeTarget,
  testItOnly,
} from "./test-layers.js";

export const local = {
  meta: { name: "local" },
  rules: {
    "colocated-test": colocatedTest,
    "component-folder": componentFolder,
    "hooks-order": hooksOrder,
    "no-comments": noComments,
    "no-mutation-in-set-state": noMutationInSetState,
    "one-exported-component": oneExportedComponent,
    "relative-import": relativeImport,
    "test-condition-in-context": testConditionInContext,
    "test-describe-target": testDescribeTarget,
    "test-it-only": testItOnly,
  },
};
