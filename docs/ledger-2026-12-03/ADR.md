# ADR — ledger (프론트 판)

> 번호는 지휘(`conductor`)가 발급했다: ADR-032(이 트랙 하나, 결정은 D1~D6으로 나눈다). 원문은 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(설계서 최종본, 사용자 승인 2026-12-03)다. 줄 번호는 bf00d40 기준이다.

## ADR-032 프론트 팩을 두 층으로 나누고, 레포 프론트 장부를 규칙 파일로 둔다

- 상태: 결정 (2026-12-03). 열린 결정 0
- 맥락: 프론트 규칙이 팩마다 갈려 있다. FSD · 테스트 자리 규칙은 react-vite 팩에만 있고(`react-vite/rules/fsd.md` · `testing-fe.md`), E2E 규칙은 두 팩에 거의 같은 파일로 두 벌이다(`nextjs/rules/e2e.md:7` · `react-vite/rules/e2e.md:7`). 레포마다 프론트 구현 방법을 정해 둔 곳이 없어 AI가 과제마다 다르게 만든다. 공통 테스트 규칙(`templates/.claude/rules/testing.md:21`)과 두 팩 tdd 제안(`react-vite/pack.md:29` · `nextjs/pack.md:20`)이 어긋난다
- ADR 조건(`design.md` 「끝」 3번): 되돌리기 비싸다(팩 폴더 · 팩 id · 깐 레포의 `stacks.packs` · 레포 규칙 파일 자리가 같이 바뀐다) · 코드만 보면 장부 틀이 왜 `rules/` 밖에 있는지, 훅이 왜 늘 `model/`인지 모른다 · 버린 방법이 있다
- 관련: ADR-021(외부 개념을 3층 · 기계 검사에 흡수) Q7 「업그레이드 모드가 템플릿 공통 규칙도 3방향 diff 한다」. D1이 `react-components.md`를 공통 규칙에서 `fe/rules/`로 옮기므로, 그 파일의 기준 판은 옛 경로에서 찾는다(옮김표)
- 범위: 백엔드 팩(`kotlin-spring` · `nestjs`)과 백엔드 장부는 다음 판이다. 이 ADR은 프론트만 정한다

### 결정할 것

| # | 정할 것 | 선택지 | 추천 | 주체 |
|---|---|---|---|---|
| D1-a | 프론트 팩 구성 | 공통 층 `fe/` + 스택 층 · 지금처럼 팩마다 | 공통 층 + 스택 층 | 사용자(2026-12-02) |
| D1-b | 공통 규칙 넷 중 `fe/`로 옮길 것 | `react-components.md`만 · 넷 다 그대로 · 넷 다 | `react-components.md`만 | 사용자(AI 추천 수용, 2026-12-03) |
| D1-c | `harness.json` 팩 id 꼴 | 폴더 경로 그대로(`fe/nextjs`) · 이름만 · 옛 이름 유지 | 폴더 경로 그대로 | 사용자(AI 추천 수용, 2026-12-03) |
| D1-d | 이미 깐 프론트 레포 옮김 | 업그레이드 모드가 옮김표로 제안 · `harness-doctor` 알림 + 손으로 · 옛 팩 계속 받음 | 옮김표로 제안 | 사용자(AI 추천 수용, 2026-12-03) |
| D2-a | 레포 쪽 장부 자리 | `.claude/rules/` 규칙 파일 + `paths:` · `docs/FRONTEND.md` · `.claude/references/` · 앱 폴더 안 | `.claude/rules/` + `paths:` | 사용자(지휘 추천 수용, 2026-12-03) |
| D2-b | 장부 파일 이름 | `frontend.md` · `frontend-decisions.md` · `fe-ledger.md` | `frontend-decisions.md` | 사용자(2026-12-03, 추천과 다름: `frontend.md`) |
| D2-c | 장부 원칙 · 확인 포인트 자리 | 플러그인 안 + 장부 머리 3줄 · 장부 맨 위에 다 | 플러그인 안 + 머리 3줄 | 사용자(AI 추천 수용, 2026-12-03) |
| D2-d | 자동 로드와 겹치는 장부 줄 | CLAUDE.md 줄 빼고 AGENTS.md에만 · 다 둔다 · 다 뺀다 | CLAUDE.md 줄 빼고 AGENTS.md에만 | 사용자(AI 추천 수용, 2026-12-03) |
| D3 | 린트 설정 자리 | 설정은 kit, 하네스는 대응표 + `harness-doctor` 알림 · kit만 · 하네스 템플릿만 | 설정은 kit, 대응표 + 알림 | 사용자(AI 추천 수용, 2026-12-03) |
| D4-a | 훅 자리 | 늘 슬라이스 `model/` · 컴포넌트 전용 훅은 컴포넌트 폴더 | 늘 `model/` | 사용자(2026-12-03 정정) |
| D4-b | 짝 테스트 강제 대상 | `entities` `model/`(훅 제외) + `shared/lib` · 프론트 팩에서 끔 · 훅마다 renderHook 단위 | `entities` `model/` + `shared/lib` | 사용자(AI 추천 수용, 2026-12-03) |
| D5-a | 컴포넌트 파일 이름 꼴 | 전부 kebab-case · 파일 camelCase · 파일 PascalCase | 전부 kebab-case | 사용자(AI 추천 수용, 2026-12-03) |
| D5-b | 컴포넌트 폴더 딸린 파일 | 일곱 종류(훅 정정 뒤) · 사용자 예 다섯 | 일곱 종류 | 사용자(AI 추천 수용, 2026-12-03) |
| D6 | FSD를 기본으로 할 범위 | 처음 레포 기본 · 기존 레포는 FSD일 때만 · 모든 프론트 레포 · 늘 묻는다 | 처음 레포 기본 · 기존은 FSD일 때만 | 사용자(AI 추천 수용, 2026-12-03) |

