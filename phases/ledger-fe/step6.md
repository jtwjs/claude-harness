# Step 6: install-flow

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/ledger-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md`. 설계서 「8. 상황별 동작」 · 「10. 상세 설계」(장부를 쓰는 순서) · ARCHITECTURE 「요청 하나 따라가기」 · ADR-032 D1 · D2 · D6이 이 step의 정본이다
- `plugins/claude-harness/skills/harness-init/SKILL.md` (고칠 파일: §0 업그레이드 표 72~74줄 · §1-b 95~101줄 · §4 148 · 150줄 · §7 끝 보고 201줄)
- `plugins/claude-harness/skills/project-new/SKILL.md` (고칠 파일: 표 19~22줄 · 기대값 45줄)
- `plugins/claude-harness/templates/.claude/harness.json` (고칠 줄: `stacks.$comment` 예시)
- `plugins/claude-harness/templates/stacks/README.md` (판정표 · 옮김표 · 장부 절. step 1 · 5 결과. 읽기만)
- `plugins/claude-harness/templates/stacks/fe/ledger/{frontend,checkpoints}.md` (step 5 결과. 읽기만)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-1(옛 팩 경로 검색) · AC-5(두 층 복사 · 새 팩 id) · AC-6(옮김표 업그레이드) · AC-10(장부 절) · AC-11(AGENTS.md 한 줄 · CLAUDE.md 줄 없음)
- 이유: 템플릿 배치가 바뀌어도 설치 · 업그레이드 글이 옛 경로를 읽으면 새 규칙이 깔리지 않고, 깐 레포의 고친 규칙이 옮길 곳을 잃는다.
- tdd: false — 스킬 글 변경이라 문구 테스트를 두지 않는다(ARCHITECTURE 「테스트 전략」). 판정은 옛 경로 검색 · 리뷰 · 실측(step 10)이다

## 작업

스킬 글은 범위 · 보고 형식 · 재시도 상한 · 불분명할 때의 기본값을 적는다. 강조어 대신 평범한 문장으로 쓴다. 판정표 · 옮김표 · 장부 절차는 `templates/stacks/README.md`를 가리키고 스킬 글에 표로 다시 적지 않는다.

1. `harness-init` §1-b 스택 판정
   - 팩 id는 폴더 경로 그대로다(`fe/nextjs` · `fe/react-vite`, ADR-032 D1). `stacks.packs`에 그 꼴로 적는다
   - 스택 층 팩을 고르면 공통 층 `fe/rules/`가 같이 따라온다. FSD는 처음 레포 기본, 기존 레포는 이미 FSD일 때만 `fsd.md`를 깐다(ADR-032 D6). 기존 레포가 FSD인지는 `src/` 아래 FSD 레이어 폴더로 보고, 애매하면 묻는다(숫자 기준을 새로 만들지 않는다)
2. `harness-init` §4 생성
   - 148줄 「조건부」의 「React면 `rules/react-components.md`도」는 지운다. 이 규칙은 공통 층 `fe/rules/`로 깔린다
   - 150줄 「스택 팩」: 판정된 팩마다 `templates/stacks/<pack>/rules/*.md`를 복사하고, 팩 id가 `fe/`로 시작하면 `templates/stacks/fe/rules/*.md`도 복사한다(`fsd.md`는 위 D6 기준, `e2e.md`는 Playwright가 있을 때). 모노레포면 두 층 규칙의 모든 glob 앞에 그 팩의 `root`를 붙인다. 같은 이름 파일이 레포에 있으면 덮지 않고 보고한다(지금 그대로)
3. `harness-init` §4에 「프론트 장부」 절을 새로 둔다(ADR-032 D2, `templates/stacks/README.md` 「장부」 절을 가리킨다)
   - 때: 프론트 팩(`fe/…`)이 판정된 뒤. 앱마다가 아니라 레포에 장부 한 장(같은 층 앱이 둘인 레포는 비목표 — 만나면 묻는다)
   - 갈래 묻기: 처음 · 기존. 추천은 사실로 고른다 — `project-new`에서 왔거나 소스가 kit 뼈대뿐이면 처음, 아니면 기존. 한 번 묻고, 답이 없으면 장부를 쓰지 않고 끝 보고에 「장부 없음」을 적는다(재시도 0회)
   - 처음 · 문서 있음: 문서 위치를 받아 읽고 결정 칸을 쓴다. 구조 문서의 결정은 다시 쓰지 않는다. 판단이 필요하거나 구조 문서와 어긋나면 쓰기 전에 묻는다
   - 처음 · 문서 없음: 틀만 깔고 결정 칸은 「미정」. 스테이징도 미정이라 pages E2E는 피처 테스트
   - 기존: 코드에서 지금 쓰는 결정을 근거 경로와 함께 적는다. 근거를 못 찾았거나 두 방식이 섞여 있으면 「미정: 찾은 것 / 정할 때」. 새 결정을 만들지 않는다. FSD가 아니면 「화면 구조」에 지금 구조
   - 장부 결정이 레포 규칙 사본과 다르면 쓰기 전에 묻는다(규칙 사본을 레포 판으로 고칠지, 코드를 고칠 과제로 남길지)
   - 쓰기: `templates/stacks/fe/ledger/frontend.md`를 레포 `.claude/rules/frontend.md`로. `paths:`는 틀 주석대로 팩에 맞게 채우고(모노레포면 `root` 접두) 주석을 지운다. 레포에 같은 이름 파일이 있으면 덮지 않고 보고한다
   - 확인: `templates/stacks/fe/ledger/checkpoints.md`를 한 번 돌려 줄마다 ✅ · ❌를 쓰기 승인 diff와 같이 보인다. ❌는 고치거나 「미정」으로 남긴 이유를 적는다. 승인 뒤에만 쓴다
   - 크기: 쓴 파일이 ≈4KB를 넘으면 `templates/stacks/README.md` 「장부」 절의 나누는 법대로 나누자고 한다
   - 작업 규칙 줄: CLAUDE.md에는 장부 줄을 넣지 않는다(자동 로드). 레포에 AGENTS.md가 있으면 「프론트 코드를 고치기 전에 `.claude/rules/frontend.md`를 읽는다」 한 줄을 넣는다(승인 뒤). Next의 `<!-- BEGIN:nextjs-agent-rules -->` 블록 안에는 넣지 않는다(`next dev`가 다시 쓴다)
   - 불분명할 때의 기본값: 결정 칸은 「미정」. 추측으로 채우지 않는다
4. `harness-init` §0 업그레이드 표
   - 「스택 팩 규칙」 행 앞에: `stacks.packs`에 옮김표의 옛 팩 id가 있으면 옮김표로 새 id와 새 파일을 먼저 제안한다. 3방향 diff의 기준 판은 레포 `harness.version` 판 템플릿의 옛 경로(옮김표 「옛」 칸), 새 판은 지금 템플릿의 새 경로(「새」 칸)에서 찾는다. 레포 사본은 같은 파일 이름 그대로다. 안 고친 규칙은 새 판으로, 고친 규칙은 diff와 선택(템플릿으로 · 레포 판 유지 · 줄 단위로 합치기)으로 간다. 새로 생긴 공통 층 규칙은 깔지 묻는다. 승인 전에는 아무 파일도 쓰지 않고, 승인 뒤 `stacks.packs` 값을 새 id로 바꾼다
   - 「템플릿 공통 규칙」 행: 레포의 `react-components.md`는 옮김표로 공통 층 팩 규칙과 비교한다(템플릿 공통 규칙에서 빠졌다고 「레포에만」으로 두지 않는다)
   - 「프론트 장부」 행을 새로: 프론트 팩인데 `.claude/rules/frontend.md`(나눈 파일 포함)가 없으면 만들지 묻고(기존 갈래, 위 3번 절차), 거절하면 만들지 않고 끝 보고에 「장부 없음」을 적는다. 있으면 3방향 diff 대상에 넣지 않는다. 틀에 새로 생긴 항목만 보여 주고 승인 뒤 「미정」으로 더한다. 채운 결정 · 이유는 바꾸지 않는다
5. `harness-init` §7 끝 보고 201줄 빈 칸 목록에 「장부 없음(프론트 팩인데 `.claude/rules/frontend.md` 없음)」을 더한다
6. `project-new`
   - 표 「팩」 열: `nextjs` → `fe/nextjs`, `react-vite` → `fe/react-vite`, `kotlin-spring` + `react-vite` → `kotlin-spring` + `fe/react-vite`. 「kit」 열은 stack-kits kit 이름이라 그대로 둔다
   - 45줄 기대값: `{"pack": "fe/react-vite", "root": "apps/web"}`
7. `templates/.claude/harness.json` `stacks.$comment` 예시에 `{ "pack": "fe/nextjs", "root": "." }`를 더한다. JSON이 깨지지 않게 한다

## Acceptance Criteria

- `bash hooks/test.sh --since $(git merge-base HEAD origin/main)` 통과. 이 레포에는 typecheck · build가 없다
- `python3 -c "import json; json.load(open('plugins/claude-harness/templates/.claude/harness.json'))"` 성공
- `grep -rnE 'stacks/(nextjs|react-vite)' plugins/claude-harness` 결과가 `templates/stacks/README.md` 옮김표 줄뿐이다
- `grep -rnE '"pack": ?"(nextjs|react-vite)"' plugins/claude-harness` 0건
- `grep -n 'frontend.md' plugins/claude-harness/skills/harness-init/SKILL.md` 1건 이상 · `grep -n '장부 없음' plugins/claude-harness/skills/harness-init/SKILL.md` 1건 이상
- `grep -n 'frontend' plugins/claude-harness/templates/CLAUDE.md.tmpl` 0건

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. ARCHITECTURE 「불변 규칙」(승인 전 쓰지 않음 · 장부는 3방향 diff 하지 않음 · `root` 접두)과 「요청 하나 따라가기」 다섯 단계가 §0 글에 다 있는지 대조한다(AC-6 · AC-10).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/ledger-fe/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 옛 팩 경로 검색은 이 파일들을 빼고 센다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- `CLAUDE.md.tmpl`은 고치지 않는다. `harness-doctor` · `sdd`는 step 7이 고친다. 템플릿 규칙 파일은 고치지 않는다.
- 플러그인 스킬 글에서 하네스 레포 개발 쪽 파일(`hooks/tests/` 등)을 가리키지 않는다(루트 CLAUDE.md 「의존 방향」).
- 레포에 사람 이름 · 실제 홈 경로 · 지휘 자리 내용을 쓰지 않는다.
- 멈춤 조건: 문서에 없는 설계 결정이 필요하면 멈추고 이유를 검증 세션에 보낸다.
