# 줄 지도 — 옛 백엔드 규칙 → 새 자리 (bdl step 1)

> 옛 자리 줄 번호는 2141362 기준이다(`git show 2141362:plugins/claude-harness/templates/<옛 경로>`). 옛 경로 앞 `ks/`는 `stacks/kotlin-spring/rules/`, `ns/`는 `stacks/nestjs/rules/`다. 새 경로 앞 `be/`는 `stacks/be/rules/`, `ks/`는 `stacks/be/kotlin-spring/rules/`, `ns/`는 `stacks/be/nestjs/rules/`다. 나누는 단위는 ADR-052 D2(절 단위), 줄마다 어디로 가는지는 설계서 「질문 재료 2」를 따랐다.
>
> 「바뀐 것」: 그대로 = 글자 그대로 옮김 · 스택 글자 뺌 = 공통 층으로 올리며 프레임워크 이름 · API만 뺌(뜻은 같다) · 스택 글자만 = 공통 줄에서 뺀 프레임워크 글자를 스택 파일에 남김 · 갈라짐 = 한 줄이 공통 · 스택 두 행으로 감.

## `ks/api.md`

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `ks/api.md:2` paths | `be/api.md:2` · `ks/spring-api.md:2` | 공통은 `**/*.controller.ts` · `**/*.dto.ts` 더함, 스택은 `**/http/*.http` 뺀 부분 집합 | step 1 작업 2 · 3 |
| `ks/api.md:9` 컨트롤러는 검증 · 인증 · 호출 · 응답만 | `be/api.md` 「컨트롤러」 1 | 그대로 | 질문 재료 2 컨트롤러 일곱 줄 |
| `ks/api.md:10` 엔티티를 응답으로 안 냄 | `be/api.md` 「컨트롤러」 2 | 그대로 | 〃 |
| `ks/api.md:11` 30초 넘는 일은 202 | `be/api.md` 「컨트롤러」 3 | 그대로 | 〃 |
| `ks/api.md:12` 응답 코드 | `be/api.md` 「컨트롤러」 4 | 그대로 | 〃 |
| `ks/api.md:13` 에러는 한 곳 · 같은 모양 | `be/api.md` 「컨트롤러」 5 · `ks/spring-api.md` 「컨트롤러」 1 | 갈라짐: `@RestControllerAdvice` · `ProblemDetail`은 스택 | 〃 |
| `ks/api.md:14` 빈 결과는 빈 200 | `be/api.md` 「컨트롤러」 6 | 그대로 | 〃 |
| `ks/api.md:15` 목록 상한 · 잘림 표시 | `be/api.md` 「컨트롤러」 7 | 그대로 | 〃 |
| `ks/api.md:19` 계약은 생성물 · 스냅샷 테스트 · 재생성 명령 | `be/api.md` 「계약」 1 · `ks/spring-api.md` 「계약」 1 | 갈라짐: springdoc 경로 · `OpenApiContractTest` · gradle 명령 · 실측 출처는 스택 | 질문 재료 2 계약은 생성물 / springdoc 명령 |
| `ks/api.md:20` 에러 응답도 계약 | `be/api.md` 「계약」 2 · `ks/spring-api.md` 「계약」 2 | 갈라짐: `@ApiResponse` 예는 스택 | 질문 재료 2 오류 응답도 계약 / `@ApiResponse` |
| `ks/api.md:21` 응답 타입에 Any 금지 | `be/api.md` 「계약」 3 · `ks/spring-api.md` 「계약」 3 | 갈라짐: `Map<String, Any>` · `Any` 글자는 스택 | 질문 재료 2 any 금지 |
| `ks/api.md:22` `@Operation` · `@Schema` 설명 | `ks/spring-api.md` 「계약」 4 | 그대로 | 질문 재료 2 `@Operation` · `@Schema` → 스택 |
| `ks/api.md:23` springdoc 2.8.17 미만 nullable | `ks/spring-api.md` 「계약」 5 | 그대로 | 질문 재료 2 버전별 nullable |
| `ks/api.md:24` springdoc 3.x required | `ks/spring-api.md` 「계약」 6 | 그대로 | 질문 재료 2 required |
| `ks/api.md:25` enum은 이름 있는 스키마 | `be/api.md` 「계약」 4 · `ks/spring-api.md` 「계약」 7 | 갈라짐: `@Schema(enumAsRef = true)`는 스택 | 질문 재료 2 enum 이름 있는 스키마 |
| `ks/api.md:29` `.http` 손 확인 | `be/api.md` 「손 확인」 1 | 그대로 | 질문 재료 2 `.http` 손 확인 |

