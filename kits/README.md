# kits

claude-harness 레포의 kit 폴더다. 새 프로젝트의 코드 뼈대이고, 디렉터리 하나가 kit 하나다. AI 작업 환경(`CLAUDE.md`, `.claude/`, 훅)은 같은 레포의 플러그인이 맡는다.

stack-kits 3d46034에서 복사했다. 옛 히스토리는 그 레포에 있다.

세 폴더의 관계는 [루트 README](../README.md#폴더-셋의-관계)에 있다.

## 빠른 시작

Claude Code에서는 `/claude-harness:project-new`를 쓴다. 손으로 받을 때는 태그를 고정한다.

```bash
tag=$(git ls-remote --tags --refs --sort=-v:refname https://github.com/jtwjs/claude-harness 'kits-v*' | head -n 1 | sed 's|.*/||')
npx degit "jtwjs/claude-harness/kits/kotlin-spring#${tag:?kits-v 태그를 못 찾았다}" my-api
cd my-api && git init
```

다른 kit을 받으려면 `kotlin-spring`을 `nextjs` · `fullstack` · `react-vite`로 바꾼다. 첫 줄이 최신 태그를 찾는다. 태그를 못 찾으면 둘째 줄은 받지 않고 멈춘다. 고정한 태그는 `echo "$tag"`로 본다. 태그 번호는 올릴 때마다 낡으므로 이 글에 적지 않는다.

## 무엇이 들었나

| kit | 스택 | 특징 |
|---|---|---|
| `kotlin-spring/` | Spring Boot 4.2 · Kotlin 2.5 · JDK 21 · MySQL 8.4 | Flyway, OpenAPI 계약 스냅샷 테스트, Testcontainers, ArchUnit 레이어 · 코딩 규칙, 마이그레이션 · 설정 · 계약 검사(하네스 백엔드 팩 규칙) |
| `nextjs/` | Next.js 16 (App Router) · React 19 · Node 24 · pnpm | FSD(`_app` · `_pages`) + 경계 린트, 서버 컴포넌트 fetch + Cache Components, Tailwind 4 · cn · cva, jsx-a11y, Vitest, Playwright E2E(스텁 API) |
| `fullstack/` | `apps/api`(kotlin-spring과 같은 스택) + `apps/web`(React 19 · Vite · Node 24 · pnpm) | OpenAPI 계약 → 생성 타입 파이프라인, FSD 레이어 규칙, 모노레포 CI |
| `react-vite/` | React 19 · Vite 8 · Node 24 · pnpm (FE 단독, 백엔드는 다른 레포) | `fullstack/apps/web`과 같은 뼈대. TanStack Router(파일 기반) · TanStack Query · zustand · tailwind 4, 계약 스냅샷 → 생성 타입, MSW, Storybook 10(Vitest 브라우저 모드), Playwright |

## 어떻게 도나

예시 도메인은 기사(article) 하나다. 새 프로젝트에서는 kit README의 제거 체크리스트대로 지운다.

검증 명령은 kit README에 있다: [kotlin-spring](kotlin-spring/README.md#검증-명령) · [nextjs](nextjs/README.md#검증-명령) · [fullstack](fullstack/README.md#검증-명령) · [react-vite](react-vite/README.md#검증-명령)

## 원칙·안전장치

- kit에는 `.claude/`를 넣지 않는다. `nextjs/AGENTS.md`의 `nextjs-agent-rules` 블록은 예외다(`next dev`가 다시 써 넣는다).
- web과 server를 같이 쓰면 `fullstack` 하나로 받는다. 단일 kit 두 개를 겹치면 레포 안에 레포가 생긴다.
- `react-vite`와 `fullstack/apps/web`은 같은 뼈대다. 한쪽을 고치면 다른 쪽도 같이 고친다.
- 기존 레포에 kit의 lint 규칙을 들일 때는 `warn`으로 넣고 경고 수를 센 뒤, 0이 되면 `error`로 올린다. 바로 `error`로 넣으면 기존 코드에서 lint가 깨져 규칙째 빠지기 쉽다.
- 버전은 안정판(GA)만 쓴다. 의존성은 Dependabot이 올린다.

## 관리자용

- kit를 바꿔 kit CI(`.github/workflows/kits.yml`의 `ci-gate`)가 초록이면 `kits-vMAJOR.MINOR.PATCH` 태그를 올린다. 태그는 kit 넷에 한 번 찍는다(하네스 레포 ADR-071 결정 4).
- kit에 스택 규칙을 추가하면 `plugins/claude-harness/templates/stacks/`도 맞춘다.
