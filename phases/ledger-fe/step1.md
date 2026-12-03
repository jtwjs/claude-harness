# Step 1: fe-layout

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」 step 1 행과 옮김표 꼴 줄이 이 step의 정본이다)
- `plugins/claude-harness/templates/stacks/README.md` (고칠 파일)
- `plugins/claude-harness/templates/stacks/nextjs/**` · `plugins/claude-harness/templates/stacks/react-vite/**` (옮길 폴더)
- `plugins/claude-harness/templates/.claude/rules/react-components.md` (옮길 파일)
- `hooks/tests/stack-packs.sh` (검증 세션이 쓴 테스트. 고치지 않는다)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-1(폴더), AC-2(`paths:` · 이름 겹침), AC-7(옮김표 · 판정표)
- 이유: 규칙 글을 고치기 전에 두 층 폴더 배치와 옮김표를 먼저 굳힌다. 옮김표가 가리키는 파일이 없으면 이미 깐 레포가 업그레이드 때 고친 규칙의 옮길 곳을 잃는다.

## 작업

경로는 모두 `plugins/claude-harness/templates/` 아래다. 파일은 `git mv`로 옮겨 이력을 잇는다. 규칙 본문은 이 step에서 고치지 않는다(아래 3번의 `e2e.md` 합치기와 머리 줄만 예외).

1. 폴더를 옮긴다.
   - `stacks/nextjs/` → `stacks/fe/nextjs/`, `stacks/react-vite/` → `stacks/fe/react-vite/`
   - `stacks/fe/react-vite/rules/fsd.md` · `testing-fe.md` → `stacks/fe/rules/`
   - `.claude/rules/react-components.md` → `stacks/fe/rules/react-components.md`
2. 스택 층에 남는 규칙: `stacks/fe/nextjs/rules/nextjs.md` · `stacks/fe/react-vite/rules/bundle.md`. 스택 층 `rules/`가 비지 않는다.
3. `e2e.md` 두 벌을 `stacks/fe/rules/e2e.md` 한 벌로 합친다.
   - react-vite 판을 `git mv` 하고, nextjs 판에만 있는 줄을 `[Next]` 표시로 넣고 nextjs 판은 `git rm` 한다. react-vite 고유 줄의 `[Vite]` 표시는 그대로 둔다.
   - 두 판의 다른 줄(설계 세션이 diff로 확인한 것): 머리 인용 줄 · `e2e/pom` 이름 설명(「화면 이름과 맞춤」 vs 「FSD `pages` 이름과 맞춤」) · URL glob 줄의 개발 서버 설명 · Next 개발 서버 미실측 줄 · Next 서버 컴포넌트 fetch 줄 · 「에러 바운더리가 없으면」 · `--port`. 어느 판의 줄도 잃지 않는다.
   - 머리 인용 줄은 「두 스택 공통이다. `[Next]` · `[Vite]` 표시가 그 스택 고유다」로 바꾼다. `paths:`는 두 판이 같아서 그대로 둔다.
4. `stacks/README.md`를 고친다.
   - 판정표 「팩」 열: `nextjs/` → `fe/nextjs`, `react-vite/` → `fe/react-vite`. 비고 칸의 「`rules/{typescript,functional-programming,react-components}.md`」는 `react-components.md`가 공통 층으로 갔으니 「TS 조건부 두 파일(`typescript` · `functional-programming`) + 공통 층 `fe/rules/`」로 맞춘다. `fsd.md` 비고는 「처음 레포는 기본, 기존 레포는 FSD일 때만(ADR-032 D6)」으로 바꾼다.
   - `stacks.packs` 예시에 `{ "pack": "fe/react-vite", "root": "apps/web" }`를 더한다.
   - 「팩 구성」 절을 두 층으로 쓴다: 공통 층 `fe/`(`rules/*.md` 두 스택 공통 · `ledger/` 장부 틀, `pack.md` 없음) · 스택 층 `fe/<스택>/`(`pack.md` · `rules/*.md`). 스택 층 팩을 고르면 공통 층 `rules/`가 같이 복사된다. 백엔드 팩(`kotlin-spring/` · `nestjs/`)은 다음 판까지 옛 꼴이다. `ledger/`는 step 5가 만든다 — 이 step에서는 구성 그림에 이름만 적는다.
   - 「옮김표」 절을 새로 둔다. 표 꼴은 정확히 `| 종류 | 옛 | 새 |`이고, 경로는 `templates/` 기준 백틱 경로다. 행:
     - `팩 id` · `` `nextjs` `` · `` `fe/nextjs` ``
     - `팩 id` · `` `react-vite` `` · `` `fe/react-vite` ``
     - `규칙` · `` `stacks/nextjs/rules/nextjs.md` `` · `` `stacks/fe/nextjs/rules/nextjs.md` ``
     - `규칙` · `` `stacks/nextjs/rules/e2e.md` `` · `` `stacks/fe/rules/e2e.md` ``
     - `규칙` · `` `stacks/react-vite/rules/e2e.md` `` · `` `stacks/fe/rules/e2e.md` ``
     - `규칙` · `` `stacks/react-vite/rules/fsd.md` `` · `` `stacks/fe/rules/fsd.md` ``
     - `규칙` · `` `stacks/react-vite/rules/testing-fe.md` `` · `` `stacks/fe/rules/testing-fe.md` ``
     - `규칙` · `` `stacks/react-vite/rules/bundle.md` `` · `` `stacks/fe/react-vite/rules/bundle.md` ``
     - `규칙` · `` `.claude/rules/react-components.md` `` · `` `stacks/fe/rules/react-components.md` ``
   - 옮김표 위에 한두 줄: 업그레이드 모드가 이 표로 옛 팩 id와 옛 규칙 자리를 새 자리로 잇는다. 레포 `.claude/rules/`의 파일 이름은 그대로라 레포 사본은 옮기지 않는다. 바뀌는 것은 3방향 diff의 기준 판 · 새 판을 찾는 경로와 `stacks.packs` 값이다.
