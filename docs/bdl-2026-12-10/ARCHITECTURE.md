# ARCHITECTURE — bdl (백엔드 판)

> 원문은 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(설계서 최종본)다. 줄 끝 괄호는 출처 칸이다. 줄 번호는 2141362 기준이다.

## 개요

- 바뀌는 것은 플러그인 템플릿(`templates/stacks/`)과 그 경로를 읽는 스킬 글, 테스트 하나다. 훅 · 스크립트 코드는 팩 id를 읽지 않아 바뀌지 않는다(`fill_ci.py:52`는 `stacks.packs`가 비었는지만 본다) (← 맥락)
- 레포 쪽 결과물은 규칙 사본과 장부(`.claude/rules/`)다. 둘 다 `harness-init`이 쓰고, 업그레이드 모드가 옮긴다 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  subgraph stacks["templates/stacks (바뀜)"]
    FE["fe/ — rules · ledger(보강) · nextjs · react-vite"]
    BE["be/rules/ (새) — api · db · domain · service"]
    BL["be/ledger/ (새) — backend · backend-data · backend-ops · checkpoints"]
    KS["be/kotlin-spring/ (옮김) — pack.md · kotlin · spring-*"]
    NS["be/nestjs/ (옮김) — pack.md · nestjs"]
    LL["ledger-lenses.md (새) — 큰 틀 체크리스트"]
    RM["README.md — 판정표 · 장부 절 · 옮김표 (바뀜)"]
  end
  SK["스킬 글 (바뀜): harness-init · harness-doctor · project-new · sdd interview"]
  T["hooks/tests/stack-packs.sh (넓힘)"]
  SK --> stacks
  T --> stacks
```

- 공통 층 `be/rules/`: 두 스택에 공통인 규칙 줄. `pack.md`가 없다. 스택 층 팩을 고르면 같이 복사된다 (← 1. 한 줄 요약)
- 스택 층 `be/<스택>/`: `pack.md`(검증 명령 후보 · tdd · CI 셋업)와 그 스택 고유 규칙 (← 질문 재료 2)
- 장부 틀 `be/ledger/` · `fe/ledger/`: `rules/` 밖. 업그레이드 3방향 diff 대상이 아니다(ADR-032 D2) (← 맥락)
- 큰 틀 체크리스트 `stacks/ledger-lenses.md`: 두 층 공통 한 장. 레포에 복사하지 않는다 (← 최종 장부 구성)

## 데이터 흐름

```mermaid
flowchart LR
  BF[레포 빌드 파일] --> J[판정표]
  J --> P["stacks.packs: be/kotlin-spring"]
  P --> C1["복사: be/rules/*.md + be/kotlin-spring/rules/*.md<br/>paths: 에 root 접두"]
  P --> L["장부 틀 세 파일 → 결정 칸 채움<br/>배우는 칸 주석 지움"]
  C1 --> R[".claude/rules/ 규칙 사본"]
  L --> R2[".claude/rules/backend*.md"]
  OLD["옛 stacks.packs: kotlin-spring"] --> MV[옮김표]
  MV --> D3["3방향 diff: 기준 = 옛 경로 판 · 새 판 = 새 경로 · 레포 사본"]
  D3 --> R
