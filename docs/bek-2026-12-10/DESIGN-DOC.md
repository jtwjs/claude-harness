# 설계서 — 백엔드 kit을 하네스 백엔드 팩에 맞춤 (bek)

| 항목 | 값 |
|---|---|
| 상태 | 최종 승인 (2026-12-10, 사용자 · 지휘 경유) |
| 대상 kit | `kotlin-spring/` · `fullstack/apps/api/` (같은 스택. 한쪽에 넣은 장치는 다른 쪽에도 같게 넣는다) |
| 기준 | claude-harness `templates/stacks/be/` (v0.65.0): 공통 `rules/` 넷(api · db · domain · service) · `kotlin-spring/rules/` 넷(kotlin · spring-api · spring-data · spring-domain) · `ledger/` 넷 |
| 앞선 일 | 프론트 kit은 #38에서 하네스 프론트 팩 넘김 목록을 kit 린트로 옮겼다. 이 설계서는 그 꼴(행마다 한 일 · 막는 장치 표, 위반 코드 테스트와 통과 짝, 하지 않은 것과 이유)을 따른다 |

## 1. 목표 · 비목표

목표

1. 하네스 백엔드 팩 규칙 한 줄마다 kit에서 막는 장치를 가른다: 이미 막음 · 장치 더함 · kit 기본값 · 글로만.
2. 「장치 더함」 행을 두 kit에 넣는다. 행마다 위반 코드 테스트(빨강)와 통과 짝(초록)을 둔다.
3. 「이미 막음」 행은 위반 코드로 실제로 빨강이 나는지 확인하고, 그 확인을 테스트로 남긴다.
4. 장부 항목 중 kit에 기본값으로 이미 들어 있는 것을 표로 적는다(장부 자체는 옮기지 않는다).

비목표

- nestjs kit을 만들지 않는다.
- 하네스 파일을 고치지 않는다. 하네스 글과 kit이 어긋난 곳은 「7. 하네스 글과 어긋난 곳」으로 지휘에 보고만 한다.
- 메이저 버전을 올리지 않는다(보류 결정, 사용자 · AI 추천 수용). 새 의존성은 안정판만 쓴다. 이번 설계는 새 의존성을 넣지 않는다.
- 태그를 올리지 않는다(관리자 몫).
- 기계로 판정이 흔들리는 규칙(휴리스틱)에 장치를 만들지 않는다. 오탐이 나면 규칙째 꺼지기 쉽다(루트 README 「기존 레포에 lint를 들일 때」와 같은 이유).

## 2. 넘김 목록 — 규칙 행 → 막는 장치

갈래

- 이미 막음: kit에 장치가 있다. 위반 코드로 빨강을 확인한다(「5. 위반 코드 테스트」).
- 장치 더함: 이번에 넣는다. 장치 이름은 「4. 장치 설계」의 A · F 번호다.
- kit 기본값: kit 설정 · 의존성이 이미 그렇게 되어 있다. 따로 막는 테스트는 없다.
- 글로만: 기계로 못 막거나, 막으면 오탐이 크다. 하네스 규칙 글로만 지킨다.
- 열린 질문: 막을지 · 어떻게 막을지가 설계 결정이다. 「9. 열린 질문」에서 정한다.

### 2-1. `rules/api.md` (+ `kotlin-spring/rules/spring-api.md`)

| # | 규칙 | 갈래 | 장치 · 이유 |
|---|---|---|---|
| api-1 | 컨트롤러는 검증 · 인증 · 서비스 호출 · 응답만 | 이미 막음(일부) + 글로만 | `ArchitectureTest.controllersDoNotUseRepositories`(컨트롤러 → 리포지토리 금지). 「로직은 서비스로」 자체는 기계가 판정 못 한다 |
| api-2 | 엔티티를 응답으로 내보내지 않는다 | 장치 더함 | A8 |
| api-3 | 30초 넘는 일은 202 + 작업 ID | 글로만 | 걸리는 시간을 정적으로 알 수 없다 |
| api-4 | 응답 코드(201 · 202 · 204 · 409 · 400) | 글로만 | 의미 판정이다 |
| api-5 · sa-1 | 에러 응답 한 곳 · `ProblemDetail` | 이미 막음 | `common/ErrorHandler` + `ArticleApiTest`의 400 케이스가 `application/problem+json`을 단언한다 |
| api-6 | 빈 결과는 404가 아니라 빈 200 | 글로만 | 의미 판정이다 |
| api-7 | 목록 API 상한 + 잘렸는지 드러냄 | 글로만 (Q2) | `fullstack/apps/api`의 `GET /api/articles`가 맨 배열을 돌려준다(어김). 웹이 이 모양을 쓴다 |
| api-8 · sa-2 | `openapi.json`은 생성물, 스냅샷 테스트 | 이미 막음 | `OpenApiContractTest` |
| api-9 · sa-3 | 실제로 나는 에러 코드를 계약에 적는다 | 글로만 | 실제로 나는 코드를 기계가 모른다 |
| api-10 · sa-4 | 응답 타입에 `Map` · `Any` 금지 | 장치 더함(일부) | A8. 컨트롤러 반환 타입만 본다. DTO 필드 안의 `Map`은 못 잡는다(한계) |
| api-11 · sa-8 | enum은 이름 있는 스키마(`enumAsRef`) | 장치 더함 (Q1) | F5. 예시 `ArticleResponse.status`가 인라인 enum이라 걸린다 → 예시 수정 |
| api-12 | 엔드포인트마다 `http/<도메인>.http` 요청 | 장치 더함 | F3 |
| sa-5 | `@Operation(summary)` · DTO 필드 `@Schema(description)` | 장치 더함(일부) | A9는 `@Operation`만 본다. `@Schema`는 Kotlin 어노테이션 대상(파라미터 · 필드 · getter)이 갈려 판정이 흔들린다(추정) → 글로만 |
| sa-6 | springdoc 2.8.17 미만 nullable | 해당 없음 | kit은 springdoc 3.2.0 |
| sa-7 | non-null → `required` `ModelConverter` | 이미 막음 | `KotlinRequiredSchemaConverter`. 빼면 스냅샷의 `required`가 사라져 `OpenApiContractTest`가 실패한다(확인 필요) |

