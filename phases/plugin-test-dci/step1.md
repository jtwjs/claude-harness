# Step 1: lint-rule-file

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · 5 · 6 · 14 · 15 · 16 · 21 · 24 · 25 · 26 · 27 · 28 · 29
- docs/plans/plugin-test-dci-2026-12-31/ARCHITECTURE.md: 「불변 규칙」 R-1 · R-2 · R-5 · 「상세 설계」의 린트 규칙 파일 · 끝말 판정 · 오류 글
- docs/plans/plugin-test-dci-2026-12-31/ADR.md: ADR-140
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「상황별 동작」
- `kits/react-vite/eslint-rules/colocated-test.js` · `hooks-order.js`(규칙을 쓰는 꼴)
- `.claude/rules/non-obvious-patterns.md`: `local-scene-two-per-exception`. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-3 · 5 · 6 · 14 · 15 · 16 · 21 · 24 · 25 · 26 · 27 · 28 · 29 — 이 판정을 모두 이 파일 하나가 한다

## 작업

- 만드는 파일: `plugins/claude-harness/templates/eslint-rules/test-layers.mjs` 하나
- 내보내는 것: `testItOnly` · `testDescribeTarget` · `testConditionInContext`. 셋 다 ESLint 규칙 객체(`meta` · `create`)다
- 옵션: `{ e2eFolders: string[] }`, 기본 `["e2e"]`. 세 규칙의 `meta.schema`에 적고, 모르는 키는 막는다. 린트를 돌리는 폴더(`context.cwd`)에서 잰 상대 경로의 폴더 이름과 통째로 견준다
- `import` 문을 쓰지 않는다. kit과 까는 레포에서 파일 하나로 돌아야 한다. 경로 구분 글자는 윈도 꼴도 받는다
- 이름 풀기 · 부르는 꼴 · 끝말 · 예외는 ARCHITECTURE의 표를 그대로 구현한다. 「면」의 이름씨 목록도 그 표의 글자다
- 막을 것과 예외가 한 이름에 같이 있으면 막는다. 예: 「화면이 없으면 안내를 낸다」 · 「부를 때마다 세고 없으면 0을 낸다」
- 비슷하지만 빼면 안 되는 것: `src/e2e-report/`(폴더 이름이 통째로 같지 않다) · `@playwright/test-utils`를 가져온 파일
- kit의 Prettier 꼴(큰따옴표 · 세미콜론 · 끝 쉼표)로 쓴다. 뒤 step이 이 파일을 글자 그대로 kit에 복사한다
- 테스트 파일: 검증 세션이 `kits/react-vite/eslint-rules/test-layers.test.js`를 먼저 커밋한다. step 2까지는 불러올 파일이 없어 실패한다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `node --check plugins/claude-harness/templates/eslint-rules/test-layers.mjs` 종료 0
- `grep -c "^import" plugins/claude-harness/templates/eslint-rules/test-layers.mjs` 출력 0
- `cd kits/react-vite && pnpm exec prettier --check ../../plugins/claude-harness/templates/eslint-rules/test-layers.mjs` 종료 0
- 규칙 시험(`kits/react-vite/eslint-rules/test-layers.test.js`)이 통과하는지는 step 2에서 본다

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
