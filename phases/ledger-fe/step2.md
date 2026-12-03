# Step 2: fe-rules-structure

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`. 설계서 「맥락」 · 「8. 상황별 동작」 · 질문 재료 2 · 3 · 6 · 7과 「이 세션이 정한 것」이 이 step의 정본이다
- `plugins/claude-harness/templates/stacks/fe/rules/{fsd,react-components}.md` (고칠 파일, step 1이 옮겼다)
- `plugins/claude-harness/templates/.claude/rules/{functional-programming,typescript}.md` (따를 기존 판정. 고치지 않는다)
- `docs/ledger-2026-12-03/RULE-MAP.md` (행을 더할 파일)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-2(바꾼 줄 대조) · AC-3(FSD · 레이어 · 의존 방향 · 컴포넌트 · 훅) · AC-16(이 세 파일의 린트 절) · AC-17(컴포넌트 폴더) · AC-19(FSD 규칙의 훅 · `model` → `api`)
- 이유: 구조 규칙(FSD · 컴포넌트 · 훅)을 사용자 기준으로 맞춰야 장부 틀과 테스트 규칙이 같은 자리 이름을 쓴다.
- tdd: false — 규칙 글 변경이라 문구 테스트를 두지 않는다(ARCHITECTURE 「테스트 전략」). 판정은 `RULE-MAP.md` 대조 · 크기 · 리뷰다

## 작업

경로는 `plugins/claude-harness/templates/stacks/fe/rules/` 아래다. 옛 줄은 사용자 결정으로 바꾸는 줄 말고는 지우지 않는다. 바꾸거나 다른 파일로 옮긴 줄은 `RULE-MAP.md`에 한 행씩 적는다(옛 자리 · 새 자리 · 바뀐 것 · 근거 결정).

1. `fsd.md`
   - §1 머리 인용 줄: 「FSD는 처음 레포의 기본이고, 기존 레포는 이미 FSD일 때만 이 파일을 둔다(ADR-032 D6)」로 바꾼다. 막는 장치 정본(kit `eslint.config.*`) 줄은 둔다
   - §1 표: `entities` 칸에 「데이터에 딸린 규칙 · 계산」을 적는다(뮤테이션은 여전히 `features`, 질문 8). `shared` 칸에 「도메인과 무관한 범용 훅은 `shared/model`」을 더한다(ADR-032 D4)
   - §1 방향 줄 뒤: 위 레이어는 아래 레이어를 건너뛰어 써도 된다
   - §2: 같은 레이어 형제를 써야 하면 아래 레이어로 내리기 → 과하면 `@x` 슬롯 → 양방향이면 경계를 다시 가른다. 배럴은 이름을 하나씩 다시 내보내고 `export *`는 쓰지 않는다(지금 줄 유지, 질문 9)
   - §2 28줄(`ui` 모듈 폴더)은 `react-components.md` 「컴포넌트 폴더」 절을 가리키는 한 줄로 줄인다
   - §3 세그먼트: `model`(타입 · 순수 계산 · 훅. 훅은 컴포넌트 하나만 써도, 서버 상태 훅도 여기) · `api`(요청 함수만) · `lib`(훅이 아닌 유틸) · `config`. 슬라이스 안 방향은 `ui` → `model` → `api` → `lib` · `config`로 쓰고 `model` → `api`를 허용으로 적는다(ADR-032 D4). `model`은 `ui`를 import 하지 않는다는 줄과 이유는 둔다
   - §3에 넘겨받은 사실 셋을 한 줄씩: 화면 필터와 서버 저장 형식 사이 변환은 `pages`가 가진다 · `widgets`는 라우터를 모르고 이동 · 필터는 콜백으로 올린다 · 슬롯은 `ReactNode`로 받는다
   - §6 재사용 임계: 2곳째에서 올릴지 보고, 3곳째면 `shared/ui`로 올린다(질문 10)
   - §5 「lint가 막는 것과 못 막는 것」을 이 파일 줄 기준으로 고친다. 막는 줄은 규칙 이름과 기준 kit 커밋 c761456을, kit에 없는 줄은 「kit에 아직 없음」을, 못 막는 줄은 이유를 적는다. 줄 목록은 설계서 질문 재료 6의 `fsd.md:*` 행이다. 넘겨받은 사실 둘을 이 절에 더한다: 경계 lint는 기본을 막음(disallow)으로 둬야 동작하고, 경로 해석이 실패하면 조용히 통과한다 · 그래서 일부러 위반 코드를 흘려 규칙 자체를 확인한다
   - 크기: 지금 7628바이트를 넘기지 않는다. 자리가 모자라면 §6의 컴포넌트 줄(화살표 함수 · 콜백 마지막 · 300줄)을 `react-components.md`로, 훅 순서 줄을 `hooks.md`로 옮긴다. 옮긴 줄은 `RULE-MAP.md`에 적는다
2. `react-components.md`
   - `paths:`에 `"**/app/**/*.tsx"`를 더한다(Next 라우트 폴더, ADR-032 D6)
   - 머리 줄의 「팩 규칙(`fsd.md` §6 등)」 가리킴은 옮긴 뒤 자리에 맞춘다
   - 쪼갤 신호 한 줄: 같은 코드 2~3곳 반복 · 관심사 둘 이상 · 리뷰가 벅참. 너무 잘게 쪼개면 찾기 어렵다
   - 「컴포넌트 폴더」 절을 새로 쓴다(ADR-032 D5, 설계서 질문 재료 7): 한 컴포넌트에 딸린 파일은 그 컴포넌트 이름(kebab-case)의 폴더 하나에 모은다. 딸린 파일 일곱 종류와 각각 언제 두는지(`<이름>.tsx` 늘 · `index.ts` 늘 · `.test.tsx` 레이어 표가 요구할 때 · `.stories.tsx` 장부 「스토리 대상 자리」 안일 때 · `.type.ts` · `.constant.ts` 이 컴포넌트만 쓸 때 · `.msw.ts` 스토리 · 테스트용 MSW 핸들러). 밖에서는 `index.ts`로만 가져온다. 모으지 않는 것: 훅(슬라이스 `model/`) · Props 타입(컴포넌트 파일) · `model`이 쓰는 타입(`model/`) · 두 곳 이상이 쓰는 상수(슬라이스 `config/`) · 보조 컴포넌트(같은 파일이 기본). 스타일 파일은 레포 방식을 따르고 파일이면 이 폴더. FSD가 아닌 레포는 그 레포의 컴포넌트 폴더(예: `components/<이름>/`)에 같은 묶음. 기존 레포의 다른 꼴은 장부에 적고 과제마다 옮기지 않는다
   - 끝에 「린트가 막는 것 · 못 막는 것」 절: 설계서 질문 재료 6의 `react-components.md:*` 행과 「컴포넌트 묶음」 행(옮겨 온 줄이 있으면 그 행도)
   - 크기 ≈4KB. 4096바이트를 넘으면 바이트와 이유를 끝 메시지에 적는다
3. `hooks.md`(새로)
   - `paths: ["**/src/**/*.tsx", "**/app/**/*.tsx", "**/src/**/model/**"]`
   - 설계서 질문 재료 3 표의 축 열 개(하나의 관심사 · 뺄 때 · 빼지 않을 때 · 이름 · 상태 공유 · 입력과 반환 · effect 감싸기 · 컴포넌트와 훅의 경계 · 자리 · 테스트)를 이 세션 말로 쓴다. 근거 칸의 react.dev 문장을 옮겨 적지 않는다. 「제안」 줄은 하네스가 정한 줄이라는 표시를 남긴다
   - 훅 규칙 기본(반복문 · 조건 · 중첩 함수 · `try`/`catch` 안에서 부르지 않는다 · 일찍 return 전에 맨 위에서 · 컴포넌트와 커스텀 훅에서만)
   - 함정 예시 세 줄은 「기준의 근거가 아니다」 표시와 함께 둔다
   - 끝에 「린트가 막는 것 · 못 막는 것」 절: 설계서 질문 재료 6의 「훅 기준」 행 넷
   - 크기 ≈4KB. 4096바이트를 넘으면 바이트와 이유를 끝 메시지에 적는다
4. `RULE-MAP.md`에 이 step 행을 더한다. 근거 칸은 결정 이름(예: 「질문 8」 · 「ADR-032 D4」 · 「사용자 정정」)이다.

린트 절의 「막는다」 줄에는 기준 kit 설정(stack-kits main c761456 `react-vite/eslint.config.js`)에 실제로 있는 규칙 이름만 적는다. 설계서 질문 재료 6의 「kit」 칸 ✅ 행이 그 목록이다. 기성 플러그인 규칙 이름을 새로 지어 적지 않는다(「이름 확인 필요」로 둔다). 강조어 대신 평범한 문장으로 쓴다.

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과. 이 레포에는 typecheck · build가 없다
- `wc -c plugins/claude-harness/templates/stacks/fe/rules/fsd.md` ≤ 7628
- `grep -n 'model' plugins/claude-harness/templates/stacks/fe/rules/fsd.md`에 훅과 `model` → `api` 허용 줄이 있다
- 세 파일 모두 「린트가 막는 것 · 못 막는 것」 절이 있다: `grep -c '린트가 막는\|lint가 막는' plugins/claude-harness/templates/stacks/fe/rules/{fsd,react-components,hooks}.md` 파일마다 1 이상
- `head -3 plugins/claude-harness/templates/stacks/fe/rules/hooks.md`에 `paths:`가 있다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. `docs/ledger-2026-12-03/ARCHITECTURE.md` 「불변 규칙」 · ADR-032 D4 · D5 · D6과 대조한다. 옛 줄이 새 파일 중 한 곳에 있는지 `RULE-MAP.md`로 대조한다(AC-2).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 테스트 · E2E 규칙(`testing-fe.md` · `e2e.md`)과 템플릿 공통 규칙은 이 step에서 고치지 않는다(step 3). stack-kits는 고치지 않는다.
- 외부 자료(공식 문서 · 넘겨받은 사실)의 문장을 그대로 옮기지 않고 이 세션 말로 쓴다. 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 · 세컨드브레인 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
