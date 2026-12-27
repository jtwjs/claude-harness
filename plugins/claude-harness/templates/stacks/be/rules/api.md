---
paths: ["**/controller/**", "**/dto/**", "**/presentation/**", "**/*Controller.kt", "**/*Dtos.kt", "**/*Dto.kt", "**/*.controller.ts", "**/*.dto.ts", "**/http/*.http", "**/contracts/openapi.json"]
checked: 2026-12-20
---

# API 규칙

> 두 스택 공통이다. 프레임워크 글자(어노테이션 · 생성 명령 · 설정)는 스택 규칙에 있다.

## 컨트롤러

- **[dep-controller-no-repository]** 컨트롤러는 저장소(Repository)를 직접 부르지 않는다. 부르면 업무 규칙이 화면마다 흩어진다 (냄새 `leaky_boundary`) (장치: archunit `controllersDoNotUseRepositories` @ `**/*.kt`)
- **[api-thin-controller]** 컨트롤러는 검증 · 인증 · 서비스 호출 · 응답만 한다. 업무 판단은 서비스로 옮긴다. 안 그러면 배치나 이벤트에서 그 판단을 다시 쓸 수 없어진다
- **[contract-no-entity]** 엔티티를 응답으로 내보내지 않고 DTO로 바꾼다. 안 그러면 테이블을 고치면 API가 같이 바뀐다 (냄새 `leaky_boundary`) (장치: archunit `controllersDoNotExposeEntitiesOrMaps` @ `**/*.kt`)
- **[job-long-work-202]** 30초 넘게 걸릴 수 있는 일(외부 AI · 렌더 · 대량 처리)은 요청 안에서 하지 않는다. 작업 행을 저장하고, 커밋 뒤에 큐에 넣고, `202`와 작업 ID를 돌려준다. 요청 안에서 하면 요청이 끊길 때 일도 사라진다. 커밋 전에 큐에 넣으면 워커가 아직 없는 행을 읽는다
- **[contract-status-codes]** 응답 코드는 생성 201 · 큐에 넣음 202 · 삭제 204 · 상태 충돌 409 · 검증 실패 400이다. 화면이 코드로 갈래를 나눈다
- **[fail-one-error-shape]** 에러 응답은 전역 예외 처리 한 곳에서 같은 모양으로 만든다. 모양이 둘이면 화면이 둘 다 읽어야 한다 (냄새 `inconsistent_failures`)
- **[contract-empty-is-200]** 없는 날짜 · 빈 결과는 404가 아니라 빈 200(`[]` 또는 빈 필드)이다. 404는 경로의 대상이 없을 때만 쓴다. 화면이 「데이터 없음」과 「오류」를 가를 수 있어야 한다
- **[contract-list-truncated]** 목록 API는 상한을 두고, 잘렸는지를 응답에 드러낸다(`truncated: true` 또는 `nextCursor`). 조용히 자르면 화면이 전체인 줄 안다

## 계약 (OpenAPI)

- **[contract-generated-file]** `contracts/openapi.json`은 생성물이다. 손으로 고치지 않고, API를 바꾼 PR에 다시 만든 파일을 같이 넣는다. 막는 것은 어긋나면 실패하는 스냅샷 테스트다. 안 막으면 화면의 타입이 조용히 틀린다 (장치: test `OpenApiContractTest` @ `**/contracts/openapi.json`)
- **[contract-error-codes]** 컨트롤러에 실제로 나는 에러 코드와 그 응답 모양을 계약에 적는다. 안 적으면 화면의 생성 타입에 에러 모양이 없다
- **[contract-no-any]** 응답 타입에 아무 값이나 받는 타입(맵 · any)을 쓰지 않는다. 화면의 타입이 `unknown`이 된다 (장치: archunit `controllersDoNotExposeEntitiesOrMaps` @ `**/*.kt`)
- **[contract-named-enum]** enum은 enum 타입 그대로, 이름 있는 스키마로 뺀다. 문자열로 바꾸면 후보 값이 계약에서 사라지고, 인라인이면 화면이 같은 enum을 필드마다 다른 타입으로 받는다
- **[api-http-request-file]** (권함) 엔드포인트를 더하면 `http/<도메인>.http`에 요청을 하나 이상 남긴다. 재현하는 법이 저장소 안에 있어야 한다
