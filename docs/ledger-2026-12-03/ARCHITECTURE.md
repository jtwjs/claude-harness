# ARCHITECTURE — ledger (프론트 판)

> 원문: [DESIGN-DOC.md](DESIGN-DOC.md) · [PRD.md](PRD.md). 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다. 줄 번호는 bf00d40 기준이다.

## 개요

- 훅 · 스크립트 코드는 바꾸지 않는다. 바뀌는 것은 플러그인 템플릿 폴더 배치(`templates/stacks/`)와 규칙 글, 그 배치를 읽는 스킬 글이다 (← 3. 전체 구조)
- 새 자동 테스트는 `hooks/tests/stack-packs.sh` 하나다. 템플릿 배치가 옮김표 · 판정표와 맞는지 본다 (← 이 세션이 정한 것)
- 백엔드 팩(`kotlin-spring/` · `nestjs/`)은 그대로 둔다. 판정표에 옛 꼴과 새 꼴이 한동안 섞인다 (← 5. 트레이드오프)

## 계층 배치

```mermaid
flowchart TD
  subgraph PL[플러그인 templates/]
    CR[.claude/rules/<br/>testing · functional-programming · typescript<br/>여러 스택 공통]
    subgraph FE[stacks/fe/ 🆕]
      FR[rules/<br/>fsd · testing-fe · e2e · react-components · hooks · browser-check]
      LG[ledger/<br/>장부 틀 · 확인 포인트<br/>rules/ 밖]
      NX[nextjs/<br/>pack.md · rules/nextjs.md]
      RV[react-vite/<br/>pack.md · rules/bundle.md]
    end
    SR[stacks/README.md<br/>판정표 · 옮김표 · 장부 쓰는 법]
  end
  SK[스킬 글<br/>harness-init · harness-doctor · project-new · sdd]
  SR --> SK
  FE --> SK
  CR --> SK
  SK --> REPO[(대상 레포 .claude/rules/<br/>팩 규칙 사본 · frontend.md 장부)]
```

| 층 | 책임 | 하지 않는 일 | 출처 |
|---|---|---|---|
| `templates/.claude/rules/` | 여러 스택이 같이 쓰는 규칙(`testing.md` · `functional-programming.md` · `typescript.md`) | React 전용 규칙을 두지 않는다(`react-components.md`는 `fe/rules/`로) | 9. 열린 질문(질문 4) |
| `stacks/fe/rules/` | 두 프론트 스택이 같이 받는 규칙. 파일마다 끝에 「린트가 막는 것 · 못 막는 것」 절 | `pack.md`를 두지 않는다(검증 명령 · CI · tdd 제안은 스택마다 다르다) | 3. 전체 구조 · 이 세션이 정한 것 |
| `stacks/fe/ledger/` | 장부 틀과 확인 포인트 | `rules/` 안에 두지 않는다(업그레이드 3방향 diff 대상이 되면 채운 장부가 지워질 수 있다) | 맥락 · 이 세션이 정한 것 |
| `stacks/fe/nextjs/` · `stacks/fe/react-vite/` | 스택 고유 규칙 · `pack.md`(검증 명령 후보 · tdd 제안 · CI 셋업) | 두 스택 공통 규칙을 다시 적지 않는다 | 3. 전체 구조 |
| `stacks/README.md` | 판정표(새 팩 id) · 옮김표 · 팩 구성 · 장부 공통 원칙과 두 갈래 절차 | 장부 결정을 적지 않는다 | 이 세션이 정한 것 · 검증 세션(옮김표 자리) |
| 스킬 글 | 판정 · 복사 · 업그레이드 · 장부 쓰기(`harness-init`), 정합 보고(`harness-doctor`), kit 표(`project-new`), 설계 때 장부 읽기(`sdd`) | 레포 `eslint.config.*`를 쓰지 않는다 | 8. 상황별 동작 · 6. 목표와 비목표 |

## 데이터 흐름

```mermaid
flowchart LR
  J[빌드 파일] -->|판정표| P[팩 id fe/nextjs · fe/react-vite]
  P -->|스택 층 rules + fe/rules 복사<br/>모노레포면 root 접두| R[(레포 .claude/rules/)]
  P -->|fe/ledger 틀 + 갈래 답<br/>처음 · 기존| L[(레포 .claude/rules/frontend.md)]
  O[옛 팩 id nextjs · react-vite] -->|옮김표| P
  L -->|paths: 프론트 파일| I[구현 세션 컨텍스트]
  L -->|건드리는 항목만| S[sdd DESIGN]
  R --> D[harness-doctor 7-a]
  L --> D
```

