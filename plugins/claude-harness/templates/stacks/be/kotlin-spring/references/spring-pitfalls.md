# Kotlin · Spring 버전 함정

> 자동으로 실리지 않는다. `kotlin.md`와 `spring-api.md`가 가리킬 때 연다. 버전이 바뀌면 낡는다. 쓰기 전에 빌드 파일의 버전을 먼저 본다.

## 검증 어노테이션이 붙는 자리

생성자 파라미터에만 붙으면 검증이 에러 없이 빠진다.

| 빌드 | 적는 법 |
|---|---|
| Kotlin 2.4 이상 | `@NotBlank`. 필드까지 붙는 것이 기본이다(Kotlin 2.4 호환성 가이드 KTLC-391). `-Xannotation-default-target=param-property`는 필요 없고, 두면 경고가 난다 |
| Kotlin 2.4 이상인데 `-Xannotation-default-target=first-only`가 있다 | `@field:NotBlank` |
| Kotlin 2.4 미만이고 `-Xannotation-default-target=param-property`가 있다 | `@NotBlank` |
| Kotlin 2.4 미만이고 그 플래그가 없다 | `@field:NotBlank` |

## springdoc이 null 여부를 옮기는 법

| 버전 | 무엇이 빠지나 | 고치는 법 |
|---|---|---|
| 2.8.17 미만 | Kotlin `?`가 `nullable: true`로 안 옮겨진다 | null이 오는 응답 필드에 `@Schema(nullable = true)` |
| 3.x | Kotlin non-null이 `required`로 안 옮겨진다. 화면의 생성 타입이 전부 선택(`?:`)이 된다 | non-null 속성을 `required`에 넣는 `ModelConverter` 빈(본보기: 하네스 레포 `kits/kotlin-spring`의 `KotlinRequiredSchemaConverter`) |
