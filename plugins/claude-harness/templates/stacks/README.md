# 스택 팩

`harness-init`이 판정한 스택마다 `.claude/rules/`에 덧붙이는 규칙과, 검증 명령 후보·CI 셋업을 담는다.
**자동 로드되지 않는다** — `harness-init`이 판정 뒤 이 폴더에서 골라 복사한다. 평소 컨텍스트 비용은 0이다.

코드 뼈대는 여기 없다 — kit 레포(주소는 플러그인 `paths.json`의 `kits.repoPath`)가 kit마다 디렉터리로 갖고 있고, 스킬 `project-new`가 kit 복사 → `harness-init`을 잇는다. 팩 규칙의 근거는 그 kit에서 실측한 것이다.

## 판정 — 빌드 파일로만

```bash
ls build.gradle.kts build.gradle pom.xml package.json tsconfig.json next.config.* vite.config.* 2>/dev/null
```

| 있는 것 | 팩 | 비고 |
|---|---|---|
| `build.gradle.kts`·`build.gradle`·`pom.xml` + 본문에 `org.springframework.boot` | `be/kotlin-spring` | 공통 층 `be/rules/`. Kotlin 소스(`src/main/kotlin`)가 없으면 팩을 적용하지 않고 묻는다 |
| `package.json`의 dependencies에 `next` | `fe/nextjs` | TS 조건부 파일 `typescript` + 공통 층 `fe/rules/` |
| `vite.config.*` + dependencies에 `react` (`next` 없음) | `fe/react-vite` | TS 조건부 두 파일 + 공통 층 `fe/rules/`. `fsd.md`는 처음 레포는 기본, 기존 레포는 FSD일 때만(하네스 레포 ADR-032 D6). ESLint 설정 정본은 하네스 레포 `kits/fullstack/apps/web/eslint.config.*` |
| `package.json`의 dependencies에 `@nestjs/core` | `be/nestjs` | TS 조건부 두 파일 + 공통 층 `be/rules/`. ⚠️ 미실측 팩(첫 레포에서 pack.md를 고친다) |
| `tsconfig.json`만 | (팩 없음) | 기존 TS 조건부 규칙만 |

- ⛔ **스택을 추측하지 않는다.** 빌드 파일이 없거나 표에 없는 조합이면 사용자에게 묻는다.
- **모노레포**면 앱 디렉터리마다 따로 판정한다(`apps/api`, `apps/web` …). 팩 규칙의 `paths:`와 장치의 `@` glob 앞에 그 디렉터리를 붙여 복사한다. 예: `**/controller/**` → `apps/api/**/controller/**`.
- 판정 결과는 `harness.json.stacks.packs`에 `[{ "pack": "be/kotlin-spring", "root": "apps/api" }, { "pack": "fe/react-vite", "root": "apps/web" }]` 형태로 남긴다. `harness-doctor`가 이 값으로 정합을 본다.

## 팩 구성

프론트 · 백엔드 팩은 두 층이다(하네스 레포 ADR-032 D1, 하네스 레포 ADR-052 D1 · D2). 스택 층 팩을 고르면 그 층의 공통 층 `rules/`와 `references/`가 같이 복사된다.

```
fe/                 프론트 공통 층. pack.md 없음
  rules/*.md        두 스택 공통 규칙
  references/*.md   그 규칙이 가리키는 설명. 레포 .claude/references/ 로 간다
  ledger/           장부 틀(rules/ 밖에 둔다)
  <스택>/           스택 층(nextjs · react-vite). 팩 id 는 fe/<스택>
    pack.md         검증 명령 후보(실행해서 통과한 것만 verify 로) · test/tdd 제안 · CI 셋업 스텝
    rules/*.md      그 스택 고유 규칙
    references/*.md 그 규칙이 가리키는 설명(있는 팩만)
be/                 백엔드 공통 층. pack.md 없음
  rules/*.md        두 스택 공통 규칙(api · db · domain · service)
  ledger/           장부 틀(rules/ 밖에 둔다)
  <스택>/           스택 층(kotlin-spring · nestjs). 팩 id 는 be/<스택>
    pack.md         fe/<스택>/pack.md 와 같은 칸
    rules/*.md      그 스택 고유 규칙(프레임워크 글자)
    references/*.md 그 규칙이 가리키는 설명(있는 팩만)
design/             디자인 층. 팩 · pack.md · rules/ 없음
  ledger/           디자인 장부 틀 · 채점 기준만(rules/ 밖에 둔다)
ops/                운영 층. 팩 · pack.md · rules/ 없음
  ledger/           운영 장부 틀 · 채점 기준만(rules/ 밖에 둔다)
```

공통 층 규칙에는 스택 이름 · 프레임워크 API를 쓰지 않는다. 그 글자가 든 줄은 스택 층 규칙에 둔다. 어느 층이든 `rules/*.md`는 전부 `paths:` 필수다. 설명은 `references/`에 둔다.