### 2-2. `rules/db.md` (+ `spring-data.md`)

| # | 규칙 | 갈래 | 장치 · 이유 |
|---|---|---|---|
| db-1 · sd-1 | 스키마 변경은 마이그레이션으로만, `ddl-auto: validate` | kit 기본값 + 장치 더함 | `application.yml`이 `validate`다. 엔티티 · 스키마가 어긋나면 `@SpringBootTest`가 기동에 실패한다. 값을 `update`로 바꾸는 것은 지금 아무것도 못 막는다 → F2 |
| db-2 · sd-2 | 마이그레이션 버전은 타임스탬프 | 장치 더함 | F1. 예시 `V1__create_article.sql`이 걸린다 → 「6. 예시 코드 수정」 |
| db-3 | 열린 PR보다 운영에 먼저 적용 금지 | 글로만 | 운영 절차다 |
| db-4 | 컬럼 삭제는 두 배포로 | 글로만 | 배포 절차다 |
| db-5 | 적용된 마이그레이션 파일은 고치지 않는다 | kit 기본값 | Flyway `validateOnMigrate` 기본값이 켜져 있어 체크섬이 어긋나면 기동이 실패한다(추정: Flyway 기본값) |
| db-6 | 테이블 단수 · PK `{테이블}_id` · 자연 키는 UNIQUE | 글로만 (Q3) | 예시 PK가 `id`다(어김) |
| db-7 | `created_at` · `updated_at` 같은 이름 | 글로만 | 같은 역할 판정은 의미다 |
| db-8 | COMMENT | 장치 더함 (Q3) | F6. 예시에 COMMENT가 없어 걸린다 → 예시 수정 |
| db-9 | 인덱스 이름 `uk_` · `idx_` | 글로만 | 예시에 인덱스가 없다 |
| db-10 | 엔진 · 문자셋 · 콜레이션 명시 | 장치 더함 (Q3) | F6. 예시에 콜레이션이 없어 걸린다 → 예시 수정 |
| db-11 · sd-3 | enum은 이름으로 저장(`EnumType.STRING`) | 장치 더함 | A4 |
| db-12 · sd-4 | 시각은 시간대 있는 타입(`Instant`) | 장치 더함 | A5 |
| db-13 · sd-5 | 레거시 `DATETIME` 세션 시간대 고정 | 글로만 | 기존 데이터가 있는 레포 전제다. 새 프로젝트 뼈대에 정할 값이 없다 |
| db-14 · sd-6 | 집계 NULL 한 행 → `.list().firstOrNull()` | 글로만 | 쿼리 의미 판정이다 |
| db-15 | 콤마 구분 식별자 저장 금지 | 글로만 | |
| db-16 | status enum + 허용 전이표, 안 되면 409 | 글로만 | 예시(`ArticleStatus.canMoveTo`)가 꼴을 보여 준다 |
| db-17 | 중복 방지는 앱 검사 + DB 유니크 | 글로만 | |
| db-18 | MySQL 부분 인덱스 대체(생성 컬럼) | 글로만 | |
| db-19 | 워커 경주는 조건부 UPDATE | 글로만 | |
| db-20 | 프로필 이름을 믿지 않는다 | 글로만 | 실행 절차다 |
| db-21 · sd-7 | 비밀값은 설정 파일에 쓰지 않는다 | 장치 더함 | F2 |
| db-22 | 테스트 DB는 운영과 같은 엔진 | kit 기본값 + 장치 더함 | Testcontainers MySQL 8.4가 기본값이다. H2를 들이는 것은 F4가 막는다 |

### 2-3. `rules/domain.md` (+ `spring-domain.md`)

| # | 규칙 | 갈래 | 장치 · 이유 |
|---|---|---|---|
| dom-1 | 언제 도메인 모델을 만드나 | 글로만 | 판단이다 |
| dom-2 | 도메인 모델은 불변, `decide`는 순수, 시각 · ID는 인자로 | 장치 더함(일부) | A6(`domain/`에서 현재 시각 · 난수 ID를 읽지 않는다). 불변(`val`) 강제는 안 한다(하네스 「안 하는 것: 엔티티 불변 강제」와 같은 결) |
| dom-3 · sdm-2 | `domain/`은 Spring · JPA를 import 하지 않는다 | 이미 막음 | `ArchitectureTest.domainIsPure` |
| dom-4 | 엔티티 ↔ 도메인 매핑 함수 하나 | 글로만 | |
| dom-5 · dom-6 | 읽기 경로는 도메인 모델을 거치지 않음 · `…Row` 타입 | 글로만 | |
| dom-7 · sdm-5 | `decide` 전에 업무 상태를 바꾸지 않는다 | 글로만 | 순서 판정이다 |
| dom-8 · sdm-7 | 실패는 값(거절) · 예외(고장), 컨트롤러는 `when` 분기 | kit 기본값 | `sealed interface Decision` + `when`이라 분기가 빠지면 컴파일 에러다 |
| dom-9 | `decide`는 목 0개 단위 테스트 | 글로만 | 짝 테스트 강제는 하네스 `tdd-guard` 몫이다 |
| sdm-1 · sdm-3 · sdm-4 | 모양 예시 · 엔티티 가변 · 조회 `readOnly` | 글로만 | |
| sdm-6 | 현재 시각은 `Clock` 빈 | kit 기본값 + 장치 더함(일부) | `common/TimeConfig`. `domain/` 안은 A6이 막는다. 엔티티 · 서비스의 `Instant.now()`는 못 막는다(예시 `Article.createdAt`도 `Instant.now()`다. 이번에 고치지 않는다) |
| sdm-8 | Arrow · Either 라이브러리 안 씀 | 글로만 | |

### 2-4. `rules/service.md`