## `ks/db.md`

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `ks/db.md:2` paths | `be/db.md:2` · `ks/spring-data.md:2` | 공통은 `**/*.entity.ts` · `**/*.repository.ts` · `**/migrations/**` 더함, 스택은 옛 값 그대로(+ 옛 `service.md` paths) | step 1 작업 2 · 3 |
| `ks/db.md:9` 마이그레이션 파일로만 · `ddl-auto: validate` | `be/db.md` 「스키마」 1 · `ks/spring-data.md` 「스키마 · 매핑」 1 | 갈라짐: Flyway · `ddl-auto`는 스택 | 질문 재료 2 스키마 다섯 줄 / Flyway · `ddl-auto` |
| `ks/db.md:10` 타임스탬프 버전 | `be/db.md` 「스키마」 2 · `ks/spring-data.md` 「스키마 · 매핑」 2 | 갈라짐: `V…__의도.sql` 파일 이름 · Flyway 오류 글자는 스택 | 〃 |
| `ks/db.md:11` 운영에 먼저 적용 안 함 | `be/db.md` 「스키마」 3 · `ks/spring-data.md` 「스키마 · 매핑」 2 | 갈라짐: `outOfOrder`는 스택 | 〃 |
| `ks/db.md:12` 컬럼 삭제는 두 배포 | `be/db.md` 「스키마」 4 | 그대로 | 〃 |
| `ks/db.md:13` 적용된 파일 안 고침 | `be/db.md` 「스키마」 5 | 그대로 | 〃 |
| `ks/db.md:17` 테이블 · PK · 자연 키 | `be/db.md` 「이름」 1 | 그대로 | 질문 재료 2 이름 규칙 |
| `ks/db.md:18` 같은 역할은 같은 이름 | `be/db.md` 「이름」 2 | 그대로 | 〃 |
| `ks/db.md:19` COMMENT | `be/db.md` 「이름」 3 | 그대로 | 〃 |
| `ks/db.md:20` 인덱스 이름 | `be/db.md` 「이름」 4 | 그대로 | 〃 |
| `ks/db.md:21` 콜레이션 명시 | `be/db.md` 「이름」 5 | 그대로 | 〃 |
| `ks/db.md:25` enum은 이름으로 저장 | `be/db.md` 「저장 값」 1 · `ks/spring-data.md` 「스키마 · 매핑」 3 | 갈라짐: `@Enumerated(EnumType.STRING)` · ORDINAL은 스택. 절 이름 「매핑」→「저장 값」 | 질문 재료 2 enum은 이름으로 / `@Enumerated` |
| `ks/db.md:26` 시각은 시간대 있는 타입 | `be/db.md` 「저장 값」 2 · `ks/spring-data.md` 「스키마 · 매핑」 4 | 갈라짐: `Instant` · `LocalDateTime`은 스택 | 질문 재료 2 시간대 있는 타입 / `Instant` |
| `ks/db.md:27` 세션 시간대 고정 | `be/db.md` 「저장 값」 3 · `ks/spring-data.md` 「스키마 · 매핑」 5 | 갈라짐: Hikari 설정 줄은 스택 | 질문 재료 2 Hikari 세션 시간대 |
| `ks/db.md:28` 집계는 NULL 한 행 | `be/db.md` 「저장 값」 4 · `ks/spring-data.md` 「스키마 · 매핑」 6 | 갈라짐: `JdbcClient` `.single()` → `.list().firstOrNull()`은 스택 | 질문 재료 2 집계 / `JdbcClient` |
| `ks/db.md:29` 콤마 문자열 금지 | `be/db.md` 「저장 값」 5 | 그대로 | 질문 재료 2 |
| `ks/db.md:33` status enum + 전이표 | `be/db.md` 「상태와 동시성」 1 | 그대로 | 질문 재료 2 상태와 동시성 전체 |
| `ks/db.md:34` 중복 방지 두 겹 | `be/db.md` 「상태와 동시성」 2 | 그대로 | 〃 |
| `ks/db.md:35` MySQL 부분 인덱스 | `be/db.md` 「상태와 동시성」 3 | 「MySQL엔」→「MySQL이면」 조건 | 질문 재료 2 MySQL 줄은 조건 |
| `ks/db.md:36` 조건부 UPDATE | `be/db.md` 「상태와 동시성」 4 | 그대로 | 질문 재료 2 |
| `ks/db.md:40` 프로필 이름을 믿지 않음 | `be/db.md` 「설정 · 테스트 DB」 1 | 스택 글자 뺌: 「datasource 호스트」→「DB 접속 호스트」 | 질문 재료 2 설정 |
| `ks/db.md:41` 비밀값은 `${ENV}`로만 | `be/db.md` 「설정 · 테스트 DB」 2 · `ks/spring-data.md` 「스키마 · 매핑」 7 | 갈라짐: yml `${ENV}`는 스택 | 〃 |

