---
paths: ["e2e/**", "tests/e2e/**", "playwright.config.*", "playwright.*.config.*"]
checked: 2026-12-20
retired: ["e2e-staging-in-ledger", "e2e-titles"]
---

# E2E 규칙 (Playwright)

방식은 아래 「이 레포 현황」의 서버 두 줄로 정한다.

- 스테이징이 있다: 「풀 E2E」. CI가 붙는 서버가 무엇이든 같다
- 스테이징이 없고 CI가 서버를 직접 띄운다: 저장 · 권한 · 화면과 서버의 계약이 맞아야 끝나는 흐름은 「풀 E2E」, 나머지는 「피처 테스트」
- 그 밖: 「피처 테스트」

스테이징이 「미정」이거나, 스테이징이 없는데 CI 줄이 「미정」이나 「스테이징」이면, 새 스펙을 쓰기 전에 묻는다. 답을 못 받으면 「피처 테스트」로 쓰고 「미정」을 그대로 둔다.

## 구조

폴더: `e2e/specs`(스펙만, `testDir`) · `e2e/pom/<화면>.page.ts`(화면 이름과 맞춤. FSD면 `pages` 이름) · `e2e/fixtures/index.ts`(`test.extend`로 POM 주입) · `e2e/setup`(인증 · 초기화) · `e2e/.auth`(git 제외).

- **[e2e-big-flows]** 회귀 비용이 큰 화면 흐름만 적게 쓴다. 화면 하나의 상태는 단위나 통합 테스트로 본다. E2E는 느리고 잘 흔들린다
- **[e2e-import-fixtures]** 스펙은 `describe` · `context` · `it` · `expect`를 E2E 폴더의 `fixtures/index.ts`에서 import 한다. 그 파일이 없으면 이름만 내보내는 파일을 만든다: `it = test` · `describe = test.describe` · `context = test.describe` · `expect`. 여기서 `test`는 레포가 `test.extend`로 만든 것이 다른 파일에 있으면 그것이고, 없으면 Playwright의 것이다. POM을 주입하는 파일이면 `it = test.extend(…)`로 두고 `describe`와 `context`는 둘 다 `it.describe`로 둔다. `test`는 가져다 쓰는 옛 스펙이 있을 때만 같이 내보내고, 다 옮기면 뺀다. 아래 「이 레포 현황」의 「새 스펙은」이 「지금 자리에」인 레포도 이 파일은 만든다. POM 주입과 스텁 빠짐 검사가 여기서 돈다 (장치: eslint `no-restricted-imports` "@playwright/test" @ `e2e/specs/**/*.ts`)
- **[e2e-pom-shared]** 스펙은 `fixtures/index.ts`에서만 import 하고 POM도 거기서 받는다. 세 스펙째에서 겹치는 셀렉터는 POM으로 올린다. `data-testid`는 역할 · 레이블로 못 찾을 때만 쓴다 (냄새 `duplicated_code`)
- **[e2e-name-layers]** 제목은 `testing.md` 「BDD 3계층」대로 쓴다. `describe`에는 화면이나 흐름을 쓴다. `Feature:` · `Scenario:`는 붙이지 않는다. 층이 이미 뜻을 드러낸다. 옛 꼴의 스펙에 테스트를 더할 때는 그 파일만 세 층으로 옮긴다
- **[e2e-fixture-provide]** fixture 함수의 두 번째 인자는 `use` 대신 `provide`로 쓴다. `use`면 react-hooks 린트가 훅으로 보고 막는다
- **[e2e-kebab-case]** `e2e/`의 폴더 · 파일도 kebab-case다 (장치: eslint `check-file/filename-naming-convention` @ `e2e/**/*.ts` · eslint `check-file/folder-naming-convention` @ `e2e/**/*.ts`)

## 풀 E2E

- **[e2e-full-checks]** 실제 서버 · DB에 붙어 저장 뒤 새로고침해도 남는지 · 권한 · 화면과 서버의 계약을 본다
- **[e2e-server-in-status]** 스테이징 주소와 CI가 붙는 서버는 아래 「이 레포 현황」에 적는다. 계정 · 비밀값은 규칙에 적지 않고 CI 비밀값으로 넘긴다. 안 적으면 스펙마다 다른 서버를 보고 쓴다

## 피처 테스트

API를 가짜로 바꾸고 화면 흐름과 브라우저 동작만 본다. 서버와의 계약 · 저장은 못 잡는다.

- **[e2e-route-by-path]** API는 URL glob이 아니라 경로로 가로챈다: `page.route((url) => url.pathname.startsWith("/api/"), handler)`. glob은 개발 서버가 주는 소스 파일(`/src/shared/api/…`)까지 잡아 오류 없이 빈 화면만 뜬다 (장치: eslint `no-restricted-syntax` "name='route'" @ `e2e/**/*.ts`)
- **[e2e-server-fetch-stub]** Next 서버 컴포넌트의 fetch는 테스트용 API 서버나 환경 변수로 바꾼 주소로 스텁한다. 브라우저를 안 거쳐 `page.route`로 못 잡는다
- **[e2e-unknown-501]** 스텁 안 한 경로는 501과 경로 이름으로 답하고, 그런 호출이 있었으면 테스트를 실패시킨다. `{}`나 200으로 답하면 다른 곳에서 터져 원인이 안 보인다
- **[e2e-stub-with-screen]** 화면이 새 API를 부르게 바꾸면 같은 PR에서 스텁에도 더한다

## 돌리는 곳

- **[e2e-not-in-verify]** E2E는 `verify`에 넣지 않고 CI의 다른 잡으로 돌린다(비용이 크면 기준 브랜치 push에서만). PR에는 로컬에서 돌린 결과를 적는다
- **[e2e-own-port]** web 서버는 전용 포트와 `reuseExistingServer: false`로 띄우고, worktree마다 포트를 나눈다. 다른 프로젝트의 서버가 그 포트에 있으면 엉뚱한 앱을 시험하고 통과한다

## 이 레포 현황 (`harness-init`이 채운다)

전체 흐름 테스트를 어느 서버에 붙여 돌리나. 모든 레포가 두 줄을 채운다. 모르면 「미정」이다. 안 정하면 같은 테스트가 어디서는 통과하고 어디서는 깨지고, 실제 서버와 맞는지는 배포한 뒤에 안다.

- 스테이징: <없음 / 주소 / 미정>
- CI가 붙는 서버: <CI가 직접 띄움 / 스테이징 / 미정>

아래 두 줄은 위 「구조」와 다른 기존 레포만 채운다. 구조가 같으면 두 줄을 지운다. 다른데 안 적으면 에이전트가 스펙 하나를 더하면서 폴더를 통째로 새로 만든다.

- 지금: <예: `e2e/flow.spec.ts` 1개, POM 없음>
- 새 스펙은: <지금 자리에 / 위 구조로 옮긴 뒤>