- 팩 id는 폴더 경로 그대로다(`fe/nextjs`). 읽는 곳은 첫 마디로 공통 층(`fe`)을 안다 (← 9. 열린 질문(질문 14))
- 공통 층 규칙은 스택 층 팩을 고르면 같이 따라온다. 공통 층만 따로 고르는 일은 없다 (← 3. 전체 구조)
- 업그레이드 모드의 3방향 diff 기준 판은 레포 `harness.version` 판 템플릿이다. 옛 판에서는 옛 경로(`stacks/<옛 id>/rules/` · `.claude/rules/react-components.md`)로, 새 판에서는 옮김표의 새 경로로 같은 파일을 찾는다 (← 8. 상황별 동작 · 검증 세션)

## 요청 하나 따라가기

옛 `react-vite` 팩으로 깐 레포가 업그레이드한다. (← 8. 상황별 동작)

1. `harness-init` 업그레이드 모드가 `stacks.packs`에서 `react-vite`를 읽고, 옮김표에서 새 id `fe/react-vite`와 새 파일 경로를 찾는다
2. 레포 `.claude/rules/`의 같은 이름 파일(`fsd.md` · `testing-fe.md` · `e2e.md` · `bundle.md` · `react-components.md`)마다 기준 판(옛 경로) · 새 판(새 경로) · 레포 사본으로 3방향 diff 한다
3. 레포가 안 고친 파일은 새 판으로 바꾸자고 하고, 고친 파일은 diff와 선택(템플릿으로 · 레포 판 유지 · 줄 단위로 합치기)을 보인다. 새로 생긴 규칙(`hooks.md` · `browser-check.md`)은 깔지 묻는다
4. 레포에 `frontend.md`가 없으면 장부를 만들지 묻는다(기존 갈래). 있으면 3방향 diff에 넣지 않고 틀에 새로 생긴 항목만 「미정」으로 더하자고 한다
5. 사람이 승인한 뒤에만 쓰고, `stacks.packs` 값을 `fe/react-vite`로 바꾼다

## 경계 · 의존 방향

- 개발 쪽(`hooks/tests/stack-packs.sh`)은 플러그인 템플릿을 읽기만 한다. 플러그인 스킬 글은 개발 쪽 파일을 가리키지 않는다(루트 CLAUDE.md 「의존 방향」) (← 검증 세션)
- 스킬 글 → `stacks/README.md` 판정표 · 옮김표 → 팩 폴더 순으로 읽는다. 팩 경로 · 이름을 스킬 글에 따로 표로 다시 적지 않는다 (← 검증 세션)
- 대상 레포 장부(`frontend.md`)는 플러그인 틀에서 처음 한 번 만들어진 뒤 레포가 주인이다. 플러그인은 업그레이드 때 빠진 항목만 묻는다 (← 8. 상황별 동작)

## 상태 관리 규약

- 장부 결정 칸 꼴: 결정 + 이유(+ 기존 갈래면 근거 경로) · 「미정: 찾은 것 / 정할 때」 · 「해당 없음: 이유」 (← 이 세션이 정한 것)
- `stacks.packs[].pack` 값은 폴더 경로 꼴 하나다. 옛 이름은 옮김표만 안다 (← 9. 열린 질문(질문 14))
- step 상태는 `phases/ledger-fe/index.json`이고 검증 세션만 적는다 (← 검증 세션)

## 불변 규칙

