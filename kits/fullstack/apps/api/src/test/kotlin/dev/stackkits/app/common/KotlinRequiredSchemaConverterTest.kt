package dev.stackkits.app.common

import com.fasterxml.jackson.annotation.JsonProperty
import dev.stackkits.app.TestcontainersConfiguration
import jakarta.validation.Valid
import jakarta.validation.constraints.NotBlank
import jakarta.validation.constraints.NotNull
import org.junit.jupiter.api.Test
import org.springframework.beans.factory.ObjectProvider
import org.springframework.beans.factory.annotation.Autowired
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc
import org.springframework.context.annotation.Import
import org.springframework.test.web.servlet.MockMvc
import org.springframework.test.web.servlet.get
import org.springframework.web.bind.annotation.PostMapping
import org.springframework.web.bind.annotation.RequestBody
import org.springframework.web.bind.annotation.RestController
import tools.jackson.databind.json.JsonMapper
import kotlin.test.assertEquals
import kotlin.test.assertNull

// 계약의 required 가 서버가 실제로 요구하는 것과 같은지 본다. 예시 도메인과 상관없이 돈다.
@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration::class, KotlinRequiredSchemaConverterTest.ProbeController::class)
class KotlinRequiredSchemaConverterTest(
    @Autowired private val mockMvc: MockMvc,
) {
    @Test
    fun `요청 — 검증 표시가 있거나 기본값 없는 non-null 만 required`() {
        assertEquals(setOf("notBlankWithDefault", "nonNull"), requiredOf("ProbeInput"))
    }

    @Test
    fun `요청과 응답이 같은 클래스 — 요청 사본은 요청 규칙, 응답은 늘 나가는 속성까지 required`() {
        assertEquals(setOf("notBlankWithDefault", "nonNull"), requiredOf("ProbeSharedRequest"))
        assertEquals(setOf("notBlankWithDefault", "nonNull", "nonNullWithDefault"), requiredOf("ProbeShared"))
    }

    @Test
    fun `이름을 바꾼 속성과 인터페이스에 단 검증 표시도 required`() {
        assertEquals(setOf("title_text", "inherited"), requiredOf("ProbeIndirect"))
    }

    @Test
    fun `기본 그룹이 아닌 검증 표시는 required 가 아니다`() {
        assertEquals(emptySet(), requiredOf("ProbeGrouped"))
    }

    @Test
    fun `요청 사본의 이름을 다른 클래스가 쓰고 있어도 서로 섞이지 않는다`() {
        assertEquals(setOf("value"), requiredOf("ProbePairRequest1"))
        assertEquals(emptySet(), requiredOf("ProbePairRequest"))
    }

    private fun requiredOf(schema: String): Set<String> {
        val raw =
            mockMvc
                .get("/v3/api-docs")
                .andReturn()
                .response.contentAsString
        return JsonMapper
            .builder()
            .build()
            .readTree(raw)
            .at("/components/schemas/$schema/required")
            .values()
            .map { it.asString() }
            .toSet()
    }

    data class ProbeInput(
        @NotBlank val notBlankWithDefault: String? = null,
        val nullableWithDefault: String? = null,
        val nonNullWithDefault: Boolean = false,
        val nonNull: Int,
    )

    data class ProbeShared(
        @NotBlank val notBlankWithDefault: String? = null,
        val nullableWithDefault: String? = null,
        val nonNullWithDefault: Boolean = false,
        val nonNull: Int,
    )

    interface HasInherited {
        @get:NotBlank
        val inherited: String?
    }

    data class ProbeIndirect(
        @JsonProperty("title_text") @NotBlank val title: String? = null,
        override val inherited: String? = null,
    ) : HasInherited

    interface OnUpdate

    data class ProbeGrouped(
        @NotNull(groups = [OnUpdate::class]) val id: Long? = null,
    )

    data class ProbePair(
        @NotBlank val value: String? = null,
        val flag: Boolean = false,
    )

    data class ProbePairRequest(
        val value: String? = null,
    )

    @RestController
    class ProbeController {
        @PostMapping("/probe/input")
        fun input(
            @Valid @RequestBody body: ProbeInput,
        ) = Unit

        @PostMapping("/probe/shared")
        fun shared(
            @Valid @RequestBody body: ProbeShared,
        ): ProbeShared = body

        @PostMapping("/probe/indirect")
        fun indirect(
            @Valid @RequestBody body: ProbeIndirect,
        ) = Unit

        @PostMapping("/probe/grouped")
        fun grouped(
            @Valid @RequestBody body: ProbeGrouped,
        ) = Unit

        @PostMapping("/probe/pair")
        fun pair(
            @Valid @RequestBody body: ProbePair,
        ): ProbePair = body

        @PostMapping("/probe/pair-request")
        fun pairRequest(
            @Valid @RequestBody body: ProbePairRequest,
        ) = Unit
    }
}

// springdoc 의 빈을 생성자로 받으므로, API 문서를 끄면 변환기도 같이 빠져야 앱이 뜬다.
@SpringBootTest(properties = ["springdoc.api-docs.enabled=false"])
@Import(TestcontainersConfiguration::class)
class KotlinRequiredSchemaConverterDisabledTest(
    @Autowired private val converters: ObjectProvider<KotlinRequiredSchemaConverter>,
) {
    @Test
    fun `API 문서를 꺼도 앱이 뜬다`() {
        assertNull(converters.ifAvailable)
    }
}
