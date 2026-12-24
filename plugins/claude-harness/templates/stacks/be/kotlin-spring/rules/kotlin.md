---
paths: ["**/*.kt", "**/*.kts"]
checked: 2026-12-20
---

# Kotlin 규칙

> 백엔드 공통 줄은 `api.md` · `db.md` · `domain.md` · `service.md`에 있다. 여기는 Kotlin 글자만.

## nullable

- **[kotlin-dto-nullable]** DTO 필드에는 업무에서 비어 있을 수 있을 때만 `?`를 붙인다. 엔티티의 `val id: Long? = null`은 저장 전이라는 JPA 사정이다. 응답 DTO의 `?`는 계약으로 새어 나가 화면이 null을 떠안는다
- **[kotlin-no-bang-bang]** 엔티티의 null은 DTO로 바꿀 때 한 번만 푼다: `id = requireNotNull(entity.id)`. `!!`를 여기저기 쓰지 않는다. 쓰면 실패하는 자리가 런타임 NPE로 흩어진다
- **[kotlin-request-nullable]** 위의 예외로, 요청 DTO의 필수 입력은 `val email: String? = null`에 `@NotBlank`(붙이는 자리는 다음 줄)로 받는다. non-null이면 값이 빠졌을 때 검증보다 먼저 400이 나서 검증 메시지가 없다
- **[kotlin-constraint-target]** 검증 어노테이션은 필드까지 붙게 쓴다. Kotlin 2.4 이상은 `@NotBlank`, 2.4 미만은 `@field:NotBlank`다. 빌드에 `-Xannotation-default-target`이 있으면 ⏬ `.claude/references/spring-pitfalls.md`를 본다. 틀리면 검증이 에러 없이 빠진다

## 클래스

- **[kotlin-entity-not-data]** 엔티티를 `data class`로 만들지 않는다. 자동 `equals` · `hashCode` · `toString`이 지연 로딩 연관을 건드린다. DTO는 `data class`다 (장치: archunit `entitiesAreNotDataClasses` @ `**/*.kt`)
- **[kotlin-proxy-plugins]** 엔티티 · 빈이 있는데 빌드 파일에 `kotlin("plugin.jpa")` · `kotlin("plugin.spring")`이 없으면 추가를 제안한다. 없으면 프록시가 안 돼 트랜잭션이 조용히 안 걸린다
- **[kotlin-constructor-injection]** 의존성은 생성자로 받는다. `@Autowired lateinit var`는 테스트에서 바꿔 끼우기 어렵고 빠진 것을 늦게 안다 (장치: archunit `noFieldInjection` @ `**/*.kt`)

## 로그 · 정규식

- **[kotlin-logger]** `println`을 쓰지 않고 로거로 남긴다(`log-no-stdout`). 로거는 클래스마다 하나, `LoggerFactory.getLogger(javaClass)`나 kotlin-logging으로 만든다. 요청 ID는 MDC로 붙인다. 바뀌는 값은 문장에 끼우지 않고 필드로 붙인다(`log-fixed-message`). SLF4J 로거면 `log.atWarn().setMessage("stock sync failed").addKeyValue("status", status).log()`다. 필드는 구조화 로그 형식(`logging.structured.format.console`)을 켠 곳에서 따로 찍힌다
- **[kotlin-no-word-boundary]** 마스킹 · 검출 정규식의 경계에 `\b` 대신 `(?<![A-Za-z0-9])`를 쓴다. JDK는 한글을 단어 문자로 봐서 `인증실패Bearer …`의 토큰이 안 가려진다

## 테스트

- **[kotlin-test-pair]** 테스트는 JUnit 5와 MockK로 쓰고, `src/main/kotlin/…/Foo.kt`의 짝은 `src/test/kotlin/…/FooTest.kt`다. 짝 테스트 훅이 이 이름을 본다
- **[kotlin-test-size]** 순수 로직은 단위, 컨트롤러는 `@WebMvcTest`, 쿼리 · 트랜잭션은 운영과 같은 엔진의 Testcontainers 통합으로 쓴다. H2는 쓰지 않는다(`db-same-engine-test`). `@SpringBootTest`는 핵심 흐름에만 쓴다. 다 띄우면 느려서 안 돌린다
- **[kotlin-no-prod-profile]** 테스트의 `@ActiveProfiles`에 운영 프로필을 넣지 않는다. 운영 DB에 붙을 수 있다
