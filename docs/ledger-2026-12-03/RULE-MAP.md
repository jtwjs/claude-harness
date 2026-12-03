# 규칙 자리 지도 (ledger)

경로는 `plugins/claude-harness/templates/` 기준이다. 각 step이 이 표에 행을 더한다.

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `stacks/nextjs/pack.md` | `stacks/fe/nextjs/pack.md` | 없음(옮김) | ADR-032 D1 |
| `stacks/nextjs/rules/nextjs.md` | `stacks/fe/nextjs/rules/nextjs.md` | 없음(옮김) | ADR-032 D1 |
| `stacks/react-vite/pack.md` | `stacks/fe/react-vite/pack.md` | 없음(옮김) | ADR-032 D1 |
| `stacks/react-vite/rules/bundle.md` | `stacks/fe/react-vite/rules/bundle.md` | 없음(옮김) | ADR-032 D1 |
| `stacks/react-vite/rules/fsd.md` | `stacks/fe/rules/fsd.md` | 없음(옮김) | ADR-032 D1 |
| `stacks/react-vite/rules/testing-fe.md` | `stacks/fe/rules/testing-fe.md` | 없음(옮김) | ADR-032 D1 |
| `.claude/rules/react-components.md` | `stacks/fe/rules/react-components.md` | 없음(옮김) | ADR-032 D1 |
| `stacks/react-vite/rules/e2e.md` · `stacks/nextjs/rules/e2e.md` | `stacks/fe/rules/e2e.md` | 머리 줄 · `[Next]` 표시 줄 | 설계서 「6. 목표와 비목표」 첫 줄 |
| `stacks/fe/rules/fsd.md` 머리 인용 줄 | 같은 자리 | 「선택지 · 묻는다」 → 처음 레포 기본 · 기존은 FSD일 때만 | ADR-032 D6 |
| `stacks/fe/rules/fsd.md` §1 `entities` 칸 | 같은 자리 | 「도메인 계산」 → 「데이터에 딸린 규칙 · 계산」 | 질문 8 |
| `stacks/fe/rules/fsd.md` §1 `shared` 칸 | 같은 자리 | 범용 훅은 `shared/model` 더함 | ADR-032 D4 |
| `stacks/fe/rules/fsd.md` §1 방향 줄 | 같은 자리 | 아래 레이어 건너뛰어 쓰기 허용 더함 | 넘겨받은 사실 |
| `stacks/fe/rules/fsd.md` §2 형제 슬라이스 줄 | 같은 자리 | 내리기 → `@x` → 경계 다시 가르기 순서 | 넘겨받은 사실 |
| `stacks/fe/rules/fsd.md` §2 공개 API 줄 | 같은 자리 | 「배럴은 이름을 하나씩 다시 내보낸다」 더함(`export *` 금지 유지) | 질문 9 |
| `stacks/fe/rules/fsd.md` §2 `ui` 모듈 폴더 줄 | `stacks/fe/rules/react-components.md` 「컴포넌트 폴더」 | fsd에는 가리키는 한 줄만 | ADR-032 D5 |
| `stacks/fe/rules/fsd.md` §3 세그먼트 줄 · 슬라이스 안 방향 줄 | 같은 자리 | `model`에 훅 · `api`는 요청 함수만 · `lib`은 훅 아닌 유틸 · `model` → `api` 허용 | ADR-032 D4 |
| (없음) | `stacks/fe/rules/fsd.md` §3 끝 세 줄 | 필터 ↔ 서버 형식 변환은 `pages` · `widgets`는 라우터를 모르고 콜백 · 슬롯은 `ReactNode` | 넘겨받은 사실 |
| `stacks/fe/rules/fsd.md` §5 「lint가 막는 것과 못 막는 것」 | `stacks/fe/rules/fsd.md` §5 「린트가 막는 것 · 못 막는 것」 | 규칙 이름 · 기준 kit c761456 · 「kit에 아직 없음」 · 못 막는 이유, 기본 막음 · 위반 코드로 확인 더함. 옛 「에러: JSX 중괄호 몸통 화살표」 · 「경고만: 300줄」 줄은 react-components 린트 절로 | 질문 재료 6 · 넘겨받은 사실 |
| `stacks/fe/rules/fsd.md` §6 300줄 · 화살표 함수 · 콜백 마지막 줄 | `stacks/fe/rules/react-components.md` | 없음(옮김, 크기) | step 2 크기 조건 |
| `stacks/fe/rules/fsd.md` §6 훅 순서 줄 | `stacks/fe/rules/hooks.md` 「훅 규칙 기본」 | 없음(옮김, 크기) | step 2 크기 조건 |
| `stacks/fe/rules/fsd.md` §6 재사용 임계 줄 | 같은 자리 | 3곳 이상(합의 후) → 2곳째 검토 · 3곳째 올림 | 질문 10 |
| `stacks/fe/rules/react-components.md` `paths:` | 같은 자리 | `"**/app/**/*.tsx"` 더함 | ADR-032 D6 |
| `stacks/fe/rules/react-components.md` 머리 줄 | 같은 자리 | 가리킴을 `fsd.md` §6 · `hooks.md`로 | 옮긴 자리 맞춤 |
| (없음) | `stacks/fe/rules/react-components.md` 쪼갤 신호 줄 · 「컴포넌트 폴더」 절 · 린트 절 | 새로 | 넘겨받은 사실 · ADR-032 D5 · 질문 재료 6 |
| (없음) | `stacks/fe/rules/hooks.md` | 새로(훅 분리 기준 열 축 · 훅 규칙 기본 · 함정 예시 · 린트 절) | 질문 11 · 질문 재료 3 · 질문 재료 6 |
| `stacks/fe/rules/testing-fe.md` 자리 표 `model/` · `lib/` 행 | 같은 자리 | `entities`의 `model/` 도메인 계산 · `shared/lib` 공통 함수로 좁힘, 범용 함수도 분기 · 경계값 · 형식 변환이면 테스트 | layer-test-policy · 질문 6 |
| `stacks/fe/rules/testing-fe.md` 자리 표 `shared/ui` · `entities/ui` 행 | 같은 자리 | 대상을 장부 「스토리 대상 자리」로, 미정이면 `shared/ui` · `entities/ui` + 디자인 시스템 패키지 | bdd-and-stories · 질문 7 |
| `stacks/fe/rules/testing-fe.md` 자리 표 `features` · 화면 섹션 행 | 같은 자리 | `features` 행과 `widgets` 행(새로)으로 나눔 | layer-test-policy |
| `stacks/fe/rules/testing-fe.md` 자리 표 `pages` 행 | 같은 자리 | E2E(POM), 방식은 장부 「스테이징」 값 | e2e-by-staging |
| (없음) | `stacks/fe/rules/testing-fe.md` 표 아래 세 줄 | 짝 테스트 강제 대상 · 알려진 한계 · `[Next]` async 서버 컴포넌트 · BDD는 `testing.md` §1 그대로 | ADR-032 D4 · nextjs.org 테스트 안내 |
| (없음) | `stacks/fe/rules/testing-fe.md` 린트 절 | 새로 | 질문 재료 6 |
| (없음) | `stacks/fe/rules/e2e.md` 머리 갈래 줄 · 「풀 E2E」 절 | 새로 | e2e-by-staging |
| `stacks/fe/rules/e2e.md` 「API 가로채기」 · 「스텁 안 한 API 경로」 절 | `stacks/fe/rules/e2e.md` 「피처 테스트」 절 아래 | 제목 층만 바뀜(본문 그대로) | e2e-by-staging |
| (없음) | `stacks/fe/rules/e2e.md` 린트 절 | 새로 | 질문 재료 6 |
| (없음) | `stacks/fe/rules/browser-check.md` | 새로(읽기 점검 규칙 · 린트 절) | browser-check · 질문 12 |
| `.claude/rules/testing.md` §0 「도메인 무관 범용 유틸」 줄 | 같은 자리 | 테스트 안 하는 것을 「확인할 필요 없을 만큼 간단한 범용 코드」로 좁힘, 분기 · 경계값 · 형식 변환이면 테스트 | 질문 6 |
| `.claude/rules/testing.md` §0 머리 경고 줄 | 같은 자리 | 프론트 FSD 강제 대상은 ADR-032 D4 가리킴 더함 | ADR-032 D4 |
| (없음) | `.claude/rules/functional-programming.md` 함수 3층 표 아래 | 바로 아래 층만 쓰고 바뀌는 속도로 층을 나눈다 | 질문 재료 2 |
| `stacks/fe/nextjs/rules/nextjs.md` `paths:` | 같은 자리 | `proxy.ts` · `src/proxy.ts` 더함(`middleware.ts` 남김) | 질문 재료 5 |
| (없음) | `stacks/fe/nextjs/rules/nextjs.md` 「Next 16」 절 | 새로(`proxy.ts` · await · 캐시 모델 · `revalidateTag` · `remotePatterns` · Turbopack · `typedRoutes` · `reactCompiler`) | 질문 재료 5 |
| (없음) | `stacks/fe/nextjs/rules/nextjs.md` 「Next에서 FSD를 쓸 때」 절 | 새로(`proxy.ts` 자리는 확인 필요) | ADR-032 D6 |
| (없음) | `stacks/fe/nextjs/rules/nextjs.md` 「테스트」 · 린트 절 | 새로 | 질문 재료 5 · 질문 재료 6 |
| `stacks/fe/nextjs/pack.md` 「test · tdd」 include 제안 | 같은 자리 | `src/entities/*/model/*` · `src/shared/lib/*`로 좁힘, `src/**/*.server.ts` 뺌, FSD 아닌 레포는 장부로 묻기, `fnmatch` 한 줄 | ADR-032 D4 |
| `stacks/fe/nextjs/pack.md` 「test · tdd」 exclude 제안 | 같은 자리 | `*/use-*.ts` 더함 | ADR-032 D4 |
| `stacks/fe/nextjs/pack.md` 머리 줄 | 같은 자리 | 최신 판 Next 16.5 한 줄 더함 | 질문 재료 5 |
| `stacks/fe/react-vite/pack.md` 「test · tdd」 include 제안 | 같은 자리 | `src/entities/*/model/*` · `src/shared/lib/*`로 좁힘, FSD 아닌 레포는 장부로 묻기, `fnmatch` 한 줄 | ADR-032 D4 |
| `stacks/fe/react-vite/pack.md` 「test · tdd」 exclude 제안 | 같은 자리 | `*/use-*.ts` 더함(나머지 그대로) | ADR-032 D4 |
| (없음) | `stacks/fe/react-vite/pack.md` 「기본 설정 (새 레포)」 절 | 새로 | 질문 재료 5 |
