# Step 3: kits-no-console

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7
- docs/plans/ops-log-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · 「코드 지도」의 화면 틀 셋 · 「상세 설계」의 린트 줄
- kits/react-vite/eslint.config.js · kits/nextjs/eslint.config.mjs · kits/fullstack/apps/web/eslint.config.js (규칙 블록이 놓인 꼴)
- kits/react-vite/eslint-rules/config.test.js · kits/nextjs/eslint-rules/config.test.mjs · kits/fullstack/apps/web/eslint-rules/config.test.js (있는 시험의 꼴)
- .github/workflows/kits.yml (틀 CI가 돌리는 명령)

## 의도

- 채우는 수용 조건: AC-7 — 화면 틀 셋의 린트가 디버그 출력을 막는다
- tdd: false — 이 레포의 판정 명령(`verify.test`)은 문법 검사뿐이라 틀의 시험을 돌리지 않는다. 틀의 린트 시험은 이 step에서 설정과 같이 고치고, 검증 세션이 step 5에서 틀의 시험과 린트를 실제로 돌린다

## 작업

화면 틀 셋의 린트 설정과 그 설정 시험만 고친다.

1. 세 설정 파일에 `"no-console": ["error", { allow: ["warn", "error"] }]`를 더한다. 자리는 그 틀의 앱 코드를 보는 블록이다. `kits/react-vite`와 `kits/fullstack/apps/web`은 `files: ["src/**/*.{ts,tsx}"]` 블록의 `rules`다. `kits/nextjs`는 `src`를 보는 블록과 `app`을 보는 블록 둘 다다. 시험 파일 · 스토리 · 설정 파일 · 스크립트(`*.config.*` · `e2e/`)에는 걸지 않는다
2. `kits/react-vite/eslint.config.js`와 `kits/fullstack/apps/web/eslint.config.js`는 지금 바이트까지 같다. 고친 뒤에도 `cmp`가 같아야 한다. 두 틀의 `eslint-rules/config.test.js`도 지금 같으면 같게 둔다
3. 틀마다 있는 설정 시험(`eslint-rules/config.test.*`)에 장면을 더한다. 있는 시험의 꼴(같은 헬퍼 · 같은 이름 짓는 법)을 따른다
   - `console.log`는 막힌다(`no-console`)
   - `console.error`와 `console.warn`은 통과한다
   - (`kits/nextjs`만) `app/` 아래 파일의 `console.log`도 막힌다
4. 지금 세 틀의 `src` · `app`에는 `console.` 호출이 0건이다(검증 세션이 2026-12-24에 `grep -rn 'console\.'`로 확인). 기존 어김을 고칠 것은 없다. 린트가 다른 곳에서 새로 걸리면 고치지 않고 검증 세션에 알린다
5. 틀의 의존성(`package.json` · lock 파일)은 바꾸지 않는다. `no-console`은 ESLint에 들어 있는 규칙이다
6. 구현 세션은 틀의 린트(`pnpm lint`)는 돌려도 된다. 틀의 시험(`pnpm test`)은 돌리지 않는다. 의존성을 깔다 lock 파일이 바뀌면 되돌린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `cmp kits/react-vite/eslint.config.js kits/fullstack/apps/web/eslint.config.js` 종료 0
- `grep -c 'no-console' kits/react-vite/eslint.config.js kits/nextjs/eslint.config.mjs kits/fullstack/apps/web/eslint.config.js` 가 파일마다 1 이상
- 틀 셋에서 `pnpm lint` 오류 0건 · `pnpm test` 통과(검증 세션이 step 5에서 돌린다)
- `git diff --name-only <넘긴 sha>..HEAD` 가 위 설정 셋과 설정 시험 셋 밖의 파일을 내지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/ops-log-2026-12-24/ARCHITECTURE.md`의 경계 규칙.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ops-log-report-log-lint/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지. 시험 파일은 위 설정 시험 셋만 고친다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 사례가 누구 것인지를 쓰지 않는다(R-8).
- 백엔드 틀(`kits/kotlin-spring` · `kits/fullstack/apps/api`)은 고치지 않는다.
