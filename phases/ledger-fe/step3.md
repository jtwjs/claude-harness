# Step 3: fe-rules-testing

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`. 설계서 「맥락」 · 「7. 대안 비교」 E2E 표 · 「8. 상황별 동작」 · 질문 재료 2 · 4 · 6과 「이 세션이 정한 것」이 이 step의 정본이다
- `plugins/claude-harness/templates/stacks/fe/rules/{testing-fe,e2e}.md` (고칠 파일)
- `plugins/claude-harness/templates/.claude/rules/{testing,functional-programming}.md` (고칠 파일)
- `plugins/claude-harness/hooks/tdd-guard.sh` 48~54줄 (`tdd.include` · `tdd.exclude`를 `fnmatch`로 맞추는 법. 고치지 않는다)
- `plugins/claude-harness/templates/.claude/harness.json`의 `tdd` 주석 (면제 목록 설명. 어긋나는지 보기만 한다)
- `docs/ledger-2026-12-03/RULE-MAP.md` (행을 더할 파일)

## 의도

- 채우는 수용 조건: AC-2 · AC-3(레이어별 테스트 · BDD · 스토리) · AC-16(이 파일들의 린트 절) · AC-19(테스트 자리 표 · `testing.md` §0)
- 이유: 레이어별 테스트 기준과 짝 테스트 강제 대상이 규칙 글 · tdd 제안 · 면제 설명에서 같은 말을 해야 막는 것과 적힌 것이 같아진다.
- tdd: false — 규칙 글 변경이라 문구 테스트를 두지 않는다(ARCHITECTURE 「테스트 전략」). 판정은 `RULE-MAP.md` 대조 · AC-19 세 곳 대조 · 리뷰다

## 작업

옛 줄은 사용자 결정으로 바꾸는 줄 말고는 지우지 않는다. 바꾼 줄은 `RULE-MAP.md`에 한 행씩 적는다.

1. `stacks/fe/rules/testing-fe.md`
   - 자리 표를 사용자 기준으로(PRD 「결정」 layer-test-policy · bdd-and-stories):
     - `entities`의 `model/` 도메인 계산 · `shared/lib` 공통 함수 → Vitest 단위. 범용 함수도 분기 · 경계값 · 형식 변환이 있으면 테스트한다
     - 재사용 컴포넌트 → Storybook 스토리 + play(상호작용). 대상은 레포 장부 「스토리 대상 자리」이고, 그 항목이 「미정」이면 기본값 `shared/ui` · `entities/ui` + 디자인 시스템 패키지가 있으면 그 패키지 컴포넌트 전부(질문 7)
     - `features` · `widgets` 흐름 → Vitest + Testing Library + MSW 통합(`widgets` 행 새로)
     - `pages` → Playwright E2E(POM). 방식은 장부 「스테이징」 값으로 정해진다(`e2e.md`)
   - 짝 테스트 강제 줄(ADR-032 D4): 강제 대상은 `entities`의 `model/`(훅 제외)과 `shared/lib`다. 훅 파일(`use-*.ts`)과 `features` · `widgets`의 `model/` 계산은 강제 밖이고 그 슬라이스 통합 테스트가 맡는다. 알려진 한계 한 줄: 분기 없는 간단한 shared 래퍼는 기계가 못 걸러서 리뷰가 거른다
   - Next async 서버 컴포넌트는 단위 · 통합으로 렌더하지 않는다. 안의 계산은 `model/` 함수로 빼서 단위 테스트하고 화면은 E2E로 본다(nextjs.org 테스트 안내)
   - BDD 3계층은 `testing.md` §1 그대로다(바꾸지 않는다)
   - 「이 레포 현황」 절 · 엣지 5축 장면 표 · 확장자 절은 둔다
   - 끝에 「린트가 막는 것 · 못 막는 것」 절: 설계서 질문 재료 6의 `testing.md:36` · `testing.md:58` 행(테스트 · 스토리 짝 자리)
   - 크기 ≈4KB. 4096바이트를 넘으면 바이트와 이유를 끝 메시지에 적는다
2. `stacks/fe/rules/e2e.md`
   - 「풀 E2E」 절을 새로 쓴다: 장부 「스테이징」이 있음이면 쓴다. 실제 서버 · DB에 붙고, 저장 · 새로고침 뒤 값 · 권한 · 계약 어긋남을 본다. CI에서 서버를 띄우는 자리를 적는다. 스테이징 주소는 장부에 적고 계정 · 비밀값은 적지 않는다
   - 지금 스텁 절(API 가로채기 · 스텁 안 한 경로 501)은 「피처 테스트」 절로 이름을 바꾼다: 스테이징이 없음 · 미정이면 쓴다
   - 머리에 갈래 한 줄: 장부 「스테이징」 값 → 풀 E2E / 피처 테스트
   - 끝에 「린트가 막는 것 · 못 막는 것」 절: 설계서 질문 재료 6의 `e2e.md:*` 행
   - 크기 ≈4KB. 4096바이트를 넘으면 바이트와 이유를 끝 메시지에 적는다
3. `stacks/fe/rules/browser-check.md`(새로, 설계서 질문 재료 4 「규칙」 줄 · PRD 「결정」 browser-check)
   - `paths: ["**/src/**/*.tsx", "**/app/**/*.tsx"]`
   - 브라우저 도구가 있으면 쓰고 없으면 건너뛴다 · 직접 다루고 다른 에이전트에 위임하지 않는다 · 장부에 적힌 로컬 · 스테이징 주소만 연다(운영 주소는 열지 않는다) · 읽기 동작(열기 · 스냅샷 · 스크린샷 · 화면 크기)만 하고 쓰기 동작(저장 · 삭제 · 제출)은 사람 확인 뒤 · 기억 · 방문 기록 조회는 쓰지 않는다 · Playwright · Storybook을 대신하지 않는다
   - 특정 도구 이름은 예로 한 번만 쓰고, 규칙은 도구 이름 없이 쓴다
   - 끝에 「린트가 막는 것 · 못 막는 것」 절: 「전부 못 막는다 — 실행 중 동작이라」 한 줄
4. `templates/.claude/rules/testing.md` §0
   - 「도메인 무관 범용 유틸」 줄을 새 기준으로 바꾼다(질문 6, 모든 스택): 범용 함수도 여러 곳에서 쓰이니 분기 · 경계값 · 형식 변환이 있으면 테스트한다. 확인할 필요 없을 만큼 간단하면(분기 없는 선언 · 그대로 넘기는 래퍼) 테스트하지 않는다. 분기 없는 선언은 `lib/` 밖(`config` · 타입)에 둔다
   - §0 머리의 「`tdd-guard` 면제 목록과 같은 내용」 경고와 어긋나지 않게, 프론트 FSD 레포의 강제 대상(위 1번)을 한 줄로 가리킨다(값은 ADR-032 D4를 가리키고 glob을 옮겨 적지 않는다)
   - 크기: 지금 5211바이트에서 늘리는 양을 줄 한두 개로 한다. 이 파일은 `paths:`가 있어 늘 실리지 않는다
5. `templates/.claude/rules/functional-programming.md`: 함수 층 줄에 「바로 아래 층만 쓰고, 바뀌는 속도로 층을 나눈다」 한 줄을 더한다. 31 · 39줄의 `react-components.md` 가리킴은 파일 이름이 그대로라 고치지 않는다
6. `RULE-MAP.md`에 이 step 행을 더한다

린트 절의 「막는다」 줄에는 기준 kit 설정(c761456)에 실제로 있는 규칙 이름만 적는다(설계서 질문 재료 6의 ✅ 행). 강조어 대신 평범한 문장으로 쓴다.

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과. 이 레포에는 typecheck · build가 없다
- `grep -n 'widgets' plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md` 1건 이상
- `grep -n '스테이징' plugins/claude-harness/templates/stacks/fe/rules/e2e.md` 1건 이상
- `head -3 plugins/claude-harness/templates/stacks/fe/rules/browser-check.md`에 `paths:`가 있다
- 네 `fe/rules` 파일(`testing-fe` · `e2e` · `browser-check`, step 2의 셋 포함 전부)에 「린트가 막는 것 · 못 막는 것」 절이 있다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. ADR-032 D4 · PRD 「결정」 layer-test-policy · e2e-by-staging · browser-check와 대조한다. `RULE-MAP.md`로 옛 줄 자리를 대조한다(AC-2).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- `tdd-guard.sh` · `templates/.claude/harness.json`은 고치지 않는다. 두 `pack.md`는 step 4가 고친다. stack-kits는 고치지 않는다.
- 사용자 브라우저를 실제로 열거나 조작하지 않는다(규칙 글만 쓴다).
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 · 세컨드브레인 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
