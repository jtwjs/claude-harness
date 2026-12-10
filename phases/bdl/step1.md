# Step 1: be-layout

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「질문 재료 2. 규칙 줄 나누기 초안」과 「10. 상세 설계」가 이 step의 정본이다)
- `plugins/claude-harness/templates/stacks/README.md` (고칠 파일. 프론트 판 옮김표 꼴을 따른다)
- `plugins/claude-harness/templates/stacks/kotlin-spring/**` · `plugins/claude-harness/templates/stacks/nestjs/**` (옮기고 나눌 파일)
- `plugins/claude-harness/templates/stacks/fe/rules/e2e.md` (두 스택 공통 규칙 글의 꼴 예시)
- `docs/ledger-2026-12-03/RULE-MAP.md` (줄 지도 표 꼴 예시)
- `hooks/tests/stack-packs.sh` (검증 세션이 쓴 테스트. 고치지 않는다)
- `plugins/claude-harness/docs/principles/write-for-agents.md`

## 의도

- 채우는 수용 조건: AC-1(옛 폴더 없음 · 새 팩), AC-2(옮김표), AC-3(이름 겹침), AC-5(줄을 잃지 않음 · ≈4KB · `paths:`)
- 이유: 장부 · 스킬 글을 고치기 전에 백엔드 두 층 배치와 옮김표를 먼저 굳힌다. 옮김표가 가리키는 파일이 없으면 이미 깐 레포가 업그레이드 때 고친 규칙의 옮길 곳을 잃는다.

## 작업

경로는 모두 `plugins/claude-harness/templates/` 아래다. 파일은 `git mv`로 옮겨 이력을 잇는다.

1. 폴더를 옮긴다: `stacks/kotlin-spring/` → `stacks/be/kotlin-spring/`, `stacks/nestjs/` → `stacks/be/nestjs/`. 옛 폴더는 남기지 않는다.
2. 두 스택 공통 줄을 공통 층 `stacks/be/rules/`로 올린다(ADR-052 D2). 파일 넷: `api.md` · `db.md` · `domain.md` · `service.md`. 같은 이름의 옛 파일을 `git mv`로 옮긴 뒤 스택 고유 줄을 덜어 내는 순서로 한다(이력이 공통 파일 쪽으로 잇는다).
   - 어느 줄이 어디로 가는지는 설계서 「질문 재료 2」 표가 정본이다. 요약:
     - `api.md`: 컨트롤러 일곱 줄 · 계약은 생성물이고 손으로 안 고침 · 오류 응답도 계약 · 응답 타입에 any 금지 · enum은 이름 있는 스키마 · `.http` 손 확인 → 공통. springdoc 명령 · 버전별 nullable · required · `@ApiResponse` · `@Operation` · `@Schema` → 스택
     - `db.md`: 스키마 다섯 줄(마이그레이션 파일로만 · 타임스탬프 버전 · 순서 밖 적용 · 컬럼 삭제는 두 배포 · 적용된 파일 안 고침) · 이름 다섯 줄 · enum은 이름으로 저장 · 시각은 시간대 있는 타입 · 집계는 빈 결과에서 NULL 한 행 · 콤마 문자열 금지 · 상태와 동시성 네 줄(MySQL 줄은 「MySQL이면」 조건으로) · 설정 두 줄 → 공통. Flyway · `ddl-auto` · `@Enumerated` · `Instant` · Hikari 세션 시간대 · `JdbcClient` → 스택
     - `service.md`: 트랜잭션 안 외부 호출 금지 · 실패해도 남을 기록은 따로 커밋 · 커밋 뒤 발행 · 작업 처리 세 줄 · 성공 위장 금지 두 줄 → 공통. `@Transactional` 자리 · `readOnly` · 프록시 함정 · `REQUIRES_NEW` · `afterCommit` → 스택. 로그 원칙(로거는 하나 · 요청 ID · 비밀값 · 레벨)은 옛 `kotlin.md`에서 공통 `service.md`로 올린다(`println` · `LoggerFactory` 같은 Kotlin 글자는 `kotlin.md`에 남긴다)
     - `domain.md`(두 팩): 언제 만드나 · 읽기 경로 · 서비스 껍질 · 실패 값/예외 표 → 공통 한 벌. Kotlin 모양 · `Clock` · ArchUnit → Kotlin Spring 스택, TS 모양 · lint 조각 · 예외 필터 → NestJS 스택
   - 공통 규칙 글에는 스택 이름 · 프레임워크 API(어노테이션 · 클래스 이름)를 쓰지 않는다. 예가 필요하면 「Spring은 …, NestJS는 …는 스택 규칙에」처럼 스택 규칙을 가리킨다.
   - 공통 규칙 `paths:`는 두 스택의 파일 모양을 합친다. 예: `api.md`는 옛 Kotlin 목록에 `**/*.controller.ts` · `**/*.dto.ts`를 더한다. `db.md`는 `**/*.entity.ts` · `**/*.repository.ts` · `**/migrations/**`를 더한다. `service.md` · `domain.md`는 `**/*.service.ts`를 더한다.