| # | 규칙 | 갈래 | 장치 · 이유 |
|---|---|---|---|
| svc-1 | 트랜잭션 안에서 외부 HTTP · LLM · S3 호출 금지 | 글로만 | 「외부 호출」 판정이 휴리스틱이다 |
| svc-2 · sd-10 | 실패 기록은 따로 커밋(`REQUIRES_NEW`) | 글로만 | |
| svc-3 · sd-11 | 큐 발행 · 알림은 커밋 뒤 | 글로만 | |
| svc-4 ~ svc-6 | 작업 원장 · 멱등 소비 · 외부 흔적 | 글로만 | |
| svc-7 | 성공 위장 금지 | 글로만 | |
| svc-8 | 돈이 나가는 호출은 입구 하나 + 구조 테스트 | 장치 더함 (Q4) | A10. | 하네스 글은 kit ArchUnit이 막는다고 하지만 kit에 그런 규칙이 없다(확인함, 「7」) |
| svc-9 · kt-8 | 표준 출력 금지 · 로거 | 장치 더함(일부) | A1. 「로거는 클래스마다 하나」는 글로만 |
| svc-10 · kt-9 | 요청 ID가 모든 줄에(MDC) | kit 기본값 + 이미 막음(일부) | `common/RequestIdFilter`. `ArticleApiTest`가 `X-Request-Id` 응답 헤더를 단언한다. MDC가 로그 줄에 붙는지는 못 잰다 |
| svc-11 | 시크릿 · 토큰 · 개인정보는 찍지 않는다 | 글로만 | 값 판정이다 |
| svc-12 | 로그 레벨 | 글로만 | |

### 2-5. `kotlin-spring/rules/kotlin.md` · `spring-data.md` 나머지

| # | 규칙 | 갈래 | 장치 · 이유 |
|---|---|---|---|
| kt-1 · kt-3 | DTO의 `?`는 비즈니스상 빌 때만 | 글로만 | 응답 DTO의 `?` 변화는 스냅샷 diff로 드러난다 |
| kt-2 | `requireNotNull` 한 번, `!!` 흩뿌림 금지 | 글로만 | 「흩뿌림」은 개수 판정이다 |
| kt-4 | 요청 DTO는 `?` + `@NotBlank`, `-Xannotation-default-target=param-property` | 글로만(막는 장치 없음, 확인함) | 2026-12-10 실측: 플래그를 빼도 `ArticleApiTest` 3건이 통과한다. 400 케이스가 통과하므로 `@NotBlank`는 플래그 없이도 걸린다. 원인 확인: Kotlin 2.4.21 컴파일러가 이 플래그를 「현재 언어 버전 2.4에서 불필요(redundant)」라고 경고한다. 하네스 글 · kit 주석과 어긋남(§7) |
| kt-5 | 엔티티는 `data class` 금지 | 장치 더함 | A3 |
| kt-6 | `plugin.jpa` · `plugin.spring` | kit 기본값 | `build.gradle.kts` |
| kt-7 | 생성자 주입, 필드 주입 금지 | 장치 더함 | A2 |
| kt-10 | 정규식 경계에 JDK `\b` 금지 | 글로만 | 문자열 안 정규식 판정이다 |
| kt-11 | JUnit 5 + MockK, `FooTest` 짝 | kit 기본값 | 의존성은 kit에 있다. 짝 강제는 하네스 `tdd-guard` 몫이다 |
| kt-12 | H2 금지 | 장치 더함 | F4 |
| kt-13 | `@SpringBootTest`는 핵심 흐름만, 운영 프로필 금지 | 글로만 | |
| sd-8 | `@Transactional`은 서비스 public 메서드 | 장치 더함(일부) | A7은 `private` `@Transactional`만 막는다. 같은 클래스 안 `this.foo()` 호출은 글로만 |

## 3. 장부 항목 중 kit 기본값

장부는 kit에 옮기지 않는다. 새 프로젝트가 장부를 채울 때 참고하도록, kit이 이미 정해 둔 값만 적는다. 「정하지 않음」은 kit이 기본값을 두지 않은 칸이다.

| 장부 | 항목 | kit 기본값 |
|---|---|---|
| backend | 관측 | actuator `health`만 노출. 운영 프로필은 로그를 JSON 한 줄(logstash)로, `requestId`가 같이 찍힌다 |
| backend | 공통 처리 — 필터와 순서 | `RequestIdFilter` 하나, `HIGHEST_PRECEDENCE` |
| backend | 공통 처리 — 입력 검증 자리 | 요청 형식은 요청 DTO Bean Validation(`@Valid`), 업무 규칙은 `domain/`의 `decide` |
| backend | 공통 처리 — 응답 필드 꼴 | null은 응답 DTO `?`일 때만(스펙 `nullable`), non-null은 `required`. 시각은 `Instant`(ISO-8601 문자열) |
| backend | 화면과의 계약 — 오류 | 모든 에러가 `ProblemDetail`(`application/problem+json`). 에러 코드는 컨트롤러 `@ApiResponse`로 계약에 적는다 |
| backend | 구조 — 실행 단위 | Spring Boot 앱 하나 |
| backend | 인증과 인가 | 정하지 않음(kit에 인증이 없다) |
| backend-data | 스키마 정본 자리 | Flyway `src/main/resources/db/migration` |
| backend-data | ID 꼴 | `BIGINT AUTO_INCREMENT`(`GenerationType.IDENTITY`) |
| backend-data | DB 시각의 시간대와 타입 | 앱은 `Clock.systemUTC()` · `Instant`, 컬럼은 `DATETIME(6)`. DB 세션 시간대는 정하지 않음 |
| backend-ops | 비밀 값 보관 자리 | 환경 변수(`SPRING_DATASOURCE_*`, `.env.example`). 로컬은 `compose.yaml`이 주입 |
| backend-ops | 운영 설정으로 띄우는 테스트 | 정하지 않음 |
| backend-ops | 권한 · 중복 · 동시 요청 짝 테스트의 DB(확인 포인트) | Testcontainers MySQL 8.4 |