- 장부 틀은 어느 `rules/` 폴더에도 두지 않는다. 업그레이드 모드는 장부를 3방향 diff 하지 않고, 채운 결정 · 이유를 바꾸지 않는다 (← 맥락 · 8. 상황별 동작)
- 업그레이드 모드는 사람 승인 전에 아무 파일도 쓰지 않고, 레포가 고친 규칙을 말없이 덮거나 지우지 않는다 (← 테스트 계획(AC-6))
- 모든 팩 규칙에 `paths:`가 있다. 층을 넘어 규칙 파일 이름이 겹치지 않고, 장부 이름 `frontend.md`는 팩 규칙 · 템플릿 공통 규칙 이름과 겹치지 않는다 (← 테스트 계획(AC-7))
- 모노레포면 두 층 규칙과 장부 `paths:`의 모든 glob에 그 팩의 `root` 접두를 붙인다 (← 8. 상황별 동작)
- 늘 실리는 규칙(`paths:` 없는 규칙)은 0바이트 늘린다. 팩 규칙 파일은 ≈4KB 이하이고, 이미 넘는 `fsd.md`(7628바이트)는 늘리지 않는다 (← 우리 칸)
- 하네스는 레포 `eslint.config.*`를 쓰지 않는다. 린트 설정 정본은 stack-kits kit이다 (← 6. 목표와 비목표 · 9. 열린 질문(질문 17))
- 규칙 글의 「린트가 막는다」 줄은 기준 kit 커밋(c761456)에 실제로 있는 규칙 이름만 적는다. 없으면 「kit에 아직 없음」으로 적는다 (← 5. 트레이드오프)
- 장부 · 규칙에 비밀값 · 스테이징 계정을 적지 않는다(스테이징 주소만) (← 8. 상황별 동작)
- stack-kits는 고치지 않는다 (← 우리 칸)

## 코드 지도

모든 경로는 `plugins/claude-harness/` 아래다(개발 쪽 · `docs/` 제외). (← 검증 세션)

| 파일 | 이번에 하는 일 | step | 출처 |
|---|---|---|---|
| `hooks/tests/stack-packs.sh` · `hooks/test-map.tsv` | 새 테스트(옮김표 · 판정표 · `paths:` · 이름 겹침 · 장부 틀 자리), `@docs`에 넣음. 검증 세션이 테스트 커밋으로 쓴다 | 1 · 5 | 이 세션이 정한 것 |
| `templates/stacks/{nextjs,react-vite}/**` → `templates/stacks/fe/{nextjs,react-vite}/**` | `git mv`. 공통 규칙(`fsd.md` · `testing-fe.md` · `e2e.md` 두 벌)은 `fe/rules/`로 | 1 | 6. 목표와 비목표 |
| `templates/.claude/rules/react-components.md` → `templates/stacks/fe/rules/react-components.md` | `git mv` | 1 | 9. 열린 질문(질문 4) |
| `templates/stacks/README.md` | 판정표 새 팩 id · 옮김표 · 팩 구성 두 층 | 1 | 이 세션이 정한 것 · 검증 세션 |
| `templates/stacks/fe/rules/{fsd,react-components}.md` · `hooks.md`(새로) | 사용자 기준 최신화 · 훅 자리 · 컴포넌트 폴더 절 · 훅 분리 기준 · 린트 절 | 2 | 질문 재료 2 · 3 · 6 · 7 |
| `templates/stacks/fe/rules/{testing-fe,e2e}.md` · `browser-check.md`(새로) · `templates/.claude/rules/{testing,functional-programming}.md` | 레이어별 테스트 · 짝 테스트 강제 좁힘 · 스테이징 갈래 · 브라우저 읽기 점검 · 범용 함수 기준 · 함수 층 한 줄 · 린트 절 | 3 | 질문 재료 2 · 4 · 6 |
| `templates/stacks/fe/{nextjs,react-vite}/**` | 최신 안정판 「기본」 줄 · `proxy.ts` · 캐시 모델 · Next 폴더와 FSD · tdd 제안 좁힘 | 4 | 질문 재료 5 · 이 세션이 정한 것 |
| `templates/stacks/fe/ledger/frontend.md` · `checkpoints.md`(새로) · `templates/stacks/README.md` 장부 절 | 장부 틀 · 확인 포인트 · 공통 원칙과 두 갈래 절차 | 5 | 질문 재료 1 · 이 세션이 정한 것 |
| `skills/harness-init/SKILL.md` · `skills/project-new/SKILL.md` · `templates/.claude/harness.json` | 새 팩 id · 두 층 복사 · 옮김표 업그레이드 · 장부 절 · AGENTS.md 한 줄 · 「장부 없음」 보고 · kit 표 | 6 | 8. 상황별 동작 |
| `skills/harness-doctor/SKILL.md` · `skills/sdd/references/design.md` · 루트 `README.md` | 7-a 새 꼴 · 장부 · 빠진 린트 · `sdd` 장부 연결 줄 · 「설치하면 생기는 것」 장부 행 | 7 | 8. 상황별 동작 |
| `skills/sdd/references/design.md` | 설계서 틀 「6. 목표와 비목표」 하위 칸 둘(별도 커밋) | 8 | 맥락 |
| `docs/ledger-2026-12-03/KIT-HANDOFF.md`(새로) | 다음 stack-kits 재정비 넘김 목록 | 9 | 질문 재료 8 |
| `docs/ledger-2026-12-03/RULE-MAP.md`(새로) | 옛 규칙 줄 → 새 자리 대조표(바꾼 줄은 옛 줄 · 새 줄 · 근거 결정) | 2 · 3 · 4 | 테스트 계획(AC-2) |
| `docs/ledger-2026-12-03/MEASURE.md`(새로) | 실측 장부 · 바이트 · 확인 포인트 결과 | 10 | 테스트 계획(AC-14) |