5. 두 `pack.md` 「복사할 규칙」 줄과 머리 줄을 두 층에 맞춘다.
   - react-vite: 이 팩 `rules/bundle.md` + 공통 층 `fe/rules/` 전부(`fsd.md`는 ADR-032 D6 기준, `e2e.md`는 Playwright가 있을 때) + TS 조건부 두 파일
   - nextjs: 이 팩 `rules/nextjs.md` + 공통 층 `fe/rules/` 전부(같은 조건) + TS 조건부 두 파일. 머리 줄의 `react-components` 언급도 공통 층으로 맞춘다
   - 검증 명령 후보 · tdd 제안 · CI 셋업은 이 step에서 고치지 않는다(step 4)
6. `docs/ledger-2026-12-03/RULE-MAP.md`를 새로 만든다. 표 `| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |`. 이 step 몫은 옮긴 파일 일곱(바뀐 것: 「없음(옮김)」)과 `e2e.md` 합치기 줄(바뀐 것: 머리 줄 · `[Next]` 표시 줄, 근거: 설계서 「6. 목표와 비목표」 첫 줄)이다. 뒤 step이 같은 표에 행을 더한다.

강조어 · 굵은 글씨 남발 대신 평범한 문장으로 쓴다. ADR이 정한 것은 값을 옮겨 적지 말고 `ADR-032 Dn`을 가리킨다.

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과(`stack-packs` 포함). 이 레포에는 typecheck · build가 없다
- `git status`에서 옮긴 파일이 이름 바꾸기(renamed)로 보인다(`git mv`)
- `wc -c plugins/claude-harness/templates/stacks/fe/rules/e2e.md`가 4096바이트 안팎이다. 넘으면 바이트를 끝 메시지에 적는다
- 엣지 5축:
  - 빈 값·경계: `sp-judge-table-packs`(판정표의 팩마다 `pack.md` · `rules/`, 프론트는 `fe/nextjs` · `fe/react-vite`, `(팩 없음)` 행은 건너뜀)
  - 비정상 입력: `sp-paths-frontmatter`(`fe/` 아래 규칙 파일이 1개 이상이고 모두 `paths:`가 있다)
  - 실패 경로: `sp-move-map-targets`(옮김표의 새 경로 · 새 팩 id 폴더가 다 있다) · `sp-move-map-old-complete`(옛 팩 id 둘과 옛 규칙 경로 일곱이 옮김표에 다 있다)
  - 상태 전이: `sp-old-folders-gone`(옛 `stacks/nextjs` · `stacks/react-vite` · `.claude/rules/react-components.md`가 없다)
  - 동시성: 해당 없음: 정적 파일 검사다
  - 그 밖: `sp-name-unique`(스택 층마다 템플릿 공통 규칙 · `fe/rules` · 그 스택 규칙의 파일 이름이 겹치지 않는다)

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. `docs/ledger-2026-12-03/ARCHITECTURE.md` 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 옛 팩 이름 검색은 이 파일들을 빼고 센다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 스킬 글(`skills/**`)은 이 step에서 고치지 않는다(step 6 · 7). 백엔드 팩(`kotlin-spring/` · `nestjs/`)은 옮기지 않는다.
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
