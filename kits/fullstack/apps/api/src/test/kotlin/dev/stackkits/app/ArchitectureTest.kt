package dev.stackkits.app

import com.tngtech.archunit.core.importer.ImportOption
import com.tngtech.archunit.junit.AnalyzeClasses
import com.tngtech.archunit.junit.ArchTest

// 레이어 규칙은 문서가 아니라 테스트로 지킨다. 규칙 정의는 ArchRules 한곳, 규칙이 실제로 잡는지는 ArchRulesTest 가 본다.
@AnalyzeClasses(packages = ["dev.stackkits.app"], importOptions = [ImportOption.DoNotIncludeTests::class])
class ArchitectureTest {
    @ArchTest
    val controllersDoNotUseRepositories = ArchRules.controllersDoNotUseRepositories

    @ArchTest
    val servicesDoNotDependOnWeb = ArchRules.servicesDoNotDependOnWeb

    @ArchTest
    val domainIsPure = ArchRules.domainIsPure

    @ArchTest
    val noStandardStreams = ArchRules.noStandardStreams

    @ArchTest
    val noFieldInjection = ArchRules.noFieldInjection

    @ArchTest
    val entitiesAreNotDataClasses = ArchRules.entitiesAreNotDataClasses

    @ArchTest
    val entityEnumsAreStoredByName = ArchRules.entityEnumsAreStoredByName

    @ArchTest
    val noLocalDateTime = ArchRules.noLocalDateTime

    @ArchTest
    val domainDoesNotReadClockOrRandom = ArchRules.domainDoesNotReadClockOrRandom

    @ArchTest
    val transactionalIsNotPrivate = ArchRules.transactionalIsNotPrivate

    @ArchTest
    val controllersDoNotExposeEntitiesOrMaps = ArchRules.controllersDoNotExposeEntitiesOrMaps

    @ArchTest
    val endpointsHaveOperation = ArchRules.endpointsHaveOperation

    @ArchTest
    val paidClientsOnlyThroughGateway = ArchRules.paidClientsOnlyThroughGateway
}
