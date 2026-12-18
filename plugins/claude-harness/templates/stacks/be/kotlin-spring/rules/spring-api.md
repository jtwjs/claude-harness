---
paths: ["**/controller/**", "**/dto/**", "**/presentation/**", "**/*Controller.kt", "**/*Dtos.kt", "**/*Dto.kt", "**/contracts/openapi.json"]
---

# API 규칙 — Spring (springdoc)

> 공통 줄은 `api.md`에 있다. 여기는 Spring · springdoc 글자만.

## 컨트롤러

- 에러 응답 한 곳은 `@RestControllerAdvice`, 같은 모양은 `ProblemDetail`이다.

## 계약 (OpenAPI)

- `contracts/openapi.json`은 springdoc `/v3/api-docs`의 생성물이다. 막는 스냅샷 테스트는 `OpenApiContractTest`다 — 어긋나면 `./gradlew test`가 실패한다. 재생성: `UPDATE_CONTRACTS=1 ./gradlew test --tests '*OpenApiContractTest'` (하네스 레포 `kits/kotlin-spring` · `kits/fullstack/apps/api` 실측 — 앱별 레포면 앱 폴더에서)
- 에러 응답 계약은 `@ApiResponse(responseCode = "409", content = [Content(schema = Schema(implementation = ProblemDetail::class))])`처럼 적는다.
- 응답 타입에 `Map<String, Any>`·`Any`를 쓰지 않는다.
- 컨트롤러 메서드에 `@Operation(summary = …)`, DTO 필드에 `@Schema(description = …)`. 프론트가 읽는 문서다.
- springdoc 2.8.17 미만은 Kotlin `?`를 `nullable: true`로 옮기지 않는다. null이 오는 응답 필드는 `@Schema(nullable = true)`를 직접 붙인다.
- springdoc 3.x는 반대로 Kotlin non-null을 `required`로 옮기지 않는다 — 그대로면 프론트 생성 타입이 전부 선택(`?:`)이 된다. non-null 속성을 `required`에 넣는 `ModelConverter` 빈을 둔다(하네스 레포 `kits/kotlin-spring`의 `KotlinRequiredSchemaConverter`). `contracts/openapi.json`에서 응답 스키마의 `required`가 비어 있으면 이것부터 의심한다.
- enum의 이름 있는 스키마는 `@Schema(enumAsRef = true)`로 뺀다.
