// 테스트 세 층: describe 는 대상 · context 는 상황 · it 은 결과.
// 이 파일은 아무것도 불러오지 않는다. 어느 레포에 복사해도 파일 하나로 돈다.
// 못 잡는 것: 「…면 · …때 · …경우」가 아닌 말로 쓴 상황, import * as v 의 v.it, const check = it 같은 지역 별명.

const ROLES = new Set(["it", "test", "describe", "context"]);

// 이 이름으로 이어 부른 것만 테스트 선언으로 본다. test.extend 처럼 테스트를 쓰지 않는 부름은 뺀다
const MODIFIERS = new Set([
  "concurrent",
  "each",
  "failing",
  "fails",
  "for",
  "if",
  "only",
  "runIf",
  "sequential",
  "serial",
  "shuffle",
  "skip",
  "skipIf",
  "todo",
  "todoIf",
]);
const TABLES = new Set(["each", "for"]);

const PLAYWRIGHT = "@playwright/test";
const DEFAULT_E2E_FOLDERS = ["e2e"];

// 「면」으로 끝나지만 조건이 아닌 이름씨
const MYEON_NOUN =
  /(화면|장면|측면|표면|정면|전면|평면|단면|도면|국면|방면|양면|벽면|후면|반면)$/;
const PARTICLE = "(?:에는|에만|에도|에|엔|는|만|도)?";
const WHEN = new RegExp(`([가-힣])\\s*때${PARTICLE}(?![가-힣])`, "g");
const CASE = new RegExp(`([가-힣]+)\\s*경우${PARTICLE}(?![가-힣])`, "g");
const FINAL_NIEUN = 4;
const FINAL_RIEUL = 8;

const finalConsonant = (text) =>
  (text.charCodeAt(text.length - 1) - 0xac00) % 28;

const whenMatches = (name) =>
  [...name.matchAll(WHEN)].filter(
    ([, before]) => finalConsonant(before) === FINAL_RIEUL,
  );

const caseMatches = (name) =>
  [...name.matchAll(CASE)].filter(
    ([, before]) =>
      !/^(모든|어떤)$/.test(before) &&
      [FINAL_NIEUN, FINAL_RIEUL].includes(finalConsonant(before)),
  );

const hasIfEnding = (name) =>
  [...name.matchAll(/[가-힣]*면(?![가-힣])/g)].some(
    (match) =>
      !MYEON_NOUN.test(match[0]) &&
      !/^\s+안\s*[된되돼됩됐]/.test(name.slice(match.index + match[0].length)),
  );

const mentionsCondition = (name) =>
  hasIfEnding(name) ||
  whenMatches(name).length > 0 ||
  caseMatches(name).length > 0;

const endsWithCondition = (name) => {
  const trimmed = name.trimEnd();
  return [...whenMatches(trimmed), ...caseMatches(trimmed)].some(
    (match) => match.index + match[0].length === trimmed.length,
  );
};

// 글자를 모르는 이름은 null. 템플릿의 변수 자리는 한글이 아닌 글자로 채워 앞뒤 낱말이 붙지 않게 한다
const knownName = (node) => {
  if (node?.type === "Literal" && typeof node.value === "string")
    return node.value.normalize("NFC");
  if (node?.type === "TemplateLiteral")
    return node.quasis
      .map((quasi) => quasi.value.cooked ?? "")
      .join("\uFFFC")
      .normalize("NFC");
  return null;
};

const importsOf = (program) =>
  program.body.filter((node) => node.type === "ImportDeclaration");

// 가져올 때 바꾼 이름 → 원래 이름
const originalNames = (program) =>
  new Map(
    importsOf(program)
      .flatMap((node) => node.specifiers)
      .filter((specifier) => specifier.type === "ImportSpecifier")
      .map(({ local, imported }) => [local.name, imported.name])
      .filter(([, imported]) => imported && imported !== "default"),
  );