### 결정

1. **D1 두 층 팩** — 프론트 팩은 `templates/stacks/fe/` 아래 공통 층 `rules/` · `ledger/`와 스택 층 `nextjs/` · `react-vite/`로 둔다. 공통 층에는 `pack.md`가 없다. 스택 층 팩을 고르면 공통 층 규칙이 같이 복사된다. 공통 규칙 중 `react-components.md`만 `fe/rules/`로 옮기고 `testing.md` · `functional-programming.md` · `typescript.md`는 그대로 둔다(백엔드 · Kotlin · NestJS도 쓴다). 팩 id는 폴더 경로 그대로(`fe/nextjs` · `fe/react-vite`)다. 이미 깐 레포는 업그레이드 모드가 옮김표(`templates/stacks/README.md`)로 새 id와 새 파일을 제안하고, 레포가 고친 규칙은 3방향 diff와 선택으로 가며, 승인 전에는 쓰지 않는다
2. **D2 장부는 규칙 파일** — 레포 장부는 `.claude/rules/frontend.md`이고 `paths:`는 그 팩의 프론트 소스 경로다(nextjs `app/**` · `src/**/*.{ts,tsx}`, react-vite `src/**/*.{ts,tsx}`, E2E가 있으면 `e2e/**`, 모노레포면 `root` 접두). 장부 틀은 `fe/ledger/`에 두고 어느 `rules/` 폴더에도 두지 않는다. 업그레이드 모드는 장부를 3방향 diff 하지 않고, 틀에 새로 생긴 항목만 승인 뒤 「미정」으로 더한다. 원칙 · 확인 포인트는 플러그인 안에 두고 장부엔 머리 3줄만 둔다. ≈4KB를 넘으면 `frontend-testing.md` → `frontend-data.md` 순으로 묶음을 뗀다. CLAUDE.md 틀에는 장부 줄을 넣지 않고, 레포에 AGENTS.md가 있으면 그 파일에만 장부 경로 한 줄을 넣는다
3. **D3 린트 설정은 kit** — 린트 설정 정본은 stack-kits kit이다. 하네스는 레포 `eslint.config.*`를 쓰지 않는다. `fe/` 규칙 파일마다 끝에 「린트가 막는 것 · 못 막는 것」 절을 두고, 막는 줄은 규칙 이름과 기준 kit 커밋(c761456)을, kit에 없는 줄은 「kit에 아직 없음」을, 못 막는 줄은 이유를 적는다. `harness-doctor` 7-a는 「막는다」고 적힌 규칙 이름이 레포 설정에 없으면 ⚠️ 목록으로 낸다. kit에 더할 것은 `docs/ledger-2026-12-03/KIT-HANDOFF.md`로 넘긴다
4. **D4 훅 자리와 짝 테스트 강제** — 훅은 늘 그 슬라이스의 `model/`에 둔다(컴포넌트 하나만 써도, 서버 상태 훅도). 도메인과 무관한 범용 훅은 `shared/model`이다(지휘 해석, 사용자 이의 없음). `lib/`은 훅이 아닌 유틸, `api/`는 요청 함수만 둔다. 슬라이스 안 `model` → `api`는 허용이다. FSD 레포의 tdd 제안은 include `src/entities/*/model/*` · `src/shared/lib/*`, exclude에 `*/use-*.ts`를 더한다(`tdd-guard`는 `fnmatch`라 `*`가 `/`를 넘는다, `hooks/tdd-guard.sh:48-54`). 모노레포면 `root` 접두를 붙인다. 훅과 `features` · `widgets`의 `model/` 계산은 강제 밖이고 그 슬라이스 통합 테스트가 맡는다. nextjs의 `src/**/*.server.ts` 제안은 뺀다. FSD가 아닌 기존 레포는 장부 「화면 구조」에 적은 자리로 제안하고 묻는다
5. **D5 컴포넌트 폴더** — 한 컴포넌트에 딸린 파일은 그 컴포넌트 이름(kebab-case)의 폴더 하나에 모은다: `<이름>.tsx` · `index.ts` · `<이름>.test.tsx` · `<이름>.stories.tsx` · `<이름>.type.ts` · `<이름>.constant.ts` · `<이름>.msw.ts`. 밖에서는 `index.ts`로만 가져온다. 훅은 폴더에 두지 않고 `model/`이다. 규칙은 `fe/rules/react-components.md`의 절이라 nextjs 레포도 받는다. 기존 레포의 다른 꼴은 장부에 적고 과제마다 옮기지 않는다
6. **D6 FSD 기본 범위** — 처음 레포는 FSD가 기본이다. 기존 레포는 이미 FSD일 때만 `fsd.md`를 깔고, 아니면 장부 「화면 구조」에 지금 구조를 적는다. Next에서 FSD를 쓰면 라우트 폴더는 루트 `app/`, FSD 레이어는 `src/`에 둔다(루트 `app`이 있으면 `src/app` · `src/pages`는 라우터가 무시한다, nextjs.org 문서)

