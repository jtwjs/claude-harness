---
paths: ["**/controller/**", "**/dto/**", "**/presentation/**", "**/*Controller.kt", "**/*Dtos.kt", "**/*Dto.kt", "**/contracts/openapi.json"]
checked: 2026-12-20
---

# API 규칙: Spring (springdoc)

> 공통 줄은 `api.md`에 있다. 여기는 Spring · springdoc 글자만.

- 에러를 만드는 한 곳은 `@RestControllerAdvice`, 같은 모양은 `ProblemDetail`이다(`fail-one-error-shape`)
- 계약 파일은 springdoc `/v3/api-docs`의 생성물이다. 다시 만들기: `UPDATE_CONTRACTS=1 ./gradlew test --tests '*OpenApiContractTest'`(앱별 레포면 앱 폴더에서)
- enum의 이름 있는 스키마는 `@Schema(enumAsRef = true)`로 뺀다(`contract-named-enum`)
- 에러 코드는 `@ApiResponse(responseCode = "409", content = [Content(schema = Schema(implementation = ProblemDetail::class))])`처럼 적는다(`contract-error-codes`)
- **[spring-operation-summary]** 컨트롤러 메서드마다 `@Operation(summary = …)`을 단다. 화면을 만드는 쪽이 읽는 문서다 (장치: archunit `endpointsHaveOperation` @ `**/*.kt`)
- **[spring-schema-description]** DTO 필드에 `@Schema(description = …)`을 단다. 같은 문서에 필드의 뜻으로 나온다
- **[spring-schema-required]** springdoc이 Kotlin의 null 여부를 안 옮기는 버전이면 직접 채운다. 2.8.17 미만은 null이 오는 응답 필드에 `@Schema(nullable = true)`를 붙이고, 3.x는 non-null 속성을 `required`에 넣는 `ModelConverter` 빈을 둔다(본보기는 ⏬ `.claude/references/spring-pitfalls.md`). 안 그러면 화면의 생성 타입이 틀린다. 응답 스키마의 `required`가 비어 있으면 이것부터 의심한다
