# Step 3: kit-fullstack-web

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · 4 · 7 · 11
- docs/plans/plugin-test-dci-2026-12-31/ARCHITECTURE.md: 「불변 규칙」 R-3 · R-4 · 「코드 지도」의 웹 kit
- docs/plans/plugin-test-dci-2026-12-31/ADR.md: ADR-141
- `plugins/claude-harness/templates/eslint-rules/test-layers.mjs`
- `kits/fullstack/apps/web/eslint-rules/index.js` · `kits/fullstack/apps/web/eslint.config.js`

## 의도

- 채우는 수용 조건: AC-1 · 4 · 7 · 11 — 새로 복사한 kit에서 바로 막혀야 한다

## 작업

- `kits/fullstack/apps/web/eslint-rules/test-layers.js`: 틀의 파일을 글자 그대로 복사한다
- `kits/fullstack/apps/web/eslint-rules/index.js`: `local.rules`에 `test-condition-in-context` · `test-describe-target` · `test-it-only`를 더한다
- `kits/fullstack/apps/web/eslint.config.js`: `files: ["**/*.{test,spec}.{ts,tsx}"]` 블록을 새로 더해 셋을 `error`로 켠다. 옵션은 적지 않는다(기본값이 `e2e`다). 이미 있는 테스트 블록의 `no-restricted-syntax`에는 새 규칙을 넣지 않는다(R-3)
- `kits/fullstack/apps/web/eslint.config.js`: `noGivenWhenThenPrefix`의 셀렉터 두 군데 `describe|it|test`에 `context`를 더한다. 오류 글은 `테스트 이름에 Given: · When: · Then: 접두를 붙이지 말고 문장으로 쓴다 — describe · context · it 계층이 이미 뜻을 나눈다`로 바꾼다
- 테스트 파일: 검증 세션이 `kits/fullstack/apps/web/src/shared/test/bdd.ts`(별명. 경로가 `test/`라 판정 스크립트가 테스트 파일로 센다)와, 걸리는 `kits/fullstack/apps/web/src/**/*.test.*`를 먼저 커밋한다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `cd kits/fullstack/apps/web && pnpm format:check && pnpm lint && pnpm typecheck` 종료 0
- `cd kits/fullstack/apps/web && pnpm test` 종료 0. 검증 세션이 돌린다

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
