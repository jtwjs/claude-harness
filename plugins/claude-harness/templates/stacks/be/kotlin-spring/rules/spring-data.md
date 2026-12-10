---
paths: ["**/entity/**", "**/repository/**", "**/*Repository.kt", "**/*Entity.kt", "**/db/migration/**", "**/resources/application*.yml", "**/resources/application*.yaml", "**/service/**", "**/application/**", "**/worker/**", "**/scheduler/**", "**/listener/**", "**/*Service.kt", "**/*Worker.kt", "**/*Scheduler.kt", "**/*Listener.kt"]
---

# 데이터 · 트랜잭션 규칙 — Spring (JPA · Flyway)

> 공통 줄은 `db.md` · `service.md`에 있다. 여기는 Spring · JPA · Flyway 글자만.

## 스키마 · 매핑

- 마이그레이션은 Flyway, `ddl-auto`는 `validate`.
- 파일 이름: `db/migration/V20261008120000__의도.sql`. 순번(`V3__`)이 겹치면 "more than one migration with version"으로 깨진다. 운영에 먼저 적용한 버전 때문에 거부되는 것은 Flyway 「outOfOrder」다.
- `@Enumerated(EnumType.STRING)` 필수. 기본 ORDINAL이 순서 번호 저장이다.
- 시각은 `Instant`(또는 `OffsetDateTime`). `LocalDateTime`은 시간대가 없다.
- 세션 시간대 고정: `spring.datasource.hikari.connection-init-sql: "SET time_zone = '<기존 데이터가 쓰인 시간대>'"`.
- 집계의 NULL 한 행: `JdbcClient` `.single()`이 터진다 → `.list().firstOrNull()`로 읽는다.
- yml의 비밀값은 `${ENV}`로만.

## 트랜잭션

- `@Transactional`은 서비스의 public 메서드에. 조회는 `readOnly = true`.
- `@Transactional`·`@Cacheable`·`@Async`는 **프록시가 가로챌 때만** 동작한다. 같은 클래스 안에서 `this.foo()`로 부르거나 `private`이면 조용히 무효다. 필요하면 별도 빈으로 뺀다.
- 실패해도 남아야 하는 기록(작업 원장·실패 로그)은 `propagation = REQUIRES_NEW`로 따로 커밋한다. 기본값이면 본 작업과 함께 롤백돼 흔적이 사라진다.
- 커밋 뒤 발행은 `afterCommit` 또는 `@TransactionalEventListener(phase = AFTER_COMMIT)`.
