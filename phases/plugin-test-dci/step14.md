# Step 14: review-round-1

## 읽어야 할 파일

- CLAUDE.md
- `kits/react-vite/eslint.config.js` · `kits/fullstack/apps/web/eslint.config.js` · `kits/nextjs/eslint.config.mjs`: 세 규칙을 켠 블록, `src/**/*.test.*` 블록, `restrictedSyntax`
- `plugins/claude-harness/scripts/rule_index.py`: `MAY_BE_MISSING`과 `cmd_check`의 「깨짐」 줄
- `scripts/front-kits-check.py`: `LINT_COPIES`를 견주는 함수

## 의도

- 코드 리뷰 1회차의 지적을 고친다. 6e5e9a7-1: 세 규칙이 켜진 테스트 파일 가운데 `*.spec.ts`와 `src/` 밖 테스트에서 `Given:` · `When:` · `Then:` 접두 금지가 돌지 않는다(AC-7). 6e5e9a7-2: 없어도 된다는 예외가 `check --removed`에 넘긴 경로에도 걸려, 별명 파일을 지우거나 옮겨도 알리지 않는다

## 작업

- 웹 kit 셋: 세 규칙을 켠 `**/*.{test,spec}.{ts,tsx}` 블록에서 접두 금지도 건다. `no-restricted-syntax`는 뒤 블록이 앞 목록을 덮으므로 `src/**/*.test.*`에 지금 걸리는 목록을 하나도 잃지 않게 한다. E2E 블록의 목록도 그대로 둔다
- `rule_index.py check`: 「깨짐」의 예외는 `--removed`에 넘긴 경로에 걸리지 않게 한다. 앱 폴더가 앞에 붙은 옛 경로(`apps/web/src/shared/test/bdd.ts`)도 맞춘다. `--removed` 없는 `check`의 결과는 그대로다
- `scripts/front-kits-check.py`: 「틀과 견준 파일 N개」가 상수가 아니라 실제로 읽어 견준 파일 수가 되게 한다
- 규칙 글 · 설치 글은 고치지 않는다
- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072)

## Acceptance Criteria

- kit 셋에서 접두 셋을 쓴 코드를 `src/shared/lib/a.test.ts` · `src/shared/lib/a.spec.ts` · `test/a.test.ts` · `e2e/a.spec.ts`로 넣으면 넷 다 `no-restricted-syntax`가 3건이다
- kit 셋의 `format` · `lint` · `typecheck`와 단위 테스트가 통과한다
- 별명 파일이 없는 레포에서 `check --removed src/shared/test/bdd.ts`와 `check --removed apps/web/src/shared/test/bdd.ts`가 「깨짐」을 알리고, `check`와 다른 경로를 넘긴 `check --removed`는 `bdd.ts`를 알리지 않는다
- `python3 scripts/front-kits-check.py`가 종료 0이고, 사본 하나가 없으면 견준 수가 2다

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
