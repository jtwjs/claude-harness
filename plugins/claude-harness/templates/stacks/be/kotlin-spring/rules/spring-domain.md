---
paths: ["**/domain/**", "**/service/**", "**/*Service.kt"]
---

# 도메인 — Kotlin · Spring 모양

> 공통 줄(언제 만드나 · 읽기 경로 · 서비스 껍질 · 실패 표)은 `domain.md`에 있다. 여기는 Kotlin · Spring 자리만.

함수 3층 자리: 범용 계산은 최상위 · 확장 함수. 호출 자리의 분기 있는 여러 줄 람다는 `private fun`으로 뺀다.

## 모양 (이름은 예 — grep 되게 이 이름을 기본으로)

```kotlin
data class Order(val id: Long, val status: OrderStatus, val amount: Money)   // 불변: val · copy

sealed interface Decision {
    data class Accepted(val next: Order, val events: List<OrderEvent>) : Decision
    data class Rejected(val reason: RejectReason) : Decision
}

fun decide(order: Order, command: CancelOrder, now: Instant): Decision = …   // 순수: 시각 · ID는 인자로
```

- `domain/`은 Spring · JPA를 import 하지 않는다 — kit의 ArchUnit 테스트가 막는다. 돈이 나가는 호출의 입구 함수 우회도 ArchUnit 테스트로 막는다. 단 이 규칙은 클래스 이름으로 잡는다(`*PaidClient`를 부를 수 있는 클래스는 `*PaidGateway`뿐이다). 돈이 나가는 클라이언트 · 입구에 이 이름을 붙여야 잡힌다
- 엔티티는 JPA 사정대로 가변으로 둔다
- 읽기 경로 조회는 `readOnly = true`
- `@Transactional`은 예외에만 롤백한다 — `decide` 전에 업무 상태를 쓰면 `Rejected`를 값으로 돌려줘도 커밋된다
- 현재 시각은 `Clock` 빈을 받아 `Instant.now(clock)`으로 넘긴다
- 컨트롤러는 `when (decision)`으로 `Rejected` → 4xx. sealed라 분기가 빠지면 컴파일 에러다
- 안 한다: Arrow · Either 라이브러리
