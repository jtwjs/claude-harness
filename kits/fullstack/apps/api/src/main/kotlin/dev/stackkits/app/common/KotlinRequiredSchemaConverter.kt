package dev.stackkits.app.common

import io.swagger.v3.core.converter.AnnotatedType
import io.swagger.v3.core.converter.ModelConverter
import io.swagger.v3.core.converter.ModelConverterContext
import io.swagger.v3.core.util.Json
import io.swagger.v3.oas.models.OpenAPI
import io.swagger.v3.oas.models.media.Schema
import jakarta.validation.Validator
import jakarta.validation.constraints.NotBlank
import jakarta.validation.constraints.NotEmpty
import jakarta.validation.constraints.NotNull
import jakarta.validation.groups.Default
import org.springdoc.core.customizers.GlobalOpenApiCustomizer
import org.springdoc.core.providers.ObjectMapperProvider
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty
import org.springframework.stereotype.Component
import java.util.concurrent.ConcurrentHashMap
import kotlin.reflect.full.memberProperties

/**
 * OpenAPI `required` 를 Kotlin 타입과 서버 검증에 맞춘다. 그대로 두면 프론트 생성 타입이 서버와 어긋난다.
 *
 * - [resolve]: non-null 속성을 required 에 넣는다. springdoc 은 `String?` 를 nullable 로는 옮기지만 `String` 을 required 로는 옮기지 않는다.
 * - [customise]: `@NotBlank` · `@NotNull` · `@NotEmpty` 속성을 required 에 되돌린다.
 *   springdoc 3.3 은 기본값이 있는 속성을 요청 쪽 required 에서 뺀다(KotlinRequestSchemaCustomizer).
 *   `Boolean = false` 는 빠져도 되니 맞지만, `@NotBlank String? = null` 은 빠지면 400 이다.
 *
 * springdoc 의 빼기는 HIGHEST_PRECEDENCE 이고 이 클래스는 순서 표시가 없어 LOWEST_PRECEDENCE 라, 되돌리기가 늘 나중에 돈다. `@Order` 를 달지 않는다.
 * API 문서를 끄면 springdoc 의 빈이 없어 이 빈도 만들지 않는다.
 */
@Component
@ConditionalOnProperty(name = ["springdoc.api-docs.enabled"], matchIfMissing = true)
class KotlinRequiredSchemaConverter(
    private val validator: Validator,
    private val objectMapperProvider: ObjectMapperProvider,
) : ModelConverter,
    GlobalOpenApiCustomizer {
    // 스키마 이름 → 검증이 필수로 보는 속성. 없으면 빈 목록으로 둔다(requestCopyName 이 이름의 임자를 가른다)
    private val validatedProperties = ConcurrentHashMap<String, List<String>>()

    override fun resolve(
        type: AnnotatedType,
        context: ModelConverterContext,
        chain: Iterator<ModelConverter>,
    ): Schema<*>? {
        if (!chain.hasNext()) return null
        val resolved = chain.next().resolve(type, context, chain)
        val raw = runCatching { Json.mapper().constructType(type.type).rawClass }.getOrNull() ?: return resolved
        if (raw.packageName.startsWith("java.") || raw.isEnum || raw.getAnnotation(Metadata::class.java) == null) return resolved

        val name = resolved?.`$ref`?.substringAfterLast('/') ?: resolved?.name
        if (name != null) validatedProperties[name] = findValidatedProperties(raw)

        val target = resolved?.`$ref`?.let { context.definedModels[it.substringAfterLast('/')] } ?: resolved
        if (target?.properties == null) return resolved
        runCatching { raw.kotlin.memberProperties }.getOrNull()?.forEach { prop ->
            if (!prop.returnType.isMarkedNullable) target.requireProperty(prop.name)
        }
        return resolved
    }

    override fun customise(openApi: OpenAPI) {
        val schemas = openApi.components?.schemas ?: return
        validatedProperties.forEach { (name, properties) ->
            listOfNotNull(schemas[name], schemas[requestCopyName(name)]).forEach { schema ->
                properties.forEach { schema.requireProperty(it) }
            }
        }
    }

    // 요청과 응답이 같은 클래스를 쓰면 springdoc 이 요청용 사본을 따로 만든다. 같은 이름의 클래스가 이미 있으면 뒤에 숫자를 붙인다
    private fun requestCopyName(name: String): String =
        generateSequence(0) { it + 1 }
            .map { if (it == 0) "${name}Request" else "${name}Request$it" }
            .first { !validatedProperties.containsKey(it) }

    // 서버가 쓰는 검증기에 묻는다. 상속한 표시는 들어가고, 기본 그룹이 아닌 표시는 빠진다. 스키마의 키는 JSON 이름이라 Jackson 으로 옮긴다
    private fun findValidatedProperties(type: Class<*>): List<String> {
        val validated =
            validator
                .getConstraintsForClass(type)
                .constrainedProperties
                .filter { property ->
                    property
                        .findConstraints()
                        .unorderedAndMatchingGroups(Default::class.java)
                        .constraintDescriptors
                        .any { it.annotation is NotBlank || it.annotation is NotNull || it.annotation is NotEmpty }
                }.map { it.propertyName }
        if (validated.isEmpty()) return emptyList()
        val mapper = objectMapperProvider.jsonMapper()
        return mapper
            ._serializationContext()
            .introspectBeanDescription(mapper.constructType(type))
            .findProperties()
            .filter { it.internalName in validated }
            .map { it.name }
    }

    private fun Schema<*>.requireProperty(name: String) {
        if (properties?.containsKey(name) == true && required?.contains(name) != true) addRequiredItem(name)
    }
}
