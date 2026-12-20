---
paths: ["**/entity/**", "**/repository/**", "**/*Repository.kt", "**/*Entity.kt", "**/db/migration/**", "**/resources/application*.yml", "**/resources/application*.yaml", "**/service/**", "**/application/**", "**/worker/**", "**/scheduler/**", "**/listener/**", "**/*Service.kt", "**/*Worker.kt", "**/*Scheduler.kt", "**/*Listener.kt"]
checked: 2026-12-20
---

# 데이터 · 트랜잭션 규칙: Spring (JPA · Flyway)

> 공통 줄과 이유는 `db.md` · `service.md`에 있다. 여기는 그 규칙을 Spring에서 쓰는 글자와 Spring만의 함정이다.

| 규칙 | Spring 글자 |
|---|---|
| `db-migration-only` | Flyway, `ddl-auto: validate` |
| `db-version-timestamp` | `V20261008120000__의도.sql`. 이른 버전이 늦게 오면 Flyway가 「outOfOrder」로 거부한다 |
| `db-enum-by-name` | `@Enumerated(EnumType.STRING)`. 기본값이 번호 저장이다 |
| `db-zoned-time` | `Instant` 또는 `OffsetDateTime`. `LocalDateTime`은 시간대가 없다 |
| `db-session-timezone` | `spring.datasource.hikari.connection-init-sql: "SET time_zone = '…'"` |
| `db-aggregate-null-row` | 집계는 `JdbcClient`의 `.single()` 대신 `.list().firstOrNull()` |
| `secret-env-only` | yml에서는 `${ENV}`로만 |
| `job-record-separately` | 실패해도 남아야 하는 기록은 `propagation = REQUIRES_NEW` |
| `job-after-commit` | `afterCommit` 또는 `@TransactionalEventListener(phase = AFTER_COMMIT)` |

- **[spring-tx-not-private]** `@Transactional`을 `private` 메서드에 붙이지 않는다. 프록시가 못 가로채 조용히 안 듣는다 (장치: archunit `transactionalIsNotPrivate` @ `**/*.kt`)
- **[spring-tx-on-service]** `@Transactional`은 서비스의 public 메서드에 붙이고, 조회는 `readOnly = true`로 둔다. 컨트롤러나 저장소마다 붙이면 한 업무가 여러 트랜잭션으로 쪼개진다
- **[spring-no-self-call]** `@Transactional` · `@Cacheable` · `@Async`의 효과가 필요한 호출은 다른 빈을 거친다. 같은 클래스 안에서 부르거나 `private`에 붙이면 프록시를 안 거쳐 조용히 안 듣는다
