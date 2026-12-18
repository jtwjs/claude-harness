package dev.stackkits.app

import com.tngtech.archunit.base.DescribedPredicate
import com.tngtech.archunit.core.domain.JavaClass
import com.tngtech.archunit.core.domain.JavaEnumConstant
import com.tngtech.archunit.core.domain.JavaField
import com.tngtech.archunit.core.domain.JavaFieldAccess
import com.tngtech.archunit.core.domain.JavaMethod
import com.tngtech.archunit.core.domain.JavaMethodCall
import com.tngtech.archunit.core.domain.JavaModifier
import com.tngtech.archunit.core.domain.JavaParameterizedType
import com.tngtech.archunit.core.domain.JavaType
import com.tngtech.archunit.lang.ArchCondition
import com.tngtech.archunit.lang.ArchRule
import com.tngtech.archunit.lang.ConditionEvents
import com.tngtech.archunit.lang.SimpleConditionEvent
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.fields
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.methods
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noFields
import com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noMethods
import org.hibernate.type.SqlTypes
import java.time.LocalDateTime

// 하네스 백엔드 팩 규칙 중 기계로 판정되는 것. 규칙 정의는 여기 한곳 — ArchitectureTest 가 main 코드에 걸고, ArchRulesTest 가 픽스처로 실제로 잡는지 본다.
// allowEmptyShould(true): 예시 도메인을 지워 대상이 0개여도 실패하지 않게. domainIsPure 만 예외(아래 주석).
object ArchRules {
    private const val ENTITY = "jakarta.persistence.Entity"
    private const val REST_CONTROLLER = "org.springframework.web.bind.annotation.RestController"

    // 컨트롤러는 리포지토리를 직접 쓰지 않는다
    val controllersDoNotUseRepositories: ArchRule =
        noClasses()
            .that()
            .haveSimpleNameEndingWith("Controller")
            .should()
            .dependOnClassesThat()
            .haveSimpleNameEndingWith("Repository")
            .allowEmptyShould(true)

    // 서비스는 웹 계층에 의존하지 않는다
    val servicesDoNotDependOnWeb: ArchRule =
        noClasses()
            .that()
            .haveSimpleNameEndingWith("Service")
            .should()
            .dependOnClassesThat()
            .resideInAPackage("org.springframework.web..")
            .allowEmptyShould(true)

    // allowEmptyShould 를 두지 않는다 — domain 클래스가 0개면 규칙이 깨져도 빨강이 날 자리가 없다(예시: article/domain)
    // domain 패키지는 Spring · JPA 를 모른다 — 규칙 계산(decide)은 순수 함수로 남긴다
    val domainIsPure: ArchRule =
        noClasses()
            .that()
            .resideInAPackage("..domain..")
            .should()
            .dependOnClassesThat()
            .resideInAnyPackage("org.springframework..", "jakarta.persistence..")

    // A1 표준 출력 금지 — 로거를 쓴다(요청 ID 가 같이 찍힌다).
    // Kotlin print/println 은 인라인 함수라 바이트코드에서 System.out 접근으로 남는다 — 위 두 줄이 잡는다.
    // ConsoleKt 호출 분기는 인라인되지 않는 경우(다른 컴파일러 · 함수 참조 등)를 위한 예비다
    val noStandardStreams: ArchRule =
        noClasses()
            .should()
            .accessField(System::class.java, "out")
            .orShould()
            .accessField(System::class.java, "err")
            .orShould()
            .callMethodWhere(
                describe<JavaMethodCall>("call kotlin.io.ConsoleKt.print/println") {
                    it.targetOwner.fullName == "kotlin.io.ConsoleKt" && it.name in setOf("print", "println")
                },
            ).allowEmptyShould(true)

