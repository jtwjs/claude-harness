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