3. 스택 고유 줄은 스택 층 `rules/`에 둔다. Kotlin Spring: `kotlin.md`(남은 줄) · `spring-api.md` · `spring-data.md`, Kotlin 모양이 `kotlin.md`에 넣어 ≈4KB를 넘으면 `spring-domain.md`. NestJS: `nestjs.md`(옛 `domain.md`의 TS 모양 · lint 조각 · 예외 필터). 파일 이름은 템플릿 공통 규칙(`templates/.claude/rules/*.md`) · `be/rules/*.md`와 겹치지 않아야 한다. 스택 파일 `paths:`는 그 줄이 걸리던 옛 `paths:`의 부분 집합이다.
4. 규칙 파일마다 `paths:`가 있고 ≈4KB(4096바이트) 이하다. 넘으면 나누고, 나누는 선은 묶음(절) 단위로 한다. 줄의 뜻은 바꾸지 않는다. 문장을 다듬는 것은 공통으로 올리며 스택 글자를 빼는 데까지만 한다.
5. 두 `pack.md`를 맞춘다.
   - 「복사할 규칙」: 이 팩 `rules/*.md` + 공통 층 `be/rules/*.md` 전부 + (Kotlin) 공통 `rules/functional-programming.md` · (NestJS) TS 조건부 두 파일
   - 머리 제목의 팩 이름을 `be/kotlin-spring` · `be/nestjs`로. 본문 안 `rules/domain.md` 같은 옛 자리 언급을 새 자리로
   - 검증 명령 후보 · tdd 제안 · CI 셋업 · auto-format 절은 고치지 않는다
6. `stacks/README.md`를 고친다.
   - 판정표 「팩」 열: `kotlin-spring/` → `` `be/kotlin-spring` ``, `nestjs/` → `` `be/nestjs` ``. 비고 칸에 「+ 공통 층 `be/rules/`」
   - 「팩 구성」 절: 백엔드도 두 층이다(공통 층 `be/` — `rules/` · `ledger/`, `pack.md` 없음 · 스택 층 `be/<스택>/`). 「백엔드 팩은 다음 판까지 옛 꼴」 문장을 지운다. `ledger/`는 step 2가 만든다 — 구성 그림에 이름만 적는다
   - `stacks.packs` 예의 `kotlin-spring`을 `be/kotlin-spring`으로
   - 「옮김표」 절 표 `| 종류 | 옛 | 새 |`에 행을 더한다. 팩 id 두 행(`` `kotlin-spring` `` → `` `be/kotlin-spring` ``, `` `nestjs` `` → `` `be/nestjs` ``). 규칙은 옛 여섯 경로(`stacks/kotlin-spring/rules/{api,db,domain,kotlin,service}.md` · `stacks/nestjs/rules/domain.md`)마다 새 자리 행. 한 옛 파일이 둘로 갈라지면 같은 「옛」으로 두 행을 쓴다(ADR-052 D3)
   - 옮김표 위 설명에 한 줄: 「같은 이름 행이 3방향 diff의 짝이고, 다른 이름 행은 새로 깔지 묻는다」
7. `docs/bdl-2026-12-10/RULE-MAP.md`를 새로 만든다. 표 `| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |`. 옛 여섯 파일의 불렛 · 표 행 · 코드 블록마다 한 행(옛 자리는 `파일:줄`, 줄 번호는 2141362 기준). 버린 줄이 있으면 「버림」과 이유. 바이트 표(새 규칙 파일마다 바이트)를 끝에 둔다.

강조어 · 굵은 글씨 남발 대신 평범한 문장으로 쓴다. ADR이 정한 것은 값을 옮겨 적지 말고 `ADR-052 Dn`을 가리킨다.

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 step의 판정 대상은 `stack-packs.sh`의 백엔드 판정 줄(AC-1~3)이다
- `verify.typecheck` · `verify.build`: 이 레포 `harness.json`에 없다(글 · 템플릿 레포)
- 검증 세션 대조: `RULE-MAP.md`와 옛 파일(`git show 2141362:<옛 경로>`)을 줄마다 맞춰 본다(AC-5)
- 엣지 5축:
  - 빈 값·경계: `sp-be-paths-frontmatter`(be/ 규칙이 1개 이상이고 모두 `paths:`)
  - 비정상 입력: 해당 없음: 입력을 받는 코드가 없다
  - 실패 경로: `sp-move-map-targets`(옮김표 「새」 경로가 없으면 실패)
  - 상태 전이: 해당 없음: 상태가 없다
  - 동시성: 해당 없음: 동시에 도는 것이 없다
  - 중복(이름 겹침): `sp-name-unique`(be 스택 층도 본다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — `docs/bdl-2026-12-10/ARCHITECTURE.md` 「불변 규칙」 · 「경계 · 의존 방향」(공통 층 규칙에 스택 이름 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다). step 파일의 「ADR-052 Dn」은 줄인 표기다.
- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `docs/changes/` · `phases/*/`)은 옛 팩 이름이 있어도 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 스킬 글(`harness-init` · `harness-doctor` · `project-new`) · `harness.json` 틀은 이 step에서 고치지 않는다(step 5 · 6).