```

## 요청 하나 따라가기

옛 `kotlin-spring` 팩을 깐 레포에 업그레이드 모드를 돌린다 (← 8. 상황별 동작):

1. `stacks.packs`의 `kotlin-spring`이 옮김표 「팩 id」 행에 걸린다 → 새 id `be/kotlin-spring`을 제안한다
2. 레포 `.claude/rules/api.md`의 짝을 옮김표 「규칙」 행에서 찾는다. 옛 `stacks/kotlin-spring/rules/api.md` 행이 둘이다: 새 `stacks/be/rules/api.md`(같은 이름 → 3방향 diff 짝)와 새 `stacks/be/kotlin-spring/rules/spring-api.md`(다른 이름 → 새로 깔지 묻는다)
3. 기준 판은 레포 `harness.version` 판 템플릿의 옛 경로, 새 판은 지금 템플릿의 새 경로다. 셋을 `paths:` `root` 접두로 맞춘 뒤 비교한다
4. 스택 파일로 옮겨 간 줄은 「템플릿에서 지움」으로 보이고 「스택 파일로 옮김」 표시를 단다. 「레포 판 유지」를 고르면 그 줄이 두 파일에 겹칠 수 있다고 알린다
5. 승인 뒤에만 쓰고 `stacks.packs`를 `be/kotlin-spring`으로 바꾼다. 백엔드 팩인데 `backend*.md`가 없으면 만들지 묻는다

## 경계 · 의존 방향

- 플러그인 글은 개발 쪽 파일을 읽지 않는다. 템플릿 경로는 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/…`로만 가리킨다(레포 `CLAUDE.md` 「구조」) (← 검증 세션)
- 공통 층 규칙은 스택 이름 · 프레임워크 API를 말하지 않는다. 스택 이름이 들어가는 줄은 스택 층으로 간다 (← 질문 재료 2)
- 장부는 규칙을 다시 쓰지 않는다. 규칙이 정한 항목은 「규칙 따름: <파일>(<항목>)」 한 줄로 가리킨다 (← 최종 장부 구성)

## 상태 관리 규약

- 레포 상태는 `harness.json` `stacks.packs` 값과 `.claude/rules/` 파일이다. 팩 id는 폴더 경로 그대로다(ADR-032(프론트 팩 두 층 · 프론트 장부를 규칙 파일로) D1-c) (← 맥락)

## 불변 규칙

- 레포에 깔리는 모든 팩 규칙 파일에 `paths:`가 있고 ≈4KB 이하다 (← 우리 칸)
- 한 레포 `.claude/rules/`에 같이 깔리는 파일끼리 이름이 겹치지 않는다(템플릿 공통 규칙 · 층 공통 규칙 · 스택 규칙 · 장부) (← 테스트 계획)
- 장부 틀은 어느 `rules/` 폴더에도 두지 않는다 (← 맥락)
- 옮김표 「새」 칸 경로는 늘 실재한다. 업그레이드는 승인 전에 아무 파일도 쓰지 않는다 (← 8. 상황별 동작)
- 틀 · 체크리스트에는 질문 문장만 둔다. 근거 사례 · 사람 이름 · 개인 경로를 쓰지 않는다 (← 최종 장부 구성)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `templates/stacks/kotlin-spring/**` → `be/kotlin-spring/**` | 옮기고, 공통 줄을 `be/rules/`로 떼어 낸 나머지를 `kotlin.md` · `spring-api.md` · `spring-data.md`(필요하면 `spring-domain.md`)로 | (← 질문 재료 2) |
| `templates/stacks/nestjs/**` → `be/nestjs/**` | 옮기고, 공통 줄을 떼어 낸 나머지를 `nestjs.md`로 | (← 질문 재료 2) |
| `templates/stacks/be/rules/{api,db,domain,service}.md` | 새로. 두 스택 공통 줄, `paths:`는 두 스택 파일 모양을 합침 | (← 질문 재료 2) |
| `templates/stacks/be/ledger/{backend,backend-data,backend-ops,checkpoints}.md` | 새로. 장부 틀 세 파일 · 확인 포인트 | (← 최종 장부 구성) |
| `templates/stacks/fe/ledger/frontend.md` · `checkpoints.md` | 표 꼴 · 배우는 칸 주석 · A · C · D · 「제품 계측」 묶음 더함 · 확인 포인트 줄 더함 | (← 최종 장부 구성) |
| `templates/stacks/ledger-lenses.md` | 새로. 큰 틀 체크리스트 | (← 최종 장부 구성) |
| `templates/stacks/README.md` | 판정표 새 id · 팩 구성 그림에 `be/` · 「장부」 절을 두 층으로 · 옮김표에 백엔드 행 | (← 6. 목표) |
| `skills/harness-init/SKILL.md` | 1-b 팩 id 줄 · 업그레이드 표(옛 팩 id 행 · 공통 층 찾기 · 장부 행) · §4 스택 팩 · 「프론트 장부」 절 → 「장부」 절 · 끝 보고 빈 칸 | (← 설계 결정이 아니라 이 세션이 정한 것) |
| `skills/harness-doctor/SKILL.md` | 7-a를 두 층으로 | (← 8. 상황별 동작) |
| `skills/project-new/SKILL.md` | kit 표 · `stacks.packs` 예의 팩 id | (← 맥락) |
| `templates/.claude/harness.json` | `stacks` `$comment` 예의 팩 id | (← 맥락) |
| `skills/sdd/references/interview.md` | 장부 줄을 두 층으로 · 큰 틀 체크리스트를 훑는 한 구절 | (← 9. 열린 질문) |
| `hooks/tests/stack-packs.sh` | `be/`까지 넓힘(AC-1~4) | (← 테스트 계획) |
| `docs/bdl-2026-12-10/RULE-MAP.md` | 새로. 옛 규칙 줄 → 새 자리 지도(AC-5 대조 기준) | (← 질문 재료 2) |