## 4. 장치 설계

### 4-1. 넣을 장치

A는 ArchUnit 규칙(Docker 없이 돈다), F는 파일 · 클래스패스 검사 테스트(Docker 없이 돈다)다.

| 장치 | 막는 것 | 판정 |
|---|---|---|
| A1 | 표준 출력 | 어떤 클래스도 `System.out` · `System.err`에 접근하지 않고, `kotlin.io.ConsoleKt`의 `print` · `println`을 부르지 않는다. Kotlin `println`은 인라인돼 바이트코드에 `System.out` 접근으로 남는다(지휘 리뷰 확인). `ConsoleKt` 분기는 인라인되지 않는 경우의 예비다 |
| A2 | 필드 주입 | ArchUnit `GeneralCodingRules.NO_CLASSES_SHOULD_USE_FIELD_INJECTION`. `@Autowired lateinit var`가 필드에 붙는지 위반 코드로 확인 |
| A3 | 엔티티 `data class` | `@Entity` 클래스에 `copy` · `component1` 메서드가 없다(Kotlin `data class`의 바이트코드 흔적) |
| A4 | enum 순서 번호 저장 | `@Entity` 클래스의 enum 필드와 원소가 enum인 컬렉션 필드는 `@Enumerated(EnumType.STRING)`을 단다. `Map` 필드는 키가 enum이면 `@MapKeyEnumerated(EnumType.STRING)`, 값이 enum이면 `@Enumerated(EnumType.STRING)`을 단다. `@JdbcTypeCode`가 붙은 필드는 코드 값으로만 판정한다: JSON · SQLXML · 문자 계열(VARCHAR · CHAR · NVARCHAR · NCHAR · LONGVARCHAR · LONGNVARCHAR · ENUM)은 통과, 그 밖의 코드는 `@Enumerated(STRING)`이 있어도 위반(Hibernate 7에서 숫자 코드가 이겨 순서 번호를 저장) |
| A5 | 시간대 없는 시각 | 어떤 필드도 `LocalDateTime` 타입이 아니다 |
| A6 | `domain/`의 현재 시각 · 난수 ID | `..domain..` 클래스는 `Instant.now` · `LocalDateTime.now` · `LocalDate.now` · `Clock.system*` · `UUID.randomUUID`와 Kotlin 표준 `kotlin.time.Clock.System.now` · `kotlin.uuid.Uuid.random` · `generateV4` · `generateV7` · `kotlin.random.Random`(기본 인스턴스의 모든 메서드)을 부르지 않는다 |
| A7 | 프록시가 못 가로채는 `@Transactional` | `@Transactional` 메서드는 `private`이 아니다 |
| A8 | 엔티티 · `Map` · `Any` 응답 | `@RestController` 클래스의 public 메서드 반환 타입(타입 인자 포함)에 `@Entity` 클래스 · `Map` · `Object`가 없다 |
| A9 | 문서 없는 엔드포인트 | `@RestController`의 `@*Mapping` 메서드는 `@Operation`을 단다 |
| A10 | 유료 호출 입구 우회 | 이름이 `PaidGateway`로 끝나지 않는 클래스는 이름이 `PaidClient`로 끝나는 클래스에 의존하지 않는다. `allowEmptyShould(true)`(kit에 유료 호출이 없다) |
| F1 | 순번 마이그레이션 | `db/migration`의 파일 이름이 `V<14자리 숫자>__<의도>.sql`이다 |
| F2 | 설정 파일의 비밀값 · `ddl-auto` | `src/main/resources/application*.yml`에서 키 이름이 `password` · `secret` · `token` · `(api|private|signing|secret|access|client)[-_]?key`로 끝나는 값은 `${...}`만 쓴다. 값이 `true` · `false` · 숫자이거나 `classpath:` · `file:`로 시작하는 리소스 위치면 비밀값으로 보지 않는다. `ddl-auto`는 `validate` 또는 `none`이다 |
| F3 | 손 확인 요청이 없는 엔드포인트 | `contracts/openapi.json`의 경로 · 메서드마다 `http/*.http`에 맞는 요청 줄이 하나 이상 있다(`{id}`는 아무 경로 조각과 맞는다) |
| F4 | H2 | 테스트 클래스패스에서 `org.h2.Driver`를 못 찾는다 |
| F5 | 인라인 enum | `contracts/openapi.json`의 `components.schemas.*.properties.*`에 `enum` 키가 없다(배열 `items` 안 포함). enum은 `$ref`로만 |
| F6 | DB 꼴이 빠진 테이블 | `db/migration`의 `CREATE TABLE` 문마다 `ENGINE` · `CHARSET` · `COLLATE` · 테이블 `COMMENT`가 있고, 컬럼 정의 줄마다 `COMMENT`가 있다(`PRIMARY KEY` · `UNIQUE` · `KEY` · `INDEX` · `CONSTRAINT` · `FOREIGN KEY` 줄은 뺀다). `ALTER TABLE`의 컬럼 정의 절(`ADD [COLUMN]` · `MODIFY [COLUMN]` · `CHANGE [COLUMN]`)에도 `COMMENT`가 있다 |

### 4-2. 파일 배치

```
src/test/kotlin/
  dev/stackkits/app/
    ArchRules.kt            A1~A9 + 기존 셋을 한곳에 (object)
    ArchitectureTest.kt     ArchRules 를 main 코드에 건다 (DoNotIncludeTests 그대로)
    ArchRulesTest.kt        규칙마다 위반 픽스처 → 빨강, 통과 픽스처 → 초록
    ConventionFilesTest.kt  F1~F4: 실제 kit 파일에 걸기 + 임시 폴더 위반 · 통과 짝
  archfixtures/             위반 · 통과 픽스처 클래스
```

