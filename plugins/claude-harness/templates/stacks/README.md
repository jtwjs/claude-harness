# 스택 팩

`harness-init`이 판정한 스택마다 `.claude/rules/`에 덧붙이는 규칙과, 검증 명령 후보·CI 셋업을 담는다.
**자동 로드되지 않는다** — `harness-init`이 판정 뒤 이 폴더에서 골라 복사한다. 평소 컨텍스트 비용은 0이다.

코드 뼈대는 여기 없다 — 공개 레포 `jtwjs/stack-kits`가 kit마다 디렉터리로 갖고 있고, 스킬 `project-new`가 kit 복사 → `harness-init`을 잇는다. 팩 규칙의 근거는 그 kit에서 실측한 것이다.

## 판정 — 빌드 파일로만

```bash
ls build.gradle.kts build.gradle pom.xml package.json tsconfig.json next.config.* vite.config.* 2>/dev/null
```

| 있는 것 | 팩 | 비고 |
|---|---|---|
| `build.gradle.kts`·`build.gradle`·`pom.xml` + 본문에 `org.springframework.boot` | `kotlin-spring/` | Kotlin 소스(`src/main/kotlin`)가 없으면 팩을 적용하지 않고 묻는다 |
| `package.json`의 dependencies에 `next` | `fe/nextjs` | TS 조건부 두 파일(`typescript` · `functional-programming`) + 공통 층 `fe/rules/` |
| `vite.config.*` + dependencies에 `react` (`next` 없음) | `fe/react-vite` | TS 조건부 두 파일 + 공통 층 `fe/rules/`. `fsd.md`는 처음 레포는 기본, 기존 레포는 FSD일 때만(ADR-032 D6). ESLint 설정 정본은 stack-kits `fullstack` kit의 `apps/web/eslint.config.*` |
| `package.json`의 dependencies에 `@nestjs/core` | `nestjs/` | TS 조건부 두 파일도 같이. ⚠️ 미실측 팩(첫 레포에서 pack.md를 고친다) |
| `tsconfig.json`만 | (팩 없음) | 기존 TS 조건부 규칙만 |

- ⛔ **스택을 추측하지 않는다.** 빌드 파일이 없거나 표에 없는 조합이면 사용자에게 묻는다.
- **모노레포**면 앱 디렉터리마다 따로 판정한다(`apps/api`, `apps/web` …). 팩 규칙의 `paths:` 앞에 그 디렉터리를 붙여 복사한다. 예: `**/controller/**` → `apps/api/**/controller/**`.
- 판정 결과는 `harness.json.stacks.packs`에 `[{ "pack": "kotlin-spring", "root": "apps/api" }, { "pack": "fe/react-vite", "root": "apps/web" }]` 형태로 남긴다. `harness-doctor`가 이 값으로 정합을 본다.

## 팩 구성

프론트 팩은 두 층이다(ADR-032 D1). 스택 층 팩을 고르면 공통 층 `rules/`가 같이 복사된다.

```
fe/                 공통 층. pack.md 없음
  rules/*.md        두 스택 공통 규칙
  ledger/           장부 틀(rules/ 밖에 둔다)
  <스택>/           스택 층(nextjs · react-vite). 팩 id 는 fe/<스택>
    pack.md         검증 명령 후보(실행해서 통과한 것만 verify 로) · test/tdd 제안 · CI 셋업 스텝
    rules/*.md      그 스택 고유 규칙
```

백엔드 팩(`kotlin-spring/` · `nestjs/`)은 다음 판까지 옛 꼴(`<pack>/pack.md` · `<pack>/rules/*.md`)이다. 어느 층이든 `rules/*.md`는 전부 `paths:` 필수이고 파일당 ≈4KB 이하다.

## 옮김표

업그레이드 모드가 이 표로 옛 팩 id와 옛 규칙 자리를 새 자리로 잇는다. 레포 `.claude/rules/`의 파일 이름은 그대로라 레포 사본은 옮기지 않는다. 바뀌는 것은 3방향 diff의 기준 판 · 새 판을 찾는 경로와 `stacks.packs` 값이다. 경로는 `templates/` 기준이다.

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