// describe · context · it · test 로 시작하는 선언이면 { role, table } 을, 아니면 null 을 준다
const declarationOf = (node, names) => {
  if (node.type !== "CallExpression") return null;
  // it.each(표)("이름") 의 앞쪽 it.each(표) 는 선언의 일부다
  if (node.parent?.type === "CallExpression" && node.parent.callee === node)
    return null;
  let current = node.callee;
  let table = false;
  while (current.type !== "Identifier") {
    if (current.type === "CallExpression") current = current.callee;
    else if (current.type === "TaggedTemplateExpression") current = current.tag;
    else if (
      current.type === "MemberExpression" &&
      !current.computed &&
      MODIFIERS.has(current.property.name)
    ) {
      table ||= TABLES.has(current.property.name);
      current = current.object;
    } else return null;
  }
  const role =
    current.name === "context"
      ? "context"
      : (names.get(current.name) ?? current.name);
  return ROLES.has(role) ? { role, table } : null;
};

const isInContext = (node, names) => {
  for (let current = node.parent; current; current = current.parent)
    if (declarationOf(current, names)?.role === "context") return true;
  return false;
};

// 린트를 돌리는 폴더에서 잰 폴더 이름들. 그 밖의 파일이면 빈 목록이다
const foldersOf = ({ cwd, filename }) => {
  const root = `${cwd.replaceAll("\\", "/").replace(/\/+$/, "")}/`;
  const file = filename.replaceAll("\\", "/");
  return file.startsWith(root)
    ? file.slice(root.length).split("/").slice(0, -1)
    : [];
};

const isE2e = (context, program) => {
  const e2eFolders = context.options[0]?.e2eFolders ?? DEFAULT_E2E_FOLDERS;
  return (
    foldersOf(context).some((folder) => e2eFolders.includes(folder)) ||
    importsOf(program).some((node) => node.source.value === PLAYWRIGHT)
  );
};

const testRule = ({ description, message, isViolation }) => ({
  meta: {
    type: "problem",
    docs: { description },
    schema: [
      {
        type: "object",
        properties: {
          e2eFolders: { type: "array", items: { type: "string" } },
        },
        additionalProperties: false,
      },
    ],
    messages: { violation: message },
  },
  create(context) {
    const program = context.sourceCode.ast;
    if (isE2e(context, program)) return {};
    const names = originalNames(program);
    return {
      CallExpression(node) {
        const declaration = declarationOf(node, names);
        if (declaration && isViolation({ ...declaration, node, names }))
          context.report({ node, messageId: "violation" });
      },
    };
  },
});

export const testItOnly = testRule({
  description: "테스트는 test 가 아니라 it 으로 쓴다",
  message:
    'test 대신 it 으로 쓴다 — 이름이 하나여야 describe · context · it 세 층이 한눈에 읽힌다. E2E 스펙이면 local/test-* 세 규칙의 옵션에 폴더를 더한다: { e2eFolders: ["e2e", "<폴더>"] }',
  isViolation: ({ role }) => role === "test",
});

export const testDescribeTarget = testRule({
  description: "describe 의 이름은 상황이 아니라 대상이다",
  message:
    "describe 의 이름이 상황이다. context로 바꾸고, describe 에는 대상(화면 · 경로 · 함수 · 주인공)을 쓴다 — 상황이 대상 자리에 있으면 어떤 상황에서 깨졌는지 층으로 안 보인다",
  isViolation: ({ role, node }) => {
    const name = knownName(node.arguments[0]);
    return role === "describe" && name !== null && endsWithCondition(name);
  },
});

export const testConditionInContext = testRule({
  description: "상황은 it 의 이름이 아니라 context 에 쓴다",
  message:
    "상황을 context로 빼고 it에는 결과만 남긴다 — 이름 하나에 섞이면 어떤 상황에서 깨졌는지 층으로 안 보인다. 테스트 도구에 context가 없으면 별명 파일(src/shared/test/bdd.ts, FSD가 아니면 src/test/bdd.ts)에서 가져온다",
  isViolation: ({ role, table, node, names }) => {
    if (role !== "it" || table) return false;
    const name = knownName(node.arguments[0]);
    return (
      name !== null && mentionsCondition(name) && !isInContext(node, names)
    );
  },
});