- 픽스처는 `dev.stackkits.app` 밖 패키지(`archfixtures`)에 둔다. 이유: 픽스처에 `@Entity`가 있다. 앱 패키지 안이면 `@SpringBootTest`의 엔티티 스캔이 픽스처를 집어 `ddl-auto: validate`가 없는 테이블로 실패한다.
- 기존 규칙 셋(`controllersDoNotUseRepositories` · `servicesDoNotDependOnWeb` · `domainIsPure`)도 `ArchRules`로 옮기고 픽스처 짝을 둔다. 「이미 막음」 확인을 테스트로 남기려는 것이다.
- `domainIsPure`의 `allowEmptyShould` 없음은 그대로 둔다(README 제거 체크리스트가 기대는 동작).
- 두 kit의 이 네 파일과 `archfixtures/`는 바이트 단위로 같게 둔다.
- CI는 바꾸지 않는다. 새 테스트는 기존 `./gradlew test` 스텝 안에서 돈다.

## 5. 위반 코드 테스트

| 장치 | 위반(빨강이어야) | 통과 짝(초록이어야) |
|---|---|---|
| 기존 controllersDoNotUseRepositories | 컨트롤러가 `FooRepository`를 받는다 | 컨트롤러가 `FooService`를 받는다 |
| 기존 servicesDoNotDependOnWeb | 서비스가 `org.springframework.web..` 타입을 쓴다 | 서비스가 도메인 타입만 쓴다 |
| 기존 domainIsPure | `domain` 클래스가 `jakarta.persistence` 어노테이션을 단다 | 순수 `data class` |
| A1 | `println("x")` · `System.out.println` | 로거 호출 |
| A2 | `@Autowired lateinit var` | 생성자 주입 |
| A3 | `@Entity data class` | `@Entity class` |
| A4 | `@Enumerated` 없는 enum 필드 · `EnumType.ORDINAL` | `@Enumerated(EnumType.STRING)` |
| A5 | `LocalDateTime` 필드 | `Instant` 필드 |
| A6 | `domain`에서 `Instant.now()` · `UUID.randomUUID()` | 시각을 인자로 받는 `decide` |
| A7 | `@Transactional private fun` | `@Transactional fun`(public) |
| A8 | 컨트롤러가 `@Entity` · `List<@Entity>` · `Map<String, Any>` 반환 | DTO · `List<DTO>` 반환 |
| A9 | `@GetMapping`만 있고 `@Operation` 없음 | 둘 다 있음 |
| A10 | `FooService`가 `FooPaidClient`를 받는다 | `FooPaidGateway`만 `FooPaidClient`를 받고, `FooService`는 게이트웨이를 받는다 |
| F1 | `V2__add.sql` | `V20261210120000__add.sql` |
| F2 | `password: secret123` · `ddl-auto: update` | `password: ${DB_PASSWORD}` · `ddl-auto: validate` |
| F3 | 스펙에 `GET /api/foo/{id}`, `.http`에 없음 | `.http`에 `GET http://localhost:8080/api/foo/1` |
| F5 | 속성에 인라인 `enum` · 배열 `items`에 인라인 `enum` | `$ref`만 |
| F6 | `COLLATE` 없음 · 테이블 `COMMENT` 없음 · 컬럼 `COMMENT` 없음 | 넷 다 있음 |
| F4 | (클래스패스는 픽스처로 못 바꾼다) | 실제 클래스패스에서 못 찾음을 단언. 위반 쪽은 H2를 `testRuntimeOnly`에 넣고 한 번 돌려 빨강을 보고 PR에 적는다 |

「이미 막음」 중 테스트로 못 남기는 셋은 임시 복사본에서 한 번씩 깨 보고 결과를 PR에 적는다.

- `OpenApiContractTest`: 컨트롤러 summary 한 글자를 바꾼다 → 빨강이어야.
- `KotlinRequiredSchemaConverter`: `@Component`를 뗀다 → 스냅샷 `required` 차이로 빨강이어야.
- `-Xannotation-default-target=param-property`: 빌드 파일에서 뺀다 → `ArticleApiTest` 400 케이스 빨강이어야.

## 6. 예시 코드 수정

- F1에 예시 `V1__create_article.sql`이 걸린다. 파일 이름을 `V20260101000000__create_article.sql`로 바꾼다(내용은 그대로). 두 kit 모두.
- README 제거 체크리스트의 「첫 테이블로 `V1__*.sql`」 줄을 「`V<타임스탬프>__*.sql`」로 고친다. `kotlin-spring/README.md`와 `fullstack/README.md` 97~98줄이다. ⚠️ `fullstack/README.md`는 이 트랙 소유 경로(`fullstack/apps/api/**`) 밖이다 → Q5.
- A1~A9 · F2~F4에는 지금 예시가 걸리지 않는다(코드를 읽어 확인함, 실행 확인은 구현 뒤).
- F5(Q1): 예시 `ArticleResponse.status`에 enum 이름 있는 스키마를 건다. `domain/ArticleStatus`에는 swagger 어노테이션을 달지 않는다(`domain/`은 프레임워크를 모른다). 두 kit 스냅샷과 `fullstack/apps/web/src/shared/api/generated.ts`를 다시 만든다.
- F6(Q3): 예시 마이그레이션에 `COLLATE` · 테이블과 컬럼 `COMMENT`(코드 값은 값마다 뜻)를 넣는다. PK 이름 `id`는 그대로 둔다.
- Q2: 목록 API는 그대로 둔다(어김은 PR 「하지 않은 것」에 적는다).

## 7. 하네스 글과 어긋난 곳 (보고만)

