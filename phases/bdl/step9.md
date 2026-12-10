# Step 9: ledger-size

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/ADR.md` D6(정본) · `DESIGN-DOC.md` 「9. 열린 질문」 질문 8
- `phases/bdl/index.json` step 7 · 8 요약
- 고칠 파일: `plugins/claude-harness/templates/stacks/be/ledger/{backend,backend-data,backend-ops}.md` · `fe/ledger/frontend.md` · `plugins/claude-harness/skills/harness-init/SKILL.md` 「장부」 절 · `plugins/claude-harness/templates/stacks/README.md` 「장부」 절
- 참고(고치지 않음): `stacks/be/rules/{api,db,service}.md` 2줄 `paths:` — 장마다 `paths:`를 같은 꼴로 쓴다

## 의도

- 채운 백엔드 장부 세 장이 같은 `paths:`라 Kotlin 파일 하나에 세 장이 다 실린다(실측 합 28424바이트). 장마다 `paths:`를 좁혀 이번 변경이 닿는 장만 실리게 하고, 적는 법을 조여 칸을 짧게 한다(ADR-052 D6)
- 채우는 수용 조건: AC-4 · AC-6 · AC-10 보강
- tdd: false — 템플릿 · 스킬 글 변경이다

## 작업

1. 백엔드 틀 세 장 frontmatter의 `paths:` 값과 주석을 장마다 바꾼다. 주석 둘째 줄의 팩별 값도 장마다 쓴다. 시작 값(공통 규칙 `paths:`와 같은 꼴, 고쳐도 된다):
   - `backend.md`(API · 보안): Kotlin `**/controller/**` · `**/presentation/**` · `**/security/**` · `**/auth/**` · `**/*Controller.kt` · `**/*Dto.kt` · `**/*Filter.kt` / Nest `**/*.controller.ts` · `**/*.dto.ts` · `**/*.guard.ts` · `**/*.interceptor.ts` · `**/auth/**`
   - `backend-data.md`(마이그레이션 · 저장소): Kotlin `**/entity/**` · `**/repository/**` · `**/*Repository.kt` · `**/*Entity.kt` · `**/db/migration/**` / Nest `**/*.entity.ts` · `**/*.repository.ts` · `**/migrations/**`
   - `backend-ops.md`(설정 · 워커 · 테스트): Kotlin `**/config/**` · `**/worker/**` · `**/scheduler/**` · `**/listener/**` · `**/*Worker.kt` · `**/*Scheduler.kt` · `**/resources/application*.yml` · `src/test/**` / Nest `**/config/**` · `**/*.processor.ts` · `**/*.scheduler.ts` · `test/**` · `**/*.spec.ts`
2. 네 틀(백엔드 셋 · `frontend.md`) 「적는 법」의 「기존 레포에서 읽은 결정에는 근거 경로를 붙인다」를 같은 글자로 바꾼다: 근거는 칸마다 경로 하나, 긴 접두는 파일 머리 한 줄로 줄인다, 이유는 한 문장. 네 파일 문장은 글자까지 같다
3. `harness-init/SKILL.md` 「장부」 절:
   - 7번 쓰기: `paths:`는 장마다 틀 주석 값으로 채운다. 기존 레포면 장마다 그 장 묶음이 다루는 파일(API · 보안 / 마이그레이션 · 저장소 / 설정 · 워커 · 테스트)이 실제로 걸리는지 파일로 보고, 안 걸리면 레포 폴더 이름으로 glob을 고친다
   - 9번 크기: 백엔드는 ≈4KB를 넘어도 더 나누지 않고 끝 보고에 장마다 바이트를 적는다. 프론트는 지금 줄 그대로
4. `stacks/README.md` 「장부」 절 나누기 줄의 백엔드 문장에 「장마다 `paths:`가 다르고, 넘어도 더 나누지 않고 바이트를 보고한다(하네스 레포 ADR-052 D6)」를 더한다
5. 레포 사본 꼴 바이트(배우는 칸 주석과 frontmatter `#` 주석 줄을 뺀 값)를 네 틀마다 재서 보고한다. 백엔드 세 장은 4096 아래여야 한다. 넘으면 그 장 항목 이름을 뜻 그대로 줄이고, 그래도 넘으면 멈추고 알린다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1~4가 글에 있고 세 장 `paths:`가 서로 다르다. 검증 세션이 step 7과 같은 복사본으로 새 맥락 에이전트를 다시 돌려 장마다 바이트와 「Kotlin 파일 하나 고칠 때 실리는 합」을 잰다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 실측 대상 레포의 이름 · 경로 · 내용을 쓰지 않는다. 공통 규칙(`be/rules/*.md`)은 고치지 않는다.
