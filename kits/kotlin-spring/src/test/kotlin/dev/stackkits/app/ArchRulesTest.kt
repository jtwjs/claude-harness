package dev.stackkits.app

import com.tngtech.archunit.core.importer.ClassFileImporter
import com.tngtech.archunit.lang.ArchRule
import org.junit.jupiter.api.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

// 규칙마다 일부러 어긴 픽스처(archfixtures.<규칙>.bad*)는 위반이 보고되고, 지킨 픽스처(.good)는 위반이 0개여야 한다.
// 픽스처를 dev.stackkits.app 밖에 두는 이유: @Entity 픽스처를 @SpringBootTest 엔티티 스캔이 집지 않게.
class ArchRulesTest {
    @Test
    fun `컨트롤러가 리포지토리를 받으면 위반`() = assertViolates(ArchRules.controllersDoNotUseRepositories, "layer.badcontroller", "FooController")

    @Test
    fun `컨트롤러가 서비스를 받으면 통과`() = assertPasses(ArchRules.controllersDoNotUseRepositories, "layer.goodcontroller")

    @Test
    fun `서비스가 웹 계층 타입을 쓰면 위반`() = assertViolates(ArchRules.servicesDoNotDependOnWeb, "layer.badservice", "FooService")

    @Test
    fun `서비스가 웹 계층을 모르면 통과`() = assertPasses(ArchRules.servicesDoNotDependOnWeb, "layer.goodservice")

    @Test
    fun `domain 이 Spring 을 쓰면 위반`() = assertViolates(ArchRules.domainIsPure, "domainpure.badspring", "FooPolicy")

    @Test
    fun `domain 이 JPA 를 쓰면 위반`() = assertViolates(ArchRules.domainIsPure, "domainpure.badjpa", "FooRecord")

    @Test
    fun `순수 domain 은 통과`() = assertPasses(ArchRules.domainIsPure, "domainpure.good")

    @Test
    fun `A1 Kotlin println 은 위반`() = assertViolates(ArchRules.noStandardStreams, "a1.badprintln", "FixtureKt")

    @Test
    fun `A1 System_out 은 위반`() = assertViolates(ArchRules.noStandardStreams, "a1.badsystemout", "FooPrinter")

    @Test
    fun `A1 System_err 은 위반`() = assertViolates(ArchRules.noStandardStreams, "a1.badsystemerr", "FooPrinter")

    @Test
    fun `A1 로거는 통과`() = assertPasses(ArchRules.noStandardStreams, "a1.good")

    @Test
    fun `A2 Autowired lateinit var 필드 주입은 위반`() = assertViolates(ArchRules.noFieldInjection, "a2.bad", "FooUser")

    @Test
    fun `A2 본문 val 의 Value 는 위반`() = assertViolates(ArchRules.noFieldInjection, "a2.badbodyval", "FooBodyValue")

    @Test
    fun `A2 본문 val 의 Autowired 는 위반`() = assertViolates(ArchRules.noFieldInjection, "a2.badbodyautowired", "FooBodyAutowired")

    @Test
    fun `A2 Resource lateinit var 는 위반`() = assertViolates(ArchRules.noFieldInjection, "a2.badresource", "FooResourceUser")

    @Test
    fun `A2 생성자 Value 옆 같은 타입 본문 Value 필드는 위반`() = assertViolates(ArchRules.noFieldInjection, "a2.badmixedvalue", "MixedValue.b")

    @Test
    fun `A2 생성자 Autowired 옆 같은 타입 본문 Autowired 필드는 위반`() =
        assertViolates(ArchRules.noFieldInjection, "a2.badmixedautowired", "MixedAutowired.second")

    @Test
    fun `A2 생성자 주입은 통과 — 생성자 val · var 속성의 Value 포함`() = assertPasses(ArchRules.noFieldInjection, "a2.good")

    @Test
    fun `A3 엔티티 data class 는 위반`() = assertViolates(ArchRules.entitiesAreNotDataClasses, "a3.bad", "FooEntity")

    @Test
    fun `A3 엔티티 일반 class 는 통과`() = assertPasses(ArchRules.entitiesAreNotDataClasses, "a3.good")

    @Test
    fun `A4 Enumerated 없는 enum 필드는 위반`() = assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badmissing", "status")

    @Test
    fun `A4 ElementCollection 원소 enum 에 Enumerated 가 없으면 위반`() =
        assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badcollection", "roles")

    @Test
    fun `A4 맵 키 enum 에 MapKeyEnumerated 가 없으면 위반`() = assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badmapkey", "labels")

    @Test
    fun `A4 숫자 JdbcTypeCode 만 있는 enum 필드는 위반`() = assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badjdbcsmallint", "status")

    @Test
    fun `A4 ORDINAL 에 숫자 JdbcTypeCode 를 함께 단 필드는 위반`() = assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badjdbcordinal", "level")

    @Test
    fun `A4 STRING 에 숫자 JdbcTypeCode 를 함께 단 필드도 위반`() = assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badjdbcstring", "grade")

    @Test
    fun `A4 EnumType_ORDINAL 은 위반`() = assertViolates(ArchRules.entityEnumsAreStoredByName, "a4.badordinal", "status")