| 하네스 글 | kit 실제 | 확신도 |
|---|---|---|
| `spring-domain.md`: 「돈이 나가는 호출의 입구 함수 우회도 ArchUnit 테스트로 막는다」(kit이 막는다는 뜻) | kit `ArchitectureTest`에 그런 규칙이 없다. 규칙 셋(컨트롤러 → 리포지토리 · 서비스 → web · domain 순수)뿐이다 | 확인함(두 kit 파일을 읽음) |
| `api.md` · `spring-api.md`: enum은 `enumAsRef`로 이름 있는 스키마 | kit 예시 `ArticleResponse.status`가 인라인 enum이다 | 확인함(`contracts/openapi.json`) |
| `api.md`: 목록 API는 상한 + `truncated` · `nextCursor` | `fullstack/apps/api` `GET /api/articles`가 전체를 맨 배열로 돌려준다 | 확인함 |
| `db.md`: PK `{테이블}_id` · COMMENT · 콜레이션 명시 · 타임스탬프 버전 | 예시 마이그레이션이 넷 다 어긴다 | 확인함 |
| `kotlin.md`: 「플래그가 없으면 `@field:`가 필요, 빼면 400 테스트 실패(2026-09-27 실측)」 · kit `ArticleDtos.kt` 주석 「빼면 검증이 조용히 사라진다」 | Kotlin 2.4.21 kit에서 플래그를 빼도 검증이 걸린다(400 테스트 통과) | 확인함(현상 · 원인: 컴파일러가 플래그를 redundant로 경고) |

## 8. 실제 환경 확인 계획

- 위반 코드 테스트와 별도로, 두 kit을 임시 폴더에 복사해 `./gradlew build`를 한 번 돌리고 걸린 시간과 결과를 보고에 넣는다.
- 🔴 지금 이 맥에서는 못 돈다(확인함). 이유 둘:
  1. JDK 21이 없다. 설치된 JDK는 17 · 26이고, kit은 toolchain 21을 요구한다. kit에 toolchain 자동 내려받기(foojay) 설정이 없다.
  2. Docker 데몬이 꺼져 있다. Testcontainers MySQL이 Docker를 쓴다.
- 다음 수: 사용자가 JDK 21을 설치하고 Docker Desktop을 켠다. 안 되면 로컬은 Docker 없는 테스트(A · F)만 JDK 21로 돌리고, 전체는 PR CI(`ci-gate`)로 확인한다. 한계: 이 경우 「임시 폴더 새로 받기 빌드」 시간을 못 잰다(`미측정: 로컬 JDK 21 + Docker / 구현 단계 전`).

## 9. 열린 질문

| # | 정할 것 | 선택지 | 추천 | 이유 |
|---|---|---|---|---|
| Q1 | enum 이름 있는 스키마를 장치로 막고 예시를 고칠까 | ① 계약 검사 테스트(F5: `openapi.json`에 인라인 `enum` 금지) + 예시에 `@Schema(enumAsRef = true)` + 두 kit 스냅샷 재생성 + `fullstack/apps/web` 생성 타입 재생성 ② 예시만 고치고 장치는 글로만 ③ 이번에 안 함, 글로만 | ① | 하네스 규칙이 명시한 모양이고, 스냅샷이 있어 기계 판정이 확실하다. 대가: 웹 생성 타입(`generated.ts`)이 바뀌어 소유 경로 밖(`fullstack/apps/web/**`) 한 파일을 고쳐야 한다(Q5) |
| Q2 | 목록 API 상한 규칙을 막을까 | ① 계약 검사(맨 배열 200 응답 금지) + 예시 `GET /api/articles`를 `{ items, truncated }`로 + 웹 소비 코드 수정 ② 글로만, 예시는 그대로(어김을 README에 한 줄) ③ 글로만, 예시에 상한만 넣고 응답 모양은 그대로 | ② | 응답 모양 바꾸기는 API 계약 변경이고, 웹의 목록 화면 · MSW 핸들러 · 테스트까지 번진다. 이번 트랙 범위(장치 넣기)를 넘는다. 대가: 예시가 규칙을 어긴 채 남는다(치명도 낮음, 새 프로젝트가 예시를 지운다) |
| Q3 | DB 이름 · 꼴 규칙(PK `{테이블}_id` · COMMENT · 콜레이션)을 어떻게 할까 | ① SQL 린트 테스트(F6: `CREATE TABLE`에 `ENGINE` · `CHARSET` · `COLLATE` · `COMMENT`) + 예시 마이그레이션 고침, PK 이름은 글로만 ② 예시만 고치고 장치 없음 ③ 이번에 안 함, 글로만 | ① (PK 이름은 글로만) | 콜레이션 불일치는 조인 실패로 실제 설정에서 안 되는 문제라 막을 값이 있다. 문자열 검사라 오탐이 적다. PK 이름 변경은 엔티티 매핑까지 바뀌는 데 비해 막는 값이 작다 |
| Q4 | 돈이 나가는 호출 입구 규칙을 어떻게 막을까 (kit에 유료 호출 예시가 없다) | ① 이름 규약 ArchUnit: `*PaidClient` 타입은 `*PaidGateway`만 의존(`allowEmptyShould(true)`, 새 파일 0개) ② 표식 어노테이션 둘(`@PaidClient` · `@PaidGateway`)을 `common/`에 두고 같은 규칙 ③ 글로만 + 하네스 `spring-domain.md` 문장 수정을 하네스 쪽에 요청 | ① | 새 프로젝트가 유료 호출을 붙이는 날 이름만 맞추면 바로 막힌다. 새 코드 파일이 없어 쓰지 않는 프로젝트에 짐이 없다. 대가: 이름을 안 맞추면 규칙이 조용히 비어 있다(치명도 중간, 첫 유료 호출을 붙일 때 드러남) |
| Q5 | 소유 경로 밖 파일 수정 허용 | `fullstack/README.md` 97~98줄(apps/api 제거 체크리스트 V1 줄) · Q1이 ①이면 `fullstack/apps/web/src/shared/api/generated.ts` 재생성 | 둘 다 이 PR에 넣기 | 백엔드 변경과 같은 커밋에 있어야 CI `contract` 잡과 README가 어긋나지 않는다. 다른 트랙이 이 두 파일을 지금 고치는지는 모른다(지휘 확인) |

## 10. 위험

