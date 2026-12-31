# Step 1: e2e-fixture-names

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 3」의 「3. 고칠 코드」만
- kits/react-vite/src/shared/test/bdd.ts(단위 테스트가 쓰는 별명 파일의 꼴)

## 의도

- E2E 스펙도 `describe` · `context` · `it`을 쓰게, 스펙이 가져다 쓰는 fixture 파일이 세 이름을 내보낸다.
- `tdd: false`의 까닭: 이 레포는 step을 모두 `tdd: false`로 돈다(ADR-072).

## 작업

- 검증 세션이 넘기기 전에 커밋한다: 스펙 셋(`kits/react-vite/e2e/specs/articles.spec.ts` · `kits/fullstack/apps/web/e2e/specs/articles.spec.ts` · `kits/nextjs/e2e/specs/home.spec.ts`)을 `import { context, describe, expect, it } from "../fixtures"`와 세 층으로 옮긴다. `Feature:` · `Scenario:`는 없앤다. 단언은 바꾸지 않는다
- 구현 세션: 세 kit의 `e2e/fixtures/index.ts`
  - `export const test = base.extend<Fixtures>(…)`를 `export const it = base.extend<Fixtures>(…)`로 바꾼다. fixture 내용은 그대로 둔다
  - 그 아래에 `export const describe = it.describe;`와 `export const context = it.describe;`를 더한다. `expect`는 지금처럼 내보낸다. `test`는 내보내지 않는다
  - 머리 주석의 「여기서 test·expect 를 받는다」를 「여기서 describe·context·it·expect 를 받는다」로 바꾼다
- `kits/react-vite`와 `kits/fullstack/apps/web`의 두 파일은 바이트까지 같아야 한다

## Acceptance Criteria

- `git grep -nE 'Feature: |Scenario: ' -- kits`가 0줄이다(고치기 전 8줄)
- `git grep -nE 'export const test\b' -- 'kits/*/e2e/fixtures/*' 'kits/fullstack/apps/web/e2e/fixtures/*'`가 0줄이다(고치기 전 3줄)
- 세 kit에서 `pnpm format:check` · `pnpm lint` · `pnpm typecheck` 종료 0
- 세 kit에서 `pnpm test:e2e` 종료 0, 통과한 수가 고치기 전과 같다(react-vite 2 · fullstack 2 · nextjs 1)
- `python3 scripts/front-kits-check.py` 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다. 구현 세션은 테스트(`pnpm test` · `pnpm test:e2e` · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 서식 검사는 돌려도 된다. kit은 Node 24로 돌린다: `PATH="$HOME/.nvm/versions/node/v24.22.3/bin:$PATH"`
2. 결과는 검증 세션이 `phases/stale-rules-e2e/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 검증 세션에 알린다.
- 구현 세션은 테스트 파일(`*.test.*` · `*.spec.*`)을 고치지 않는다.
- `docs/plans/`와 `phases/`의 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