    // A2 필드 주입 금지 — 생성자 주입만(Spring 은 final 필드에도 주입하므로 val 도 본다).
    // Kotlin 2.4 부터 기본 규칙(param-property)이라 생성자 속성의 @Value 는 파라미터와 필드 둘 다에 붙는다:
    // 생성자가 그 필드에 값을 넣고(SET), 같은 어노테이션 · 같은 타입 · 같은 어노테이션 값의 파라미터가 있으면 생성자 주입으로 보고 뺀다
    private val injectionAnnotations =
        listOf(
            "org.springframework.beans.factory.annotation.Autowired",
            "org.springframework.beans.factory.annotation.Value",
            "jakarta.inject.Inject",
            "jakarta.annotation.Resource",
        )

    val noFieldInjection: ArchRule =
        fields()
            .should(
                condition<JavaField>("not be injected into fields") { field, events ->
                    val injected =
                        injectionAnnotations.filter { field.isAnnotatedWith(it) }.filterNot { annotation ->
                            val properties = field.getAnnotationOfType(annotation).properties
                            field.owner.constructors.any { ctor ->
                                val setsField =
                                    ctor.fieldAccesses.any {
                                        it.accessType == JavaFieldAccess.AccessType.SET &&
                                            it.target.name == field.name &&
                                            it.target.owner == field.owner
                                    }
                                setsField &&
                                    ctor.parameters.any {
                                        it.rawType == field.rawType &&
                                            it.isAnnotatedWith(annotation) &&
                                            it.getAnnotationOfType(annotation).properties == properties
                                    }
                            }
                        }
                    if (injected.isNotEmpty()) {
                        val names = injected.joinToString { "@" + it.substringAfterLast('.') }
                        events.add(SimpleConditionEvent.violated(field, "${field.fullName} 에 필드 주입($names) — 생성자 주입으로"))
                    }
                },
            ).allowEmptyShould(true)

    // A3 엔티티는 data class 가 아니다 — equals/hashCode 가 지연 로딩 · 저장 전 id 와 엉킨다. copy · component1 은 data class 의 바이트코드 흔적
    val entitiesAreNotDataClasses: ArchRule =
        classes()
            .that()
            .areAnnotatedWith(ENTITY)
            .should(
                condition<JavaClass>("not be data classes") { cls, events ->
                    val marks = cls.methods.map { it.name }.filter { it == "copy" || it == "component1" }
                    if (marks.isNotEmpty()) {
                        events.add(SimpleConditionEvent.violated(cls, "${cls.fullName} 는 data class 다(${marks.joinToString()})"))
                    }
                },
            ).allowEmptyShould(true)

    // A4 엔티티의 enum 은 이름으로 저장 — ORDINAL(기본값)은 enum 순서가 바뀌면 기존 행이 조용히 틀어진다
    val entityEnumsAreStoredByName: ArchRule =
        fields()
            .that()
            .areDeclaredInClassesThat()
            .areAnnotatedWith(ENTITY)
            .and()
            .areNotStatic()
            .and()
            .areNotAnnotatedWith("jakarta.persistence.Convert") // 변환기가 저장 꼴을 정한다
            .and()
            .areNotAnnotatedWith("org.hibernate.annotations.Type")
            .and()
            .areNotAnnotatedWith("jakarta.persistence.Transient") // 저장하지 않는다
            .and()
            .doNotHaveModifier(JavaModifier.TRANSIENT) // @kotlin.jvm.Transient 도 저장하지 않는다
            // 컬렉션(@ElementCollection)의 원소 enum 도 기본은 ORDINAL 이라 타입 인자까지 본다
            .and(describe<JavaField>("have an enum type or enum elements") { f -> f.type.hasEnum() })
            .should(
                condition<JavaField>("store enums by name") { field, events ->
                    // @JdbcTypeCode 가 있으면 저장 꼴을 그 값이 정한다(Hibernate 7 에서 @Enumerated 보다 이긴다) — 값으로만 판정
                    val jdbcTypeCode = field.tryGetAnnotationOfType(JDBC_TYPE_CODE).flatMap { it.get("value") }.orElse(null)
                    if (field.isAnnotatedWith(JDBC_TYPE_CODE)) {
                        if (jdbcTypeCode !in jdbcTypeCodesStoringByName) {
                            events.add(
                                SimpleConditionEvent.violated(
                                    field,
                                    "${field.fullName} 의 @JdbcTypeCode 는 이름으로 저장하지 않는다 — 떼거나 문자 계열 코드를 쓴다",
                                ),
                            )
                        }
                        return@condition
                    }
                    // Map 은 키(@MapKeyEnumerated)와 값(@Enumerated)을 따로 본다. 나머지는 @Enumerated
                    val args = (field.type as? JavaParameterizedType)?.actualTypeArguments
                    val isMap = field.rawType.isAssignableTo(Map::class.java) && args?.size == 2
                    val required =
                        if (isMap) {
                            listOfNotNull(
                                "jakarta.persistence.MapKeyEnumerated".takeIf { args[0].hasEnum() },
                                "jakarta.persistence.Enumerated".takeIf { args[1].hasEnum() },
                            )
                        } else {
                            listOf("jakarta.persistence.Enumerated")
                        }
                    required.filterNot { field.storesByName(it) }.forEach { annotation ->
                        val name = annotation.substringAfterLast('.')
                        events.add(SimpleConditionEvent.violated(field, "${field.fullName} 에 @$name(EnumType.STRING) 이 없다"))
                    }
                },
            ).allowEmptyShould(true)

