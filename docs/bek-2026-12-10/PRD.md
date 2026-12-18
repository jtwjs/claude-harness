# PRD — 백엔드 kit을 하네스 백엔드 팩에 맞춤 (bek)

근거 · 행 목록 · 장치 판정은 [DESIGN-DOC.md](DESIGN-DOC.md)에 있다. 여기는 무엇이 되면 끝인지만 적는다.

## 문제

하네스 백엔드 팩 규칙 중 kit이 막는다고 적힌 것이 실제로 막히는지 아무도 확인하지 않았다. 일부(유료 호출 입구)는 kit에 장치가 아예 없다. 새 프로젝트는 kit을 받는 순간의 장치만 갖는다.

## 수용 조건

| # | 조건 | 확인 방법 |
|---|---|---|
| AC-1 | A1~A10 · F1~F6 장치가 `kotlin-spring/`과 `fullstack/apps/api/` 둘 다에 있다 | 두 kit의 `ArchRules.kt` · `ArchitectureTest.kt` · `ArchRulesTest.kt` · `ConventionFilesTest.kt` · `archfixtures/`가 바이트 단위로 같다(`diff -r`) |
| AC-2 | 장치마다 위반 코드가 빨강이다 | `ArchRulesTest` · `ConventionFilesTest`의 위반 케이스가 「규칙 위반을 보고함」을 단언하고 통과한다 |
| AC-3 | 장치마다 통과 짝이 초록이다 | 같은 테스트의 통과 케이스가 「위반 0」을 단언하고 통과한다 |
| AC-4 | 기존 장치 셋(controllersDoNotUseRepositories · servicesDoNotDependOnWeb · domainIsPure)도 AC-2 · AC-3과 같다 | 같은 테스트 |
| AC-5 | kit의 실제 코드 · 설정 · 마이그레이션 · 계약이 새 장치에 걸리지 않는다 | `ArchitectureTest` · `ConventionFilesTest`의 실제 파일 케이스가 통과한다 |
| AC-6 | 예시 수정: 마이그레이션 이름이 타임스탬프, `COLLATE` · `COMMENT`가 있다, `status`가 이름 있는 스키마(`$ref`)다 | F1 · F5 · F6 실제 파일 케이스 + 스냅샷 `OpenApiContractTest` |
| AC-7 | 웹 생성 타입이 새 스냅샷과 같다 | CI `fullstack-web`의 `contract` 스텝 |
| AC-8 | 루트 CI `ci-gate`가 초록이다 | PR CI |
| AC-9 | README 제거 체크리스트의 마이그레이션 줄이 타임스탬프 이름을 안내한다 | `kotlin-spring/README.md` · `fullstack/README.md` diff 👤 |

## 범위 밖

목록 API 상한(Q2, 글로만) · PK 이름 · nestjs kit · 메이저 버전 · 태그 · 하네스 파일 수정.