## `ks/service.md`

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `ks/service.md:2` paths | `be/service.md:2` · `ks/spring-data.md:2` | 공통은 `**/*.service.ts` 더함, 스택은 옛 값 그대로 | step 1 작업 2 · 3 |
| `ks/service.md:9` `@Transactional` 자리 · `readOnly` | `ks/spring-data.md` 「트랜잭션」 1 | 그대로 | 질문 재료 2 `@Transactional` 자리 · `readOnly` |
| `ks/service.md:10` 트랜잭션 안 외부 호출 금지 | `be/service.md` 「트랜잭션」 1 | 그대로 | 질문 재료 2 |
| `ks/service.md:11` 프록시 함정 | `ks/spring-data.md` 「트랜잭션」 2 | 그대로 | 질문 재료 2 프록시 함정 |
| `ks/service.md:12` 실패해도 남을 기록은 따로 커밋 | `be/service.md` 「트랜잭션」 2 · `ks/spring-data.md` 「트랜잭션」 3 | 갈라짐: `REQUIRES_NEW`는 스택 | 질문 재료 2 / `REQUIRES_NEW` |
| `ks/service.md:13` 커밋 뒤 발행 | `be/service.md` 「트랜잭션」 3 · `ks/spring-data.md` 「트랜잭션」 4 | 갈라짐: `afterCommit` · `@TransactionalEventListener`는 스택 | 질문 재료 2 / `afterCommit` |
| `ks/service.md:17` 단계마다 원장 한 행 | `be/service.md` 「작업(잡) 처리」 1 | 그대로 | 질문 재료 2 작업 처리 전체 |
| `ks/service.md:18` 재배달 가정 · 멱등 | `be/service.md` 「작업(잡) 처리」 2 | 그대로 | 〃 |
| `ks/service.md:19` 바깥에 흔적이 남는 작업 | `be/service.md` 「작업(잡) 처리」 3 | 그대로 | 〃 |
| `ks/service.md:23` 0개 결과를 성공으로 안 넘김 | `be/service.md` 「성공 위장 금지」 1 | 그대로 | 질문 재료 2 성공 위장 금지 |
| `ks/service.md:24` 돈 나가는 호출은 입구 하나 · ArchUnit | `be/service.md` 「성공 위장 금지」 2 · `ks/spring-domain.md` 「모양」 첫 불렛 | 갈라짐: 「ArchUnit 테스트」→ 공통은 「구조 테스트」, ArchUnit은 스택 | 〃 |