    @Test
    fun `A4 STRING(본문 · 생성자 · 컬렉션 원소) · 맵 키 MapKeyEnumerated · Convert · JSON과 문자 JdbcTypeCode · Transient · 비enum 컬렉션은 통과`() =
        assertPasses(ArchRules.entityEnumsAreStoredByName, "a4.good")

    @Test
    fun `A5 LocalDateTime 필드는 위반`() = assertViolates(ArchRules.noLocalDateTime, "a5.bad", "createdAt")

    @Test
    fun `A5 Instant 필드는 통과`() = assertPasses(ArchRules.noLocalDateTime, "a5.good")

    @Test
    fun `A6 domain 에서 Instant_now 는 위반`() = assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.badclock", "now")

    @Test
    fun `A6 domain 에서 UUID_randomUUID 는 위반`() = assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.baduuid", "randomUUID")

    @Test
    fun `A6 domain 에서 kotlin_time Clock_System_now 는 위반`() =
        assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.badkotlinclock", "now")

    @Test
    fun `A6 domain 에서 kotlin_uuid Uuid_random 은 위반`() =
        assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.badkotlinuuid", "random")

    @Test
    fun `A6 domain 에서 kotlin_uuid Uuid_generateV4 는 위반`() =
        assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.badkotlinuuidv4", "generateV4")

    @Test
    fun `A6 domain 에서 kotlin_uuid Uuid_generateV7 은 위반`() =
        assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.badkotlinuuidv7", "generateV7")

    @Test
    fun `A6 domain 에서 kotlin_random Random 은 위반`() =
        assertViolates(ArchRules.domainDoesNotReadClockOrRandom, "a6.badkotlinrandom", "nextInt")

    @Test
    fun `A6 시각 · ID 를 인자로 받으면 통과`() = assertPasses(ArchRules.domainDoesNotReadClockOrRandom, "a6.good")

    @Test
    fun `A7 private Transactional 은 위반`() = assertViolates(ArchRules.transactionalIsNotPrivate, "a7.bad", "save")

    @Test
    fun `A7 public Transactional 은 통과`() = assertPasses(ArchRules.transactionalIsNotPrivate, "a7.good")

    @Test
    fun `A8 컨트롤러가 엔티티를 돌려주면 위반`() = assertViolates(ArchRules.controllersDoNotExposeEntitiesOrMaps, "a8.badentity", "get")

    @Test
    fun `A8 컨트롤러가 엔티티 목록을 돌려주면 위반`() = assertViolates(ArchRules.controllersDoNotExposeEntitiesOrMaps, "a8.badlist", "list")

    @Test
    fun `A8 컨트롤러가 Map 을 돌려주면 위반`() = assertViolates(ArchRules.controllersDoNotExposeEntitiesOrMaps, "a8.badmap", "get")

    @Test
    fun `A8 컨트롤러가 Any 를 돌려주면 위반`() = assertViolates(ArchRules.controllersDoNotExposeEntitiesOrMaps, "a8.badany", "get")

    @Test
    fun `A8 DTO 와 DTO 목록은 통과`() = assertPasses(ArchRules.controllersDoNotExposeEntitiesOrMaps, "a8.good")

    @Test
    fun `A9 Operation 없는 핸들러는 위반`() = assertViolates(ArchRules.endpointsHaveOperation, "a9.bad", "create")

    @Test
    fun `A9 핸들러마다 Operation 이 있으면 통과`() = assertPasses(ArchRules.endpointsHaveOperation, "a9.good")

    @Test
    fun `A10 게이트웨이를 건너뛰고 유료 클라이언트를 쓰면 위반`() = assertViolates(ArchRules.paidClientsOnlyThroughGateway, "a10.bad", "FooService")

    @Test
    fun `A10 게이트웨이 · 설정 빈 · 구현 클래스(Impl 포함) · 게이트웨이 안 익명 객체는 통과`() = assertPasses(ArchRules.paidClientsOnlyThroughGateway, "a10.good")
}

private fun importFixture(pkg: String) =
    ClassFileImporter().importPackages("archfixtures.$pkg").also {
        // 패키지 이름이 틀려 0개를 읽으면, 규칙에 따라 빈 대상이 위반으로 보고돼 거짓 빨강이 난다
        check(it.isNotEmpty()) { "픽스처 archfixtures.$pkg 를 못 읽었다" }
    }

// 「위반이 났다」만 보지 않는다: 빈 대상 위반이 아니고, 일부러 어긴 자리가 보고서에 나와야 한다
private fun assertViolates(
    rule: ArchRule,
    pkg: String,
    mentions: String,
) {
    val result = rule.evaluate(importFixture(pkg))
    val report = result.failureReport.details.joinToString("\n")
    assertTrue(result.hasViolation(), "archfixtures.$pkg 의 위반을 규칙이 못 잡았다")
    assertFalse(report.contains("failed to check any classes"), "규칙 대상이 0개라 난 위반이다(픽스처가 that() 에 안 걸림):\n$report")
    assertTrue(report.contains(mentions), "보고서에 '$mentions' 가 없다:\n$report")
}

private fun assertPasses(
    rule: ArchRule,
    pkg: String,
) {
    val result = rule.evaluate(importFixture(pkg))
    assertFalse(result.hasViolation(), "archfixtures.$pkg 는 통과해야 한다:\n${result.failureReport.details.joinToString("\n")}")
}
