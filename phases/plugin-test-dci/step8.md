# Step 8: harness-init-text

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · 8 · 12 · 17 · 18 · 19 · 22 · 23
- docs/plans/plugin-test-dci-2026-12-31/DESIGN-DOC.md: 「10. 상세 설계」의 표 가운데 아래 파일의 행. 승인된 글자가 여기에만 있다
- docs/plans/plugin-test-dci-2026-12-31/ARCHITECTURE.md: 「불변 규칙」 R-6
- `plugins/claude-harness/skills/harness-init/SKILL.md`의 2-b · 업그레이드 표 · 「옛 디자인 장부 옮기기」 4 · 「규칙 견주기」 1
- `.claude/rules/non-obvious-patterns.md`: `local-docs-try-on-real-target`. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-2 · 8 · 12 · 17 · 18 · 19 · 22 · 23 — kit 없이 까는 레포도 같은 린트를 받는다

## 작업

- 글자는 DESIGN-DOC.md 「10. 상세 설계」의 표에서 「바꾼 뒤」를 줄째로 옮긴다. 승인된 글자라 고치지 않는다. 바꿔야 할 것이 보이면 멈추고 검증 세션에 알린다(R-6)
- `plugins/claude-harness/skills/harness-init/SKILL.md` 하나만 고친다. 자리는 셋이다: 2-b · 업그레이드 표의 새 행 · 「옛 디자인 장부 옮기기」 4
- 2-b의 제목 줄은 `**2-b. 테스트 러너 탐지와 테스트 세 층** → `test.runner`.`로 바꾼다
- 2-b의 승인된 글 아래에 다음 줄을 글자 그대로 더한다. 설계 표에 없던 글이라 지휘의 확인을 받은 뒤 넘긴다

```markdown
- 린트 규칙 파일: `${CLAUDE_PLUGIN_ROOT}/templates/eslint-rules/test-layers.mjs`를 ESLint 설정이 있는 폴더의 `eslint-rules/test-layers.mjs`로 복사한다. 그 자리에 하네스가 깔지 않은 같은 이름 파일이 있으면 덮지 않고 보고한다. kit에서 온 레포는 `eslint-rules/test-layers.js`나 `.mjs`가 이미 있으니 다시 깔지 않는다
- 설정: 레포의 flat config 배열 끝에 아래를 더한다. `local` 플러그인이 이미 있으면 그 `rules`에 셋을 더하고 `plugins` 줄은 뺀다. TypeScript 파서가 이미 걸려 있으면 `languageOptions` 줄을 뺀다. ESLint를 새로 넣는 레포는 `eslint` · `typescript-eslint`를 개발 의존성으로 넣고 이 블록 하나로 `eslint.config.mjs`를 만든 뒤, `verify.lint`에 린트 명령을 적는다

  ```js
  import tseslint from "typescript-eslint";
  import { testConditionInContext, testDescribeTarget, testItOnly } from "./eslint-rules/test-layers.mjs";

  export default [
    {
      files: ["**/*.{test,spec}.{ts,tsx}"],
      languageOptions: { parser: tseslint.parser },
      plugins: {
        local: {
          rules: {
            "test-condition-in-context": testConditionInContext,
            "test-describe-target": testDescribeTarget,
            "test-it-only": testItOnly,
          },
        },
      },
      rules: {
        "local/test-condition-in-context": "error",
        "local/test-describe-target": "error",
        "local/test-it-only": "error",
      },
    },
  ];
  ```

- E2E 폴더 이름이 `e2e`가 아니면 세 규칙에 모두 `["error", { "e2eFolders": ["<폴더>"] }]`로 적는다
- 옛 위반 묶기(ESLint 9.24.0 이상): `eslint . --suppress-rule local/test-it-only --suppress-rule local/test-describe-target --suppress-rule local/test-condition-in-context`를 한 번 돌리고, 생긴 `eslint-suppressions.json`을 커밋한다. 그 뒤 린트를 다시 돌려 세 규칙의 오류가 0인지 본다. 전부터 있던 다른 규칙의 오류는 고치지도 묶지도 않고 보고한다
- ESLint가 9.24.0보다 낮으면 `--suppress-rule`이 없다. 위 설정의 `"error"` 셋을 `"warn"`으로 적고 묶지 않는다. ESLint를 9.24.0 이상으로 올린 뒤 `"error"`로 바꾸고 묶으면 막힌다고 보고에 적는다
- `.js` · `.jsx` · `.mjs` 테스트는 세 규칙이 보지 않는다. 그런 테스트가 있으면 막히지 않는다고 보고에 적는다
- 별명 파일: Vitest면 `import { describe } from "vitest"`, `bun:test`면 `import { describe } from "bun:test"` 아래에 `export const context = describe`를 쓴다
```
- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `git grep -n bddAlias -- plugins kits scripts evals`가 1줄(업그레이드 표가 옛 칸을 지우라고 적은 줄뿐이다)
- 옮긴 줄이 표의 「바꾼 뒤」와 글자까지 같다. 검증 세션이 견준다
- 더한 설정 예로 만든 `eslint.config.mjs`가 임시 서버 레포에서 돈다. 검증 세션이 step 12에서 본다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