## `ks/domain.md`

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `ks/domain.md:2` paths | `be/domain.md:2` · `ks/spring-domain.md:2` | 공통은 `**/*.service.ts` 더함(옛 `ns/domain.md` paths를 덮음), 스택은 옛 값 그대로 | step 1 작업 2 · 3 |
| `ks/domain.md:5` 제목 | `be/domain.md:5` | 그대로 | |
| `ks/domain.md:7` 판정 근거 `functional-programming.md` | `be/domain.md` 머리 단락 · `ks/spring-domain.md` 머리 인용 | 스택 글자 뺌: 「여기는 Kotlin · Spring 자리만」→「두 스택 공통 자리만」 | 질문 재료 2 |
| `ks/domain.md:9` 함수 3층 자리 · 람다는 `private fun` | `be/domain.md` 「함수 3층 자리」 · `ks/spring-domain.md` 「함수 3층 자리」 | 갈라짐: 최상위 · 확장 함수 · `private fun`은 스택 | 질문 재료 2 Kotlin 모양 → 스택 |
| `ks/domain.md:13` 만든다 | `be/domain.md` 「언제」 1 | 그대로 | 질문 재료 2 언제 만드나 |
| `ks/domain.md:14` 안 만든다(읽기) | `be/domain.md` 「언제」 2 | 그대로 | 〃 |
| `ks/domain.md:15` 규칙 없는 CRUD | `be/domain.md` 「언제」 3 | 그대로 | 〃 |
| `ks/domain.md:16` 왜 | `be/domain.md` 「언제」 4 | 그대로 | 〃 |
| `ks/domain.md:20-29` Kotlin 코드 블록 | `ks/spring-domain.md` 「모양」 코드 블록 · `be/domain.md` 「모양」 1 | 갈라짐: 코드는 스택, 「불변 값 · 순수 `decide` · 수락/거절 · 시각 · ID는 인자」 뜻은 공통 글로 | 질문 재료 2 Kotlin 모양 → 스택 |
| `ks/domain.md:31` `domain/`은 Spring · JPA import 안 함 · ArchUnit | `be/domain.md` 「모양」 2 · `ks/spring-domain.md` 「모양」 1 | 갈라짐: Spring · JPA · ArchUnit은 스택 | 질문 재료 2 ArchUnit → 스택 |
| `ks/domain.md:32` 매핑 함수 하나 · 엔티티는 가변 | `be/domain.md` 「모양」 3 · `ks/spring-domain.md` 「모양」 2 | 갈라짐: 「JPA 사정」→ 공통은 「ORM 사정」 | 질문 재료 2 |
| `ks/domain.md:36` 읽기 경로 · `readOnly` | `be/domain.md` 「읽기 경로」 1 · `ks/spring-domain.md` 「모양」 3 | 갈라짐: `readOnly = true`는 스택 | 질문 재료 2 읽기 경로 |
| `ks/domain.md:38` 소비자 둘 이상이면 행 타입 | `be/domain.md` 「읽기 경로」 2 | 그대로 | 〃 |
| `ks/domain.md:42` 껍질 흐름 | `be/domain.md` 「서비스 = 껍질」 1 | `Accepted` · `Rejected`→「수락」 · 「거절」(두 스택 이름 꼴이 달라서) | 질문 재료 2 서비스 껍질 |
| `ks/domain.md:44` 감사 로그는 거절이어도 | `be/domain.md` 「서비스 = 껍질」 2 | 〃 | 〃 |
| `ks/domain.md:45` 멱등 선점 INSERT | `be/domain.md` 「서비스 = 껍질」 3 | 그대로 | 〃 |
| `ks/domain.md:47` 🔴 `decide` 전에 상태 안 바꿈 | `be/domain.md` 「서비스 = 껍질」 4 · `ks/spring-domain.md` 「모양」 4 | 갈라짐: `@Transactional`은 스택, 공통은 「트랜잭션은 예외에만 롤백」 | 〃 |
| `ks/domain.md:48` `Clock` 빈 | `ks/spring-domain.md` 「모양」 5 | 그대로 | 질문 재료 2 `Clock` → 스택 |
| `ks/domain.md:52-55` 실패 표 | `be/domain.md` 「실패」 표 | `Rejected` 값 →「거절 값」 | 질문 재료 2 실패 값/예외 표 |
| `ks/domain.md:57` `when (decision)` · sealed | `be/domain.md` 「실패」 끝 줄 · `ks/spring-domain.md` 「모양」 6 | 갈라짐: `when` · sealed는 스택 | 〃 |
| `ks/domain.md:61` `decide` 목 0개 단위 테스트 | `be/domain.md` 「테스트」 1 | 그대로 | 질문 재료 2 |
| `ks/domain.md:62` 안 한다 | `be/domain.md` 「테스트」 2 · `ks/spring-domain.md` 「모양」 7 | 갈라짐: Arrow 이름은 스택 | 〃 |

## `ks/kotlin.md`

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `ks/kotlin.md:2` paths | `ks/kotlin.md:2` | 그대로 | |
| `ks/kotlin.md:9-13` nullable 다섯 줄 | `ks/kotlin.md` 「nullable」 | 그대로 | 질문 재료 2 나머지 그대로 |
| `ks/kotlin.md:17-19` 클래스 세 줄 | `ks/kotlin.md` 「클래스」 | 그대로 | 〃 |
| `ks/kotlin.md:23` `println` 금지 · 로거 하나 | `be/service.md` 「로그」 1 · `ks/kotlin.md` 「로그」 3 | 갈라짐: `println` · `LoggerFactory` · kotlin-logging은 스택 | 질문 재료 2 로그 원칙 → 공통 |
| `ks/kotlin.md:24` 요청 ID(MDC) · 비밀값 안 찍기 | `be/service.md` 「로그」 2 · `ks/kotlin.md` 「로그」 2 · 4 | 갈라짐: MDC는 스택. 비밀값 줄은 `kotlin.md`에도 남김(실리는 범위 유지) | 〃 · 리뷰 1회차 |
| `ks/kotlin.md:25` 로그 레벨 | `be/service.md` 「로그」 3 | 그대로 | 〃 |
| `ks/kotlin.md:29` 정규식 `\b` | `ks/kotlin.md` 「정규식」 | 그대로 | 질문 재료 2 나머지 그대로 |
| `ks/kotlin.md:33` JUnit 5 · 짝 | `ks/kotlin.md` 「테스트」 1 | 그대로 | 〃 |
| `ks/kotlin.md:34` 크기별 · Testcontainers · H2 금지 | `ks/kotlin.md` 「테스트」 2(그대로) · `be/db.md` 「설정 · 테스트 DB」 3(공통 뜻) | 스택 줄은 그대로 두고, 「테스트 DB는 운영과 같은 엔진」을 공통 줄로 더함 | 질문 재료 2 테스트 DB → `db.md` |
| `ks/kotlin.md:35` `@SpringBootTest` | `ks/kotlin.md` 「테스트」 3 | 그대로 | 질문 재료 2 나머지 그대로 |

