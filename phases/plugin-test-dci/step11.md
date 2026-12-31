# Step 11: kotlin-example

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-20
- kit 둘의 `src/test/kotlin/dev/stackkits/app/article/ArticleApiTest.kt`

## 의도

- 채우는 수용 조건: AC-20 — Kotlin 레포가 베낄 예가 세 층이어야 한다

## 작업

- 구현 세션이 할 일은 없다. 두 파일이 모두 테스트라 검증 세션이 고쳐 커밋한다
- `kits/kotlin-spring`과 `kits/fullstack/apps/api`의 `ArticleApiTest.kt`: 「필수 필드가 빠지면 400」과 「없는 기사는 404」를 `@Nested inner class`로 나눈다. 상황 이름은 「필수 필드가 빠진 경우」 · 「기사가 없는 경우」다. 「작성 → 조회 → 발행 → 재발행은 409」는 그대로 둔다
- 단언은 바꾸지 않는다
- 테스트 파일: 두 파일 모두 검증 세션이 고친다
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `cd kits/kotlin-spring && ./gradlew test --tests "*ArticleApiTest"` 종료 0(Docker가 있어야 한다)
- `cd kits/fullstack/apps/api && ./gradlew test --tests "*ArticleApiTest"` 종료 0
- Docker가 없으면 미확인으로 적고 push 뒤 kit CI로 본다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
