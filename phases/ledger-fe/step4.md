# Step 4: stack-layers

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`. 설계서 「맥락」 공식 문서 사실 · 질문 재료 5(「기본」 줄) · 「이 세션이 정한 것」의 Next FSD 자리 · tdd 제안 글자 줄이 이 step의 정본이다
- `plugins/claude-harness/templates/stacks/fe/nextjs/{pack.md,rules/nextjs.md}` · `plugins/claude-harness/templates/stacks/fe/react-vite/{pack.md,rules/bundle.md}` (고칠 파일)
- `plugins/claude-harness/templates/stacks/fe/rules/{fsd,testing-fe}.md` (step 2 · 3 결과. 같은 말을 하는지 보기만 한다)
- `plugins/claude-harness/hooks/tdd-guard.sh` 48~54줄 (`fnmatch`. 고치지 않는다)
- `docs/ledger-2026-12-03/RULE-MAP.md` (행을 더할 파일)

## 의도

- 채우는 수용 조건: AC-2 · AC-4(최신 안정판 「기본」 줄 · Next 16) · AC-19(두 `pack.md` tdd 제안)
- 이유: 스택 층이 낡은 Next 규칙과 넓은 tdd 제안을 갖고 있으면 공통 층 규칙과 반대 말을 한다.
- tdd: false — 규칙 · `pack.md` 글 변경이라 문구 테스트를 두지 않는다(ARCHITECTURE 「테스트 전략」). 배치는 step 1 테스트(`stack-packs`)가 계속 본다

## 작업

버전 · 날짜 · 출처는 설계서 질문 재료 5 표를 그대로 쓴다(새로 웹을 읽지 않는다). 「기본」 줄만 넣는다(질문 13). 「장부(기존)」 표시 줄은 「새 레포 기본, 기존 레포는 장부 항목으로 정한다」로 적는다. 「넣지 않음」 줄은 넣지 않는다.

1. `fe/nextjs/rules/nextjs.md`
   - `paths:`에 `"proxy.ts"` · `"src/proxy.ts"`를 더한다. `middleware.ts` 항목은 남긴다(옛 레포)
   - 「Next 16」 절: `proxy.ts`가 `middleware.ts` 자리를 잇는다(deprecated) · `params` · `searchParams`는 await · 캐시 모델(기본 동적, `cacheComponents: true` + `'use cache'`로 명시한 것만 캐시. 새 레포 기본, 기존 레포는 장부 「캐시」 항목. 앱 전체 전환이라 국소 변경과 같은 PR에 섞지 않는다) · `revalidateTag(tag, profile)` 2인자 · Server Action은 `updateTag` · `images.remotePatterns` · Turbopack 기본(webpack 설정이 있으면 보고) · `typedRoutes: true` · `reactCompiler: true`(react-hooks lint를 먼저 켜고 위반을 고친 뒤, 새 레포 기본 · 기존은 장부)
   - 「Next에서 FSD를 쓸 때」 절(ADR-032 D6): 라우트 폴더는 루트 `app/`, `page.tsx` · `layout.tsx`는 `src/pages/<화면>`을 불러 조립만 한다. FSD 레이어는 `src/`. 루트에 `app`이 있으면 `src/app` · `src/pages`는 라우터가 무시한다. `proxy.ts` 자리(루트 · `src/`)는 공식 문서 두 쪽이 달라 「확인 필요」로 적는다. 실제 Next를 설치해 확인하지 않는다(이 트랙은 헤드리스 실행을 하지 않는다)
   - 「테스트」 줄: async 서버 컴포넌트는 Vitest로 렌더하지 않고 E2E로 본다(`fe/rules/testing-fe.md`를 가리킨다)
   - 18줄의 「설치된 버전 문서 확인」 줄은 둔다
   - 끝에 「린트가 막는 것 · 못 막는 것」 절: nextjs kit은 `eslint-config-next`만 쓰고 FSD 린트가 없다(c761456). FSD 린트는 넘김 목록 항목이다
   - 크기 ≈4KB. 4096바이트를 넘으면 바이트와 이유를 끝 메시지에 적는다
2. `fe/nextjs/pack.md`
   - 「test · tdd」: FSD 레포의 include 제안 `src/entities/*/model/*` · `src/shared/lib/*`, exclude 제안에 `*/use-*.ts`를 더한다(ADR-032 D4). 모노레포면 앞에 `root`. FSD가 아닌 기존 레포는 장부 「화면 구조」에 적은 도메인 계산 · 범용 유틸 자리를 제안으로 쓰고 묻는다. `src/**/*.server.ts` 제안은 뺀다. `tdd-guard`는 `fnmatch`라 `*` 하나가 깊은 폴더까지 잡는다는 한 줄을 둔다
   - 최신 판 한 줄: Next 16.5(2026-12-02 확인). Node 버전 줄은 `.nvmrc` 기준 그대로
3. `fe/react-vite/pack.md`
   - 「test · tdd」: 위 2번과 같은 include · exclude 제안. 지금 exclude의 `src/main.tsx` · `src/app/**` · `**/ui/**` · `**/*.stories.tsx` · `**/generated*`는 둔다
   - 「기본」 줄: Vite 8(Rolldown 기본) · `@vitejs/plugin-react` v6 · Node 22.12 이상(`.nvmrc`, Vitest 5 요구) · `resolve.tsconfigPaths: true` · React Compiler(lint 먼저, 새 레포 기본 · 기존은 장부) · `eslint-plugin-react-hooks` recommended(flat) · Vitest 5(`clearMocks` 기본 true · 기다리지 않은 `resolves` · `rejects`는 실패) · Storybook 11 + `@storybook/addon-vitest`(test-runner는 11과 호환되지 않는다). 확인한 버전(Vite 8.4.1 · Vitest 5.1.2 · Storybook 11.0.1 · React 19.3)을 같이 적는다
4. `fe/react-vite/rules/bundle.md`: Vite 8에서 바뀌는 말이 있으면 맞춘다(번들러 이름 등). 실측 줄(435 kB → 792 kB)은 둔다
5. `RULE-MAP.md`에 이 step 행을 더한다. 근거 칸은 「질문 재료 5」 · 「ADR-032 D4」 · 「ADR-032 D6」이다

nextjs 팩 공통 줄(공통 TS 규칙 · Next 공식 문서 주소)은 그대로 둔다. 강조어 대신 평범한 문장으로 쓴다.

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과(`stack-packs` 포함). 이 레포에는 typecheck · build가 없다
- `head -3 plugins/claude-harness/templates/stacks/fe/nextjs/rules/nextjs.md`에 `proxy.ts`가 있다
- `grep -rn 'server\.ts' plugins/claude-harness/templates/stacks/fe/nextjs/pack.md` 0건
- `grep -n 'use-\*' plugins/claude-harness/templates/stacks/fe/{nextjs,react-vite}/pack.md` 파일마다 1건 이상
- `grep -rn 'experimental\.' plugins/claude-harness/templates/stacks/fe/` 0건

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 두 `pack.md` tdd 제안 · `fe/rules/testing-fe.md` 짝 테스트 강제 줄 · `templates/.claude/rules/testing.md` §0이 같은 대상을 가리키는지 대조한다(AC-19). `RULE-MAP.md`로 옛 줄 자리를 대조한다(AC-2).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 웹을 새로 읽지 않는다(설계서 질문 재료 5가 정본). 패키지를 설치하거나 Next · Vite를 실행하지 않는다. stack-kits는 고치지 않는다.
- 실험 기능(`experimental.*` · Vite Full Bundle Mode · Rust React Compiler 등)을 기본 줄에 넣지 않는다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