## 테스트 전략

- 자동: `hooks/tests/stack-packs.sh` 하나를 넓힌다. 옮김표 · 이름 겹침 · 장부 틀 자리는 어긋나면 업그레이드 · 복사에서 레포 규칙을 잃는다(「필요한 테스트」 (나)) (← 테스트 계획)
- 대조: 규칙 줄 옮김(AC-5)은 `RULE-MAP.md`로, 스킬 글(AC-6~9 · 11 · 12)은 검증 세션이 읽고 판정한다 (← 테스트 계획)
- 실측: AC-10. 새 맥락 에이전트 · 레포 밖 복사본 · 결과는 커밋하지 않는다 (← 테스트 계획)
- 검증 명령은 레포 `CLAUDE.md` 「검증」: 커밋 전 `bash hooks/test.sh --since HEAD`, PR 전 `bash scripts/local-verify.sh` (← 검증 세션)

## 배포와 롤백

- 플러그인 버전에 실려 나간다. 이미 깐 레포는 업그레이드 모드를 돌리기 전까지 옛 규칙 사본으로 계속 돈다. 훅이 팩 id를 읽지 않아 옛 `stacks.packs` 값으로 깨지는 곳이 없다 (← 맥락)
- `harness-doctor` 7-a가 옛 id를 ⚠️로 알려 업그레이드를 이끈다 (← 8. 상황별 동작)
- 되돌리기: 이 PR을 되돌리면 템플릿이 옛 배치로 돌아간다. 그 사이 업그레이드한 레포는 `stacks.packs`가 새 id라 옮김표 역방향이 없다. 그 레포는 `harness-doctor`가 「판정표에 없는 팩」으로 알리고 손으로 되돌린다 (← 검증 세션)

## ADR 문턱을 못 넘은 결정

- 스택 층 파일 이름(`spring-api.md` · `spring-data.md` · `nestjs.md`)과 나누는 선: ≈4KB 상한에 맞춰 구현 때 정한다. 이름이 겹치지 않으면 된다 — 결정 주체: 트랙(ADR-026) (← 질문 재료 2)
- 장부 `paths:` 글자: Kotlin Spring `src/main/kotlin/**` · `src/main/resources/**`, NestJS `src/**/*.ts` — 결정 주체: 트랙 (← 설계 결정이 아니라 이 세션이 정한 것)
- 갈래 질문은 레포마다 한 번(모노레포면 두 장부에 같이) — 결정 주체: 트랙 (← 8. 상황별 동작)
- 배우는 칸은 틀의 HTML 주석, 레포 사본에서 지움 — 결정 주체: 트랙(질문 5 H 답의 「템플릿 주석」을 따름) (← 최종 장부 구성)