| 위험 | 치명도 | 무엇이 나빠지나 | 메우는 장치 |
|---|---|---|---|
| ArchUnit 규칙이 Kotlin 바이트코드를 다르게 본다(A1 · A2 · A3 · A8) | 중간 | 규칙이 아무것도 안 잡는데 초록 | 규칙마다 위반 픽스처 빨강 테스트 |
| 새 규칙이 실제 프로젝트 코드에서 오탐 | 낮음 | 새 프로젝트가 규칙을 끈다 | 판정을 바이트코드 흔적 · 파일 이름 · 키 이름처럼 좁게 잡았다 |
| 마이그레이션 파일 이름 변경 | 낮음 | 이미 kit을 받아 `V1`을 적용한 프로젝트와 kit이 달라진다 | kit은 받는 순간 복사본이라 기존 프로젝트에 닿지 않는다. 태그를 새로 올려야 새 이름이 퍼진다 |
| 로컬 실제 환경 확인을 못 함(JDK 21 · Docker) | 중간 | 「새로 받기 빌드」 시간 · 결과가 미측정으로 남는다 | PR CI가 같은 명령을 돈다 |

- ArchUnit 바이트코드 위험은 구현 직후 위반 테스트를 돌릴 때 드러난다. 규칙 하나 단위로 되돌릴 수 있다. 근거: Kotlin `println` · `data class` · 필드 어노테이션 대상은 컴파일러 결과에 기대고, 아직 실행으로 보지 않았다(추정).
- 오탐 위험은 새 프로젝트가 첫 기능을 붙일 때 드러난다. 규칙 줄을 지우면 되돌아간다.
- 로컬 확인 위험은 PR 전에 드러난다. 환경이 갖춰지면 다시 돌릴 수 있다.

## 11. 진행 (나눔 모드)

| 차례 | 세션 | 할 일 |
|---|---|---|
| 1 | 검증 | 이 설계서 → 지휘 보고 → 사용자 최종 승인(지휘 경유) |
| 2 | 검증 | 위반 · 통과 테스트와 픽스처를 쓴다(빨강) |
| 3 | 구현 | `ArchRules` · 검사 함수 · 예시 수정 · README. 테스트는 돌리지 않는다(컴파일 · ktlint만) |
| 4 | 검증 | 테스트 실행(초록) · 「이미 막음」 깨 보기 · 실제 환경 빌드 · 새 맥락 리뷰 1회 · PR · 지휘 보고 |

결정 기록

| 결정 | 주체 |
|---|---|
| nextjs FSD는 옮기지 않음 · 메이저 버전 올림 보류 | 사용자(AI 추천 수용) |
| 설계서 위치 `docs/bek-2026-12-10/` · 테스트 파일 배치(4-2) · 픽스처 패키지 `archfixtures` | 트랙 |
| Q5: 소유 경로 예외 허용 — `fullstack/README.md` V1 체크리스트 줄, Q1이 ①이면 `fullstack/apps/web/src/shared/api/generated.ts` 재생성분까지(지금 stack-kits에 다른 트랙 없음) | 지휘 |
| Q1 장치 더함 · Q2 글로만 · Q3 SQL 검사 + 예시 고침(PK 이름 글로만) · Q4 이름 규약 ArchUnit | 사용자(AI 추천 수용) |
| 실제 환경: 전체 빌드는 PR CI로 확인, 로컬은 Docker 없는 검사만. 새로 받기 빌드 시간은 「미측정: PR CI 실행 시간으로 대신」 | 사용자(AI 추천 수용) |
| 설계서 최종 승인 | 사용자 |
| PR #42는 지휘 쪽 리뷰 🟡 5개를 고친 뒤 머지(AI 추천은 「머지 후 후속」) | 사용자 |

## 12. 결과 (2026-12-10)

| 확인 | 결과 |
|---|---|
| 두 kit `./gradlew ktlintCheck test` | 초록, kit마다 95건 실패 0 |
| 위반 픽스처 빨강 · 통과 픽스처 초록 | `ArchRulesTest` 49건 · `ConventionFilesTest` 24건 통과(위반 단언은 빈 대상 위반을 거르고 위반 자리 이름까지 본다) |
| 실제 파일 검사가 예시 수정 전에 빨강이었나 | F5 · F6: 예시 수정 전 커밋에서 빨강. F1: 이름 변경이 장치 커밋에 같이 들어가 따로 확인(`V1__`로 되돌리면 빨강) |
| F4 H2 | `testRuntimeOnly("com.h2database:h2")`를 넣으면 빨강 |
| 이미 막음 깨 보기 | 스냅샷(summary 한 글자) 빨강 · `KotlinRequiredSchemaConverter`(`@Component` 뗌) 빨강 · 어노테이션 대상 플래그(뺌) 초록(§7) |
| enumAsRef | 속성 단위 `@Schema(enumAsRef = true)`로 `$ref` 생성 확인. 웹 생성 타입 재생성 후 `pnpm verify` 초록(114건) |
| 새로 받기 빌드(임시 폴더 복사, Gradle 캐시 · Docker 이미지 있음) | `kotlin-spring` 26초 · `fullstack/apps/api` 26초 초록. 참고: main 기준 `kotlin-spring` 53초 |
| 새 맥락 리뷰 | 1회차 🔴 2 · 🟡 5 · 확인 필요 1 → 실제 설정 오탐 · 터짐 5건을 짝 테스트 먼저 쓰고 고침. 2회차(수정분) 🔴 2(A2가 본문 `val` 주입 · `@Resource`를 놓친 퇴행, A10 `*Impl` 오탐) · 🟡 3 → 고침, 놓쳤던 경우는 위반 픽스처로 박음. 3회차(수정분) 🔴 0 · 🟡 2 → A2 생성자 · 본문 같은 타입 짝짓기 퇴행은 짝 테스트 먼저 쓰고 고침(생성자의 필드 SET + 어노테이션 값 대조), 백틱 안 `#`는 한계. 4회차(지휘 쪽 리뷰, 사용자가 「고친 뒤 머지」 선택) 🟡 5 → A4 컬렉션 원소 enum · A6 Kotlin 표준 시계/난수 · F2 `*-key`와 참거짓/숫자 값 · F6 `ALTER` 컬럼 정의 · CI 두 kit 같음 검사를 짝 테스트 먼저 쓰고 고침. 고치며 생긴 A4 맵 키 오탐도 짝 테스트로 막음. 5회차(4회차 수정분) 🔴 0 · 🟡 3 → 이번 수정이 만든 거짓 위반 2건(A4 JSON 컬럼 Map, F2 SSL 키 파일 위치)과 A6 `Uuid.generateV4/V7` 빈틈을 짝 테스트 먼저 쓰고 고침. 6회차(5회차 수정분) 🔴 0 · 🟡 1 → `@JdbcTypeCode` 제외가 숫자 코드(순서 번호 저장)까지 빼던 퇴행을 짝 테스트 먼저 쓰고 고침(JSON · SQLXML만 뺌), `optional:` 값 건너뛰기도 뺌. 7회차 🔴 0 · 🟡 1(숫자 `@JdbcTypeCode` + `@Enumerated(STRING)`이 순서 번호 저장인데 통과) → 사용자가 허용 목록 방식 선택, 짝 테스트 먼저 쓰고 고침. 8회차 🔴 0 · 🟡 2(거짓 위반) → 사용자 지시대로 한계 표에 적음 |

