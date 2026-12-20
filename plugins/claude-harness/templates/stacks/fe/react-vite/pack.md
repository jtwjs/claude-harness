# react-vite 팩 (`fe/react-vite`)

TS 프로젝트이므로 기존 조건부 규칙 `rules/{typescript,functional-programming}.md`와 공통 층 `fe/rules/`도 같이 복사한다. 이 팩은 그 위에 Vite + React SPA 전용만 더한다.

## 판정

- `vite.config.*`가 있고 `package.json` dependencies에 `react`가 있다
- **`next`가 없다** — 있으면 `nextjs` 팩이다
- 코드 뼈대는 kit 레포의 단독 `react-vite` kit(FE만) 또는 `fullstack` kit의 `apps/web`(같은 뼈대 — 두 곳을 같이 고친다). ESLint 설정(FSD 경계 · 인라인 핸들러 · 300줄)의 정본은 kit의 `eslint.config.*`이고, 공통 층 `fe/rules/fsd.md`는 판정만 옮긴다

## 검증 명령 후보 — 하나씩 실행해 통과한 것만 `verify`에

스크립트 이름은 kit `apps/web/package.json`과 kit README 검증 표가 정본이다(하네스 레포 `kits/react-vite` 실측: `format:check` · `lint`=`eslint .` · `typecheck`=`tsr generate && tsc --noEmit` · `test`=`vitest run --project unit` · `build`=`vite build`, 다섯을 묶은 `verify`. 스토리 play는 `test:stories`(`--changed`) · `test:stories:all`로 따로 돈다).

| 키 | 후보 (위에서부터 시도) | 비고 |
|---|---|---|
| format | `<pm> format:check` · `<pm> exec prettier --check .` | 읽기 전용만 |
| lint | `<pm> lint` · `<pm> exec eslint .` | FSD 경계도 여기서 막힌다 |
| typecheck | `<pm> typecheck` · `<pm> exec tsc --noEmit` · `<pm> exec tsc -b --noEmit` | kit은 단일 tsconfig라 `tsc --noEmit`. `create-vite` 기본 템플릿은 project references라 `-b`가 필요하다 |
| test | `<pm> test` (보통 `vitest run`) | E2E(Playwright)는 verify에 넣지 않고 CI 별도 잡으로 |
| build | `<pm> build` | 번들 크기 경고(500 kB)를 보고 `rules/bundle.md` |

- 계약 생성 타입(openapi-typescript)을 쓰면 CI에 "재생성 → `git diff --exit-code`" 스텝을 test 앞에 둔다. 재생성 명령은 kit의 `<pm> gen:api`(= `openapi-typescript ../api/contracts/openapi.json -o src/shared/api/generated.ts`), 검사는 `<pm> gen:api && git diff --exit-code src/shared/api/generated.ts`. 생성물은 손으로 고치지 않는다.
- `<pm>`은 lock 파일로 정한다(nextjs 팩과 같다).

## test · tdd

- `test.runner`: `vitest`.
- FSD 레포의 `tdd.include` 제안: `src/entities/*/model/*`, `src/shared/lib/*`(하네스 레포 ADR-032 D4). 모노레포면 앞에 `root`를 붙인다
- FSD가 아닌 기존 레포는 장부 「화면 구조」에 적은 도메인 계산 · 범용 유틸 자리를 제안으로 쓰고 묻는다
- `tdd-guard`는 `fnmatch`로 맞춰서 `*` 하나가 `/`를 넘어 깊은 폴더까지 잡는다
- `tdd.exclude` 제안: `*/use-*.ts`(훅은 통합 테스트가 맡는다), `src/main.tsx`, `src/app/**`, `**/ui/**`, `**/*.stories.tsx`, `**/generated*` — 조립 · 표시 · 생성물은 화면 통합 테스트가 커버한다.

## 기본 설정 (새 레포)

확인한 버전: Vite 8.4.1 · Vitest 5.1.2 · Storybook 11.0.1 · React 19.3(2026-12-03 확인). 「새 레포 기본」 줄은 기존 레포에서 장부 항목으로 정한다.

- Vite 8(Rolldown이 기본 번들러) · `@vitejs/plugin-react` v6
- Node 22.12 이상(`.nvmrc`). Vitest 5가 요구한다
- `resolve.tsconfigPaths: true`: FSD의 `@/` 별칭을 플러그인 없이 쓴다
- React Compiler: react-hooks lint를 먼저 켜고 위반을 고친 뒤 켠다(새 레포 기본, 기존 레포는 장부)
- `eslint-plugin-react-hooks` recommended(flat): 컴파일러 규칙이 들어 있어 Rules of React 위반을 먼저 잡는다
- Vitest 5: `clearMocks`가 기본 true다. 기다리지 않은 `resolves` · `rejects`는 실패한다
- Storybook 11 + `@storybook/addon-vitest`: test-runner는 11과 호환되지 않는다

## CI 셋업 스텝 (`{{SETUP_STEPS}}` 자리, pnpm 예)

```yaml
      - uses: pnpm/action-setup@v4
        with: { package_json_file: <root>/package.json }
      - uses: actions/setup-node@v4
        with:
          node-version-file: <root>/.nvmrc
          cache: pnpm
          cache-dependency-path: <root>/pnpm-lock.yaml
      - run: pnpm install --frozen-lockfile
```

`<root>`는 `stacks.packs[].root`. 앱별 레포면 잡에 `defaults.run.working-directory: <root>`.

## 복사할 규칙

이 팩 `rules/bundle.md` + 공통 층 `fe/rules/` 전부(`fsd.md`는 하네스 레포 ADR-032 D6 기준, `e2e.md`는 Playwright가 있을 때) + 기존 TS 조건부 두 파일 + `fe/references/`의 설명 파일(`fsd-layout.md`는 `fsd.md`를 깔 때만)