스택과 상관없는 공통 규칙(`templates/.claude/rules/`)에 파일을 더하면 `scripts/rule_lay.py`의 까는 목록(`ALWAYS`나 `candidates`)도 같이 고친다. 안 고치면 「까는 때가 정해지지 않은 파일」로 빠져 안 깔린다. 어느 규칙 파일이든, 지켰는지가 코드에 안 남는 절차를 말하는 규칙을 더하면 `(사람)`을 붙인다. 안 붙이면 기존 레포에 깔 때 코드와 견주다 빠질 수 있다.

## 장부

장부는 레포의 백엔드 구현 방법, 화면마다 조용히 달라지는 프론트 결정, 화면을 넘는 디자인 결정, 배포 · 운영 결정이다. 레포 `.claude/rules/`에 두고, `paths:`가 맞는 파일을 만질 때 실린다. 레포에 계속 두는 문서이고 작업마다 만들지 않는다.

- 프론트: 레포 `.claude/rules/frontend.md`. 틀은 `fe/ledger/frontend.md`, 다 쓴 뒤 돌리는 채점 기준은 `fe/ledger/checkpoints.md`다(하네스 레포 ADR-032 D2)
- 백엔드: 레포 `.claude/rules/backend.md` · `backend-data.md` · `backend-ops.md`. 틀은 `be/ledger/`의 같은 이름 세 파일, 채점 기준은 `be/ledger/checkpoints.md`다(하네스 레포 ADR-052 D4)
- 디자인: 레포 `.claude/rules/design.md`. 틀은 `design/ledger/design.md`, 채점 기준은 `design/ledger/checkpoints.md`다. 팩과 상관없이 화면이 있는 레포에만 깐다. 여러 화면에서 같아야 하는 디자인 결정만 적는다(하네스 레포 ADR-126)
- 운영: 레포 `.claude/rules/operations.md`. 틀은 `ops/ledger/operations.md`, 채점 기준은 `ops/ledger/checkpoints.md`다. 팩과 상관없이 본다. 배포와 서버를 누가 맡는지(`.claude/harness.json`의 `ops.owner`)에 따라 갈린다. 다른 사람이 맡으면 깔지 않고, 화면 배포만 하면 `harness-init`의 남기는 줄만 깔고, 서버까지 맡으면 틀 전체를 깐다(하네스 레포 ADR-120). 배포 흔적이 없으면 결정 칸이 「미정: 배포 전」이다(하네스 레포 ADR-055 D1 · D6)

무엇을 장부에 두나: 아래 셋을 다 채운 것만 칸으로 둔다. 틀에 칸을 더할 때 이 셋으로 거른다.

1. 프로젝트마다 답이 갈린다
2. 틀리면 되돌리기 비싸다
3. 적어 두지 않으면 AI가 놓친다. 묻지 않고 혼자 정하거나, 빠뜨리거나, 틀리게 하는 것이다. 코드나 설정을 읽고 맞게 하면 놓치는 것이 아니다. 그 일을 만드는 과제에서 저절로 마주치고, 정한 뒤 코드에 남는 것도 놓치는 것이 아니다. 마주치는 때가 없이 여러 화면에 조용히 퍼지는 것이 장부에 남는다

| 이럴 때 | 둘 자리 |
|---|---|
| AI가 안 놓친다 | 칸도 규칙도 두지 않는다 |
| 놓치고, 답이 어디서나 같다 | 규칙 |
| 놓치고, 답이 갈리고, 비싸다 | 장부 |
| 놓치고, 답이 갈리지만 싸다 | 그 과제에서 정한다 |

칸을 더하는 PR에는 셋마다 근거를 확인함 · 추정으로 적는다. 추정이어도 틀리면 보안이 뚫리거나 데이터를 잃는 것은 둔다. 이미 있는 칸은 이 기준만으로 빼지 않는다.

공통 원칙:

- 틀은 항목만 준다. 결정은 AI가 적는다
- 구조 문서(요구사항 · 아키텍처)에 있는 결정은 다시 쓰지 않는다
- 결정만 짧게 쓴다. 개념 설명 · 원칙은 장부에 넣지 않는다
- 결정이 바뀌면 ADR과 같은 PR에서 장부를 고친다

작성 갈래(`harness-init`이 묻는다. 층 공통):

- 처음 레포: 요구사항 · 구조 문서를 읽고 쓴다. 문서가 없으면 틀만 깔고 결정 칸을 「미정」으로 둔다
- 기존 레포: 코드에서 지금 쓰는 결정을 근거 경로와 함께 적는다. 근거를 못 찾았거나 방식이 섞여 있으면 「미정」과 찾은 것을 적는다. 새 결정을 만들지 않는다

층마다 다른 줄:

- 프론트: 처음 레포는 `e2e.md` 「이 레포 현황」의 스테이징도 미정이라, 첫 E2E 스펙을 쓰기 전에 묻고 답이 없으면 피처 테스트로 쓴다
- 백엔드: 「데이터」의 스키마 정본 자리에는 마이그레이션 경로를 적는다. 테이블 목록은 적지 않는다

