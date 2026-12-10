# Step 5: install-flow

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「8. 상황별 동작」 · 「10. 상세 설계」 · 「설계 결정이 아니라 이 세션이 정한 것」과 `ARCHITECTURE.md` 「요청 하나 따라가기」가 정본이다)
- `plugins/claude-harness/skills/harness-init/SKILL.md` (고칠 파일. 2141362 기준 88-93줄 업그레이드 표 · 116-123줄 §1-b · 173-185줄 §4 스택 팩 · 프론트 장부 절 · 238줄 끝 보고)
- `plugins/claude-harness/skills/project-new/SKILL.md` (19-22줄 kit 표 · 45줄 `stacks.packs` 예)
- `plugins/claude-harness/templates/.claude/harness.json` (10줄 `stacks` `$comment`)
- `plugins/claude-harness/templates/stacks/README.md` (step 1 · 2 · 4가 고친 판정표 · 장부 절 · 옮김표)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-6(장부 갈래 · 절차 · AGENTS.md 줄 · 배우는 칸 주석 지우기), AC-7(업그레이드: 옛 팩 id · 공통 층 찾기 · 갈라진 파일)
- 이유: 새 배치를 실제로 까는 글이다. 이 글이 옛 경로를 말하면 새 레포에 빈 팩이 깔린다.
- tdd: false — 스킬 글 변경이고 실행 코드가 없다. 대조와 step 7 실측으로 본다.

## 작업

1. `harness-init/SKILL.md` 업그레이드 표:
   - 「옛 프론트 팩 id」 행 → 「옛 팩 id」: 옮김표의 옛 팩 id(프론트 · 백엔드)에 걸린다. 한 옛 규칙이 두 행이면 같은 이름 행이 3방향 diff 짝이고 다른 이름 행은 새로 깔지 묻는다. 스택 파일로 옮겨 간 줄은 「스택 파일로 옮김」 표시를 달고, 「레포 판 유지」를 고르면 그 줄이 두 파일에 겹칠 수 있다고 알린다(ADR-052 D3). 새로 생긴 공통 층 규칙(`fe/rules/` · `be/rules/`)은 깔지 묻는다
   - 「스택 팩 규칙」 행: 「팩 id가 `fe/`로 시작하면 공통 층 `stacks/fe/rules/*.md`도」 → 「팩 id 첫 마디 층(`fe` · `be`)의 공통 층 `stacks/<층>/rules/*.md`도」
   - 「프론트 장부」 행 → 「장부」: 프론트 팩이면 `frontend*.md`, 백엔드 팩이면 `backend*.md`. 없으면 만들지 묻고, 있으면 3방향 diff 하지 않고 틀에 새로 생긴 항목만 🙋 승인 뒤 「미정」으로 더한다. 틀 경로는 `fe/ledger/` · `be/ledger/`
2. §1-b: 팩 id 예에 `be/kotlin-spring` · `be/nestjs`를 더한다. 「스택 층 팩을 고르면 공통 층이 같이 따라온다」 줄을 두 층으로(`be/rules/`는 조건 없이 다)
3. §4 「스택 팩」: 공통 층 복사 문장을 두 층으로 바꾼다(`fe/` 조건 그대로, `be/`는 `be/rules/*.md` 전부). `paths:` `root` 접두 예에 백엔드 공통 규칙 한 줄
4. §4 「프론트 장부」 절 → 「장부」 절. 두 층이 같은 절차를 쓰고 층마다 다른 곳만 따로 적는다:
   - 갈래는 레포마다 한 번 묻는다(모노레포면 두 장부에 같이)
   - 층마다 틀: 프론트 `fe/ledger/frontend.md` → 레포 `.claude/rules/frontend.md`, 백엔드 `be/ledger/backend.md` · `backend-data.md` · `backend-ops.md` → 같은 이름
   - 처음 · 문서 없음: 프론트는 지금 줄 그대로(스테이징 미정 → 피처 테스트), 백엔드는 틀만 깔고 「미정」
   - 기존: 프론트 FSD 줄은 그대로, 백엔드는 스키마 정본 자리(마이그레이션 경로)를 코드에서 찾아 적는다
   - 해당 없는 묶음은 제목 한 줄로 줄인다. 「미정」 항목을 물을 때 틀의 배우는 칸 줄을 같이 보인다. 레포 사본을 쓸 때 배우는 칸 주석 블록을 지운다
   - 확인: 층마다 `checkpoints.md`를 돌린다. 다 쓴 뒤 `stacks/ledger-lenses.md`로 빠진 관점이 없는지 한 번 본다
   - AGENTS.md 줄: 백엔드면 「백엔드 코드를 고치기 전에 `.claude/rules/backend*.md`를 읽는다」 한 줄(🙋 승인 뒤). CLAUDE.md에는 넣지 않는다
   - 크기 · 같은 이름 파일 · 규칙 사본과 다를 때 줄은 지금 그대로 두 층에 건다
5. 끝 보고 빈 칸 줄: 「장부 없음(프론트 팩인데 `frontend.md` 없음)」 → 층마다(`frontend*.md` · `backend*.md`)
6. `project-new/SKILL.md`: kit 표 「팩」 열과 `stacks.packs` 예의 `kotlin-spring` → `be/kotlin-spring`
7. `templates/.claude/harness.json` `stacks` `$comment` 예의 `kotlin-spring` → `be/kotlin-spring`
8. 끝나면 옛 팩 id grep을 돌린다. 결과가 옮김표 「옛」 칸과 `pack.md` 밖에서 0이어야 한다(stack-kits kit 이름 `kotlin-spring`은 kit 이름이라 남는다 — kit 이름 칸인지 팩 id 칸인지 보고 가른다). 결과를 보고에 붙인다
   ```bash
   grep -rn -E 'kotlin-spring|nestjs' plugins/ | grep -v -E 'be/kotlin-spring|be/nestjs'
   ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 위 1~7이 글에 있다. 옛 팩 id grep 결과가 옮김표 · kit 이름 칸뿐이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 grep을 실행한다. 구현 세션은 테스트를 돌리지 않는다(grep은 돌려도 된다).
2. `ARCHITECTURE.md` 「요청 하나 따라가기」 다섯 단계가 업그레이드 글로 그대로 따라 가지는지 대조한다.
3. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다). step 파일의 「ADR-052 Dn」은 줄인 표기다.
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `docs/changes/` · `phases/*/`)은 옛 팩 이름이 있어도 고치지 않는다. grep도 이 경로를 빼고 센다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- `harness-doctor` · `sdd` 글은 이 step에서 고치지 않는다(step 6). 템플릿 파일은 고치지 않는다.