## `ns/domain.md`

| 옛 자리 | 새 자리 | 바뀐 것 | 근거 |
|---|---|---|---|
| `ns/domain.md:2` paths | `ns/nestjs.md:2` · (`be/domain.md:2`가 덮음) | 스택은 그대로 | step 1 작업 3 |
| `ns/domain.md:5` 제목 | `ns/nestjs.md:5` | 「도메인 — NestJS 모양」 | |
| `ns/domain.md:7` 판정 근거 | `be/domain.md` 머리 단락 · `ns/nestjs.md` 머리 인용 | 공통 판으로 합침 | 질문 재료 2 |
| `ns/domain.md:9` 함수 3층 자리 | `ns/nestjs.md` 「함수 3층 자리」 | 그대로 | 질문 재료 2 TS 모양 → 스택 |
| `ns/domain.md:13-15` 언제 세 줄 | `be/domain.md` 「언제」 1-4 | 같은 뜻의 Kotlin 판 줄과 합침 | 질문 재료 2 언제 만드나 → 공통 한 벌 |
| `ns/domain.md:19-27` TS 코드 블록 | `ns/nestjs.md` 「모양」 코드 블록 | 그대로 | 질문 재료 2 TS 모양 |
| `ns/domain.md:29` `@nestjs/*` · ORM import 안 함 · `@Injectable` | `ns/nestjs.md` 「모양」 1 · `be/domain.md` 「모양」 2 | 그대로(스택), 공통 뜻은 Kotlin 판과 합침 | 〃 |
| `ns/domain.md:30-34` lint 조각 · ⚠️ 미실측 | `ns/nestjs.md` 「모양」 2 | 그대로 | 질문 재료 2 lint 조각 |
| `ns/domain.md:38` 읽기 경로 · 행 타입 | `be/domain.md` 「읽기 경로」 1-2 | Kotlin 판과 합침 | 질문 재료 2 읽기 경로 → 공통 |
| `ns/domain.md:42` 껍질 · 감사 로그 · 멱등 선점 · 🔴 | `be/domain.md` 「서비스 = 껍질」 1-4 | Kotlin 판과 합침 | 질문 재료 2 서비스 껍질 → 공통 |
| `ns/domain.md:46` `switch (decision.kind)` · `never` · 예외 필터 | `ns/nestjs.md` 「실패」 · `be/domain.md` 「실패」 | 갈라짐: 분기 · 필터 글자는 스택, 값/예외 판정은 공통 표 | 질문 재료 2 예외 필터 → 스택 |
| `ns/domain.md:50` 목 0개 · 안 한다(fp-ts) | `be/domain.md` 「테스트」 1-2 · `ns/nestjs.md` 「안 하는 것」 | 갈라짐: fp-ts 이름은 스택 | 질문 재료 2 |

버린 줄: 없음.

## 바이트

| 새 규칙 파일 | 바이트 |
|---|---|
| `stacks/be/rules/api.md` | 2331 |
| `stacks/be/rules/db.md` | 4081 |
| `stacks/be/rules/domain.md` | 3514 |
| `stacks/be/rules/service.md` | 1963 |
| `stacks/be/kotlin-spring/rules/kotlin.md` | 3034 |
| `stacks/be/kotlin-spring/rules/spring-api.md` | 1753 |
| `stacks/be/kotlin-spring/rules/spring-data.md` | 1899 |
| `stacks/be/kotlin-spring/rules/spring-domain.md` | 1535 |
| `stacks/be/nestjs/rules/nestjs.md` | 1385 |