틀의 배우는 칸(`<!-- 안 정하면: … -->` 주석)은 「미정」 항목을 물을 때 같이 보이고, 레포 사본에서는 지운다. 프론트 · 디자인 틀은 주석이 아니라 표 아래에 보이는 「안 정하면」 줄로 두고, 사본에도 남긴다.

나누기: 백엔드 장부는 처음부터 세 파일이다. 장마다 `paths:`가 달라서 만지는 파일에 걸리는 장만 실린다. 기존 레포에 채워 재 보니, 실리는 양은 적는 법을 조여서가 아니라 이렇게 나눠서 줄었다. 더 나누지 않고 바이트를 보고한다(하네스 레포 ADR-052 D6). 프론트 장부는 묶음이 둘이라 나누지 않는다.

틀은 `rules/` 밖에 둔다. 업그레이드 모드는 `rules/` 폴더와 파일 이름으로 3방향 diff 대상을 고르므로, 틀이 그 안에 있으면 채운 장부가 빈 틀과 diff 된다. 업그레이드 모드는 장부를 3방향 diff 하지 않고, 틀에 새로 생긴 항목만 승인 뒤 「미정」으로 더한다. 옛 꼴의 프론트 장부는 `harness-init` 「프론트 장부 올리기」로, 옛 꼴의 디자인 장부는 「옛 디자인 장부 옮기기」로 옮긴다.

큰 틀 체크리스트(관점 → 장부 묶음 지도)는 `ledger-lenses.md`다. 레포에 복사하지 않는다(하네스 레포 ADR-052 D5).

## 옮김표

업그레이드 모드가 이 표로 옛 팩 id와 옛 규칙 자리를 새 자리로 잇는다. 레포 `.claude/rules/`의 파일 이름은 그대로라 레포 사본은 옮기지 않는다. 바뀌는 것은 3방향 diff의 기준 판 · 새 판을 찾는 경로와 `stacks.packs` 값이다. 경로는 `templates/` 기준이다.

한 옛 파일이 둘로 갈라지면 같은 「옛」으로 행을 여럿 쓴다(하네스 레포 ADR-052 D3). 같은 이름 행이 3방향 diff의 짝이고, 다른 이름 행은 새로 깔지 묻는다.

| 종류 | 옛 | 새 |
|---|---|---|
| 팩 id | `nextjs` | `fe/nextjs` |
| 팩 id | `react-vite` | `fe/react-vite` |
| 규칙 | `stacks/nextjs/rules/nextjs.md` | `stacks/fe/nextjs/rules/nextjs.md` |
| 규칙 | `stacks/nextjs/rules/e2e.md` | `stacks/fe/rules/e2e.md` |
| 규칙 | `stacks/react-vite/rules/e2e.md` | `stacks/fe/rules/e2e.md` |
| 규칙 | `stacks/react-vite/rules/fsd.md` | `stacks/fe/rules/fsd.md` |
| 규칙 | `stacks/react-vite/rules/testing-fe.md` | `stacks/fe/rules/testing-fe.md` |
| 규칙 | `stacks/react-vite/rules/bundle.md` | `stacks/fe/react-vite/rules/bundle.md` |
| 규칙 | `.claude/rules/react-components.md` | `stacks/fe/rules/react-components.md` |
| 팩 id | `kotlin-spring` | `be/kotlin-spring` |
| 팩 id | `nestjs` | `be/nestjs` |
| 규칙 | `stacks/kotlin-spring/rules/api.md` | `stacks/be/rules/api.md` |
| 규칙 | `stacks/kotlin-spring/rules/api.md` | `stacks/be/kotlin-spring/rules/spring-api.md` |
| 규칙 | `stacks/kotlin-spring/rules/db.md` | `stacks/be/rules/db.md` |
| 규칙 | `stacks/kotlin-spring/rules/db.md` | `stacks/be/kotlin-spring/rules/spring-data.md` |
| 규칙 | `stacks/kotlin-spring/rules/service.md` | `stacks/be/rules/service.md` |
| 규칙 | `stacks/kotlin-spring/rules/service.md` | `stacks/be/kotlin-spring/rules/spring-data.md` |
| 규칙 | `stacks/kotlin-spring/rules/domain.md` | `stacks/be/rules/domain.md` |
| 규칙 | `stacks/kotlin-spring/rules/domain.md` | `stacks/be/kotlin-spring/rules/spring-domain.md` |
| 규칙 | `stacks/kotlin-spring/rules/kotlin.md` | `stacks/be/kotlin-spring/rules/kotlin.md` |
| 규칙 | `stacks/kotlin-spring/rules/kotlin.md` | `stacks/be/rules/service.md` |
| 규칙 | `stacks/kotlin-spring/rules/kotlin.md` | `stacks/be/rules/db.md` |
| 규칙 | `stacks/nestjs/rules/domain.md` | `stacks/be/rules/domain.md` |
| 규칙 | `stacks/nestjs/rules/domain.md` | `stacks/be/nestjs/rules/nestjs.md` |