## 테스트 전략

- 자동 테스트는 `stack-packs.sh` 하나다. 옮김표가 가리키는 파일이 없으면 업그레이드에서 레포 규칙이 옮길 곳을 잃는다. 이 레포 「필요한 테스트」 (나)(파일 · 설정을 잃는 문제)에 든다 (← 이 세션이 정한 것)
- 장부 틀이 `rules/` 안에 들어가면 업그레이드에서 채운 장부가 빈 틀과 diff 된다. 같은 (나)라 같은 테스트에 둔다 (← 맥락 · 테스트 계획(AC-7))
- 규칙 글 · 스킬 글 · 장부 틀은 글 변경이라 문구 테스트를 두지 않는다. 판정은 대조표(AC-2) · 옛 경로 검색 · 크기 측정 · 리뷰의 수용 조건 대조 · 실측(AC-14)이다 (← 이 세션이 정한 것)
- 평소 검사: `bash hooks/test.sh --since <브랜치 시작점>` (← 검증 세션)

## 배포와 롤백

- 템플릿 · 스킬 글 변경이라 릴리스 전에는 설치본에 닿지 않는다. 버전 · 변경 이력 · 릴리스는 이 트랙이 하지 않는다 (← 우리 칸)
- 이미 깐 레포는 다음 업그레이드에서 옮김표로 제안받는다. 승인 전에는 레포 파일이 바뀌지 않는다 (← 8. 상황별 동작)
- 되돌리기는 PR 되돌리기 하나다. 그 사이 업그레이드한 레포는 `stacks.packs`가 새 id라, 되돌린 판에서는 옮김표 역방향이 없다. 그 레포는 `harness-doctor` 7-a가 「팩은 적혀 있는데 규칙 파일 자리가 없음」으로 알린다(추정, 되돌린 판의 7-a 글 기준) (← 검증 세션)

## ADR 문턱을 못 넘은 결정

- 옮김표 자리는 `templates/stacks/README.md` 새 절이다. 판정표와 같은 파일이라 스킬 글이 한 곳만 읽는다 — 결정 주체: 검증 세션(경로 결정, 설계 결정 아님) (← 검증 세션)
- 새 규칙 파일 이름 `hooks.md` · `browser-check.md`, 장부 틀 · 확인 포인트 파일 이름 `fe/ledger/frontend.md` · `fe/ledger/checkpoints.md`, 대조표 · 넘김 목록 · 실측 파일 이름 — 결정 주체: 검증 세션(경로 결정, 지금 이름과 안 겹침) (← 검증 세션 · 이 세션이 정한 것)
- 「린트가 막는 것 · 못 막는 것」은 규칙 파일마다 끝 절이고 표 하나로 모은 파일은 만들지 않는다 — 결정 주체: 검증 세션 (← 이 세션이 정한 것)
- 장부가 ≈4KB를 넘을 때 나누는 순서(`frontend-testing.md` → `frontend-data.md`) — 결정 주체: 검증 세션 (← 이 세션이 정한 것)
- phase 하나(`phases/ledger-fe`) · step 10개 · 설계서 틀 6번 줄은 별도 step · 별도 커밋 — 결정 주체: 검증 세션 (← 이 세션이 정한 것)