    private const val JDBC_TYPE_CODE = "org.hibernate.annotations.JdbcTypeCode"

    // 이름(문자)이나 문서로 저장하는 코드. JSON · SQLXML 은 통째 저장이라 여기에 @Enumerated 를 달면 Hibernate 가 부팅에 실패한다(Map)
    private val jdbcTypeCodesStoringByName =
        setOf(
            SqlTypes.JSON,
            SqlTypes.SQLXML,
            SqlTypes.VARCHAR,
            SqlTypes.CHAR,
            SqlTypes.NVARCHAR,
            SqlTypes.NCHAR,
            SqlTypes.LONGVARCHAR,
            SqlTypes.LONGNVARCHAR,
            SqlTypes.ENUM,
        )

    // A5 시각은 시간대 있는 타입(Instant) — LocalDateTime 은 서버 · DB 시간대에 따라 값이 달라진다
    val noLocalDateTime: ArchRule = noFields().should().haveRawType(LocalDateTime::class.java).allowEmptyShould(true)

    // A6 domain 은 현재 시각 · 난수 ID 를 직접 읽지 않는다 — 인자로 받아야 decide 가 순수하고 테스트가 고정된다
    val domainDoesNotReadClockOrRandom: ArchRule =
        noClasses()
            .that()
            .resideInAPackage("..domain..")
            .should()
            .callMethodWhere(
                describe<JavaMethodCall>("read the current time or a random id") {
                    val owner = it.targetOwner.fullName
                    when {
                        owner in setOf("java.time.Instant", "java.time.LocalDateTime", "java.time.LocalDate") -> it.name == "now"

                        owner == "java.time.Clock" -> it.name.startsWith("system")

                        owner == "java.util.UUID" -> it.name == "randomUUID"

                        owner == "kotlin.time.Clock${'$'}System" -> it.name == "now"

                        owner == "kotlin.uuid.Uuid${'$'}Companion" -> it.name in setOf("random", "generateV4", "generateV7")

                        // V7NonMonotonicAt 은 시각을 인자로 받는다

                        owner == "kotlin.random.Random${'$'}Default" -> true

                        // Random.nextInt · nextLong · nextDouble …
                        else -> false
                    }
                },
            ).allowEmptyShould(true)

    // A7 private @Transactional 은 프록시가 못 가로채 트랜잭션이 조용히 빠진다
    val transactionalIsNotPrivate: ArchRule =
        noMethods()
            .that()
            .areAnnotatedWith("org.springframework.transaction.annotation.Transactional")
            .should()
            .bePrivate()
            .allowEmptyShould(true)

