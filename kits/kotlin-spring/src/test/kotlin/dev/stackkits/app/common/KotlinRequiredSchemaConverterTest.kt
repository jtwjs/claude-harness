package dev.stackkits.app.common

import dev.stackkits.app.TestcontainersConfiguration
import jakarta.validation.Valid
import jakarta.validation.constraints.NotBlank
import org.junit.jupiter.api.Test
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
    }
}