- 설계 문서 주제: two-layer-packs · ledger-as-rule · lint-first · component-folder · 「4. 고른 안과 버린 안」 답 표 1 · 3 · 4 · 5 · 14 · 15 · 17 · 18 · 19 · 20 · 21 · 정정 두 행
- 결정 주체: D1-a · D2-b · D4-a 사용자, D2-a 사용자(지휘 추천 수용), 나머지 사용자(AI 추천 수용)
- 대안(버린 방법):
  - 팩마다 규칙을 따로 둔다(지금). nextjs 레포가 FSD · 테스트 자리 규칙을 못 받고 E2E 규칙이 두 벌로 갈린다
  - 공통 규칙 넷을 다 `fe/`로 옮긴다. 백엔드 · Kotlin · NestJS 레포에서 규칙이 빠진다
  - 팩 id를 이름만(`nextjs`) 두거나 옛 이름을 유지한다. 읽는 곳마다 이름 → 폴더 표가 따로 필요하고 다음 판 백엔드(`be/...`)가 같은 규칙으로 붙지 않는다
  - 깐 레포를 `harness-doctor` 알림 + 손으로 옮긴다. 레포가 고친 규칙을 사람이 일일이 대조해야 한다
  - 장부를 `docs/FRONTEND.md` · `.claude/references/` · 앱 폴더에 둔다. 링크로만 열려 구현 세션이 건너뛸 수 있고, `docs/`면 규칙이 두 벌이 된다
  - 장부 틀을 `fe/rules/`에 같은 이름으로 둔다. 업그레이드 3방향 diff 대상이 되어 「템플릿으로」를 고르면 채운 결정이 지워진다
  - 하네스가 eslint 설정을 갖고 복사한다. flat config 뒤 블록이 앞 블록을 덮어 규칙이 조용히 꺼질 수 있다(`fsd.md:69`)
  - 컴포넌트 전용 훅을 컴포넌트 폴더에 둔다. 사용자 정정으로 버렸다(훅 자리가 둘이 된다)
  - 프론트 팩에서 짝 테스트 강제를 끄거나 훅마다 renderHook 단위 테스트를 강제한다. 앞은 도메인 계산 회귀를 놓치고, 뒤는 통합이 이미 보는 것을 두 번 쓴다
  - 파일 camelCase · PascalCase. 대소문자만 바꾼 이름 변경이 대소문자를 안 가리는 파일 시스템에서 git을 꼬이게 하고, 지금 규칙(`fsd.md:42`) · kit 파일을 옮겨야 한다
  - 모든 프론트 레포에 FSD를 깐다. 기존 레포에서 에이전트가 과제마다 폴더를 옮기려 든다
- 결과(트레이드오프):
  - 얻는 것: nextjs 레포도 FSD · 레이어별 테스트 · 컴포넌트 폴더 규칙을 받는다. 범용 함수 테스트 · tdd 제안 · 낡은 Next 규칙의 어긋남이 없어진다. 장부가 프론트 파일을 열 때 자동으로 실려 구현 세션이 건너뛰지 못한다
  - 잃는 것: 이미 깐 프론트 레포는 업그레이드 때 팩 id와 규칙 파일 자리가 바뀌고, 고친 규칙은 사람이 diff를 보고 골라야 한다. 판정표에 새 꼴(`fe/nextjs`)과 옛 꼴(`kotlin-spring`)이 다음 판까지 섞인다
  - 잃는 것: 규칙 글의 「린트가 막는다」가 kit 설정과 어긋날 수 있다. 기준 kit 커밋을 적고 「kit에 아직 없음」을 표시해 막는다고 믿지 않게 한다. kit이 따라오기 전까지 규칙 글과 kit이 어긋난다
  - 잃는 것: 분기 없는 간단한 shared 래퍼는 짝 테스트 강제가 못 걸러서 리뷰가 거른다. 훅 회귀는 통합 테스트가 없으면 잡히지 않는다
  - 잃는 것: 프론트 작업마다 장부 한 장을 더 읽는다(`미측정: 실측 장부 바이트 / AC-14`)
  - 미확인: `proxy.ts` 자리(루트 · `src/`)는 공식 문서 두 쪽이 달라 구현 때 실제 Next로 확인하고, 못 하면 규칙에 「확인 필요」로 적는다