    // A8 컨트롤러는 엔티티 · Map · Any 를 응답으로 내보내지 않는다(타입 인자 안까지) — 계약이 엔티티 · 무형 객체에 묶인다
    val controllersDoNotExposeEntitiesOrMaps: ArchRule =
        methods()
            .that()
            .areDeclaredInClassesThat()
            .areAnnotatedWith(REST_CONTROLLER)
            .and()
            .arePublic()
            .should(
                condition<JavaMethod>("not return entities, Map or Any") { method, events ->
                    val bad =
                        method.returnType.allInvolvedRawTypes.filter {
                            it.isAnnotatedWith(ENTITY) || it.isAssignableTo(Map::class.java) || it.fullName == "java.lang.Object"
                        }
                    if (bad.isNotEmpty()) {
                        events.add(
                            SimpleConditionEvent.violated(
                                method,
                                "${method.fullName} 이 ${bad.joinToString { it.simpleName }} 를 돌려준다 — 응답 DTO 로 감싼다",
                            ),
                        )
                    }
                },
            ).allowEmptyShould(true)

    // A9 엔드포인트마다 @Operation(summary) — 계약 문서가 비지 않게
    val endpointsHaveOperation: ArchRule =
        methods()
            .that()
            .areDeclaredInClassesThat()
            .areAnnotatedWith(REST_CONTROLLER)
            .and()
            .areMetaAnnotatedWith("org.springframework.web.bind.annotation.RequestMapping")
            .should()
            .beAnnotatedWith("io.swagger.v3.oas.annotations.Operation")
            .allowEmptyShould(true)

    // A10 돈이 나가는 호출은 입구 하나 — *PaidClient 는 *PaidGateway 만 쓴다(한도 · 멱등 · 기록을 한곳에서). 이름을 맞춰야 규칙이 잡는다
    // 게이트웨이 · 클라이언트 자신과 그 구현(*Impl 포함 — 상위 타입으로 판정) · 안쪽 익명 객체(이름의 $ 앞으로 판정), 빈을 만드는 @Configuration 은 대상 밖
    val paidClientsOnlyThroughGateway: ArchRule =
        noClasses()
            .that(
                describe<JavaClass>("are not paid gateways, paid clients or @Configuration") {
                    val configuration = "org.springframework.context.annotation.Configuration"
                    val outers =
                        (listOf(it) + it.allRawInterfaces + it.allRawSuperclasses).map { c ->
                            c.name.substringAfterLast('.').substringBefore('$')
                        }
                    outers.none { o -> o.endsWith("PaidGateway") || o.endsWith("PaidClient") } &&
                        !it.isAnnotatedWith(configuration) &&
                        !it.isMetaAnnotatedWith(configuration)
                },
            ).should()
            .dependOnClassesThat()
            .haveSimpleNameEndingWith("PaidClient")
            .allowEmptyShould(true)
}

private fun JavaType.hasEnum() = allInvolvedRawTypes.any { it.isEnum }

// @Enumerated · @MapKeyEnumerated 의 값이 STRING 인가(값이 없으면 기본 ORDINAL)
private fun JavaField.storesByName(annotation: String): Boolean {
    val value = tryGetAnnotationOfType(annotation).flatMap { it.get("value") }.orElse(null)
    return (value as? JavaEnumConstant)?.name() == "STRING"
}

private fun <T> describe(
    description: String,
    test: (T) -> Boolean,
): DescribedPredicate<T> =
    object : DescribedPredicate<T>(description) {
        override fun test(input: T): Boolean = test(input)
    }

private fun <T> condition(
    description: String,
    check: (T, ConditionEvents) -> Unit,
): ArchCondition<T> =
    object : ArchCondition<T>(description) {
        override fun check(
            item: T,
            events: ConditionEvents,
        ) = check(item, events)
    }
