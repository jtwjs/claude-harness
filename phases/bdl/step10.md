# Step 10: remeasure-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/bdl-2026-12-10/ADR.md` D6
- `phases/bdl/index.json` step 9 요약(다시 잰 실측에서 글이 막힌 곳)
- 고칠 파일: `plugins/claude-harness/templates/stacks/be/ledger/backend.md` · `be/ledger/checkpoints.md`
- 참고(고치지 않음): `stacks/be/rules/api.md` 2줄 `paths:`

## 의도

- 다시 잰 실측에서 나온 작은 글 두 곳을 고친다(트랙 판단)
- tdd: false — 템플릿 글 변경이다

## 작업

1. `backend.md` frontmatter: Kotlin `paths:` 값과 주석의 be/kotlin-spring 값에 `"**/*Dtos.kt"`를 더한다(공통 규칙 `api.md`는 `*Dto.kt` · `*Dtos.kt`를 둘 다 건다. 실측 레포는 `*Dtos.kt`만 썼다)
2. `be/ledger/checkpoints.md`의 「인가가 API마다 정해졌고, 요청자 ID는 토큰에서만 온다」 줄 끝에 「(인증을 일부러 두지 않았으면 그 결정과 이유가 「인증과 인가」에 있다)」를 붙인다
3. 레포 사본 꼴 바이트(배우는 칸 주석과 frontmatter `#` 주석 줄을 뺀 값)로 `backend.md`를 재서 보고한다. 4096 아래여야 한다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 검증 세션 대조: 1 · 2가 글에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/bdl/index.json`의 이 step에 적는다.

## 금지사항

- 플러그인 글(`plugins/claude-harness/**`)에서 ADR을 가리킬 때는 「하네스 레포 ADR-052 Dn」처럼 앞에 「하네스 레포」를 붙인다(`hooks/tests/adr-prefix.sh`가 막는다).
- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 실측 대상 레포의 이름 · 경로 · 내용을 쓰지 않는다.