### 알려진 한계 (이번에 고치지 않음)

| 장치 | 한계 |
|---|---|
| A2 | `javax.inject.Inject`는 보지 않는다(jakarta 전제). setter 주입(`@set:Value`)은 보지 않는다. 본문에 값을 넣어 둔 `@Autowired val x: Dep? = null`이 같은 타입 · 같은 값의 생성자 파라미터와 함께 있으면 놓칠 수 있다(추정) |
| A3 | 엔티티에 손으로 만든 `copy()`도 data class로 본다 |
| A4 | `@get:Enumerated`(getter 쪽)는 못 알아본다. `@MappedSuperclass` · `@Embeddable`의 enum 필드는 보지 않는다. `@Converter(autoApply = true)`가 적용되는 필드도 위반으로 본다. `Map` 값이 `List<Enum>`처럼 한 번 더 감싼 꼴(JPA 미지원)도 `@Enumerated`를 요구한다. `@Type`이 붙은 필드는 저장 꼴을 그 어노테이션이 정한다고 보고 뺀다. `@JdbcTypeCode`가 있으면 코드 값만 보고 끝내서, (1) enum 키 `Map`의 값 컬럼에 문자 · 숫자 코드를 달면 키가 `@MapKeyEnumerated(STRING)`이어도 위반으로 본다(우회: 값 컬럼에 `@Lob`). 반대로 허용 코드면 키에 `@MapKeyEnumerated`가 없어도 놓친다. (2) `ARRAY` · `JSON_ARRAY` · `XML_ARRAY`는 원소 저장 꼴을 `@Enumerated`가 정하는데, `@Enumerated(STRING)`을 달아도 위반으로 본다(우회: `@JdbcTypeCode(JSON)`). (3) `LONG32VARCHAR` · `LONG32NVARCHAR`는 이름 저장인데 허용 목록에 없다. 세 경우 모두 MySQL 8.4 실제 저장값으로 확인함(8회차 리뷰). `@OneToMany @MapKey` 엔티티 Map에도 `@MapKeyEnumerated`를 요구한다(달아도 부팅은 됨) |
| A6 | `OffsetDateTime.now` · `ZonedDateTime.now` · `LocalTime.now` · `System.currentTimeMillis`는 못 잡는다. 기본 난수를 안에서 쓰는 `xs.random()` · `shuffled()`도 못 잡는다 |
| A8 | `suspend` 핸들러는 바이트코드 반환이 `Object`라 위반으로 본다(kit에 coroutines 없음). 와일드카드 타입 인자(`ResponseEntity<*>`)는 걸리지 않는다(지휘 리뷰 확인) |
| A10 | 이름 규약을 안 따르면 규칙이 비어 있다. `@Configuration` 클래스(메타로 붙는 `@SpringBootApplication` 메인 클래스 포함) 안의 유료 호출은 보지 않는다. `*PaidClient` · `*PaidGateway` 상위 타입을 구현한 클래스는 대상에서 빠진다 |
| F2 | YAML을 줄 단위로 읽는다(여러 줄 값 · 앵커 못 봄). `${ENV:기본값}` 안의 리터럴 · `application.properties` · `hibernate.hbm2ddl.auto` · 카멜 표기 키는 못 잡는다. 숫자 · 참거짓으로만 된 실제 비밀값(숫자 PIN 등)과 `file:`로 시작하는 비밀 리터럴은 놓친다. 접두어 없는 키 파일 경로(`certificate-private-key: server.key`)는 위반으로 본다(`classpath:`를 붙이면 통과) |
| F3 | `server.servlet.context-path`를 쓰면 스펙 경로와 `.http` 경로가 어긋날 수 있다(미확인) |
| F5 | `components.schemas`만 본다(쿼리 파라미터 인라인 enum 못 잡음) |
| F6 | 컬럼 이름이 `comment`면 COMMENT 절이 없어도 놓친다. 스키마가 붙은 테이블 이름(`` `app`.`foo` ``)은 대상에서 빠진다. 백틱으로 감싼 이름 안의 따옴표 · `#`는 처리하지 않는다(`#` 줄 주석 자체는 처리한다). MySQL 실행 주석(`/*!80000 … */`)도 지워 그 안의 `COLLATE`를 못 본다. 공백 없는 `--`(`5--3`)도 주석으로 본다. `ALTER TABLE ... ADD (a INT, b INT)` 괄호 묶음 추가와 스키마가 붙은 `ALTER TABLE` 이름은 놓친다. `ADD PARTITION`은 컬럼으로 잘못 본다 |
| api-7 | 목록 API 상한은 글로만(D2). `fullstack/apps/api` `GET /api/articles`는 맨 배열 그대로 |
