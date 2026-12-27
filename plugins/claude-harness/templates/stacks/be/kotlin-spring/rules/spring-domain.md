---
paths: ["**/domain/**", "**/service/**", "**/*Service.kt"]
checked: 2026-12-20
---

# 도메인: Kotlin · Spring 모양

> 공통 줄은 `domain.md`에 있다. 여기는 Kotlin · Spring 자리만.

- 범용 계산은 최상위 · 확장 함수로 둔다. 호출 자리의 분기 있는 여러 줄 람다는 `private fun`으로 뺀다.
- 도메인 모델은 `val`만 있는 `data class`, 결정은 `sealed interface Decision`의 `Accepted(next, events)` · `Rejected(reason)`다. 판정 함수는 `fun decide(order: Order, command: CancelOrder, now: Instant): Decision` 꼴이다. 이름도 이대로 쓰면 찾기 쉽다 (냄새 예외 `data_class` · `feature_envy`)
- 엔티티는 JPA 사정대로 가변으로 둔다 (냄새 예외 `mutable_data` · `data_class`)
- **[spring-clock-bean]** 현재 시각은 서비스가 `Clock` 빈을 받아 `Instant.now(clock)`으로 읽고 `decide`에 넘긴다. 안 그러면 테스트에서 시각을 고정할 수 없어진다 (냄새 `referential_opacity`)
- **[spring-when-decision]** 컨트롤러는 결정을 `else` 없는 `when (decision)`으로 나눈다. sealed라 갈래가 빠지면 컴파일 오류가 나는데, `else`가 있으면 안 난다 (냄새 예외 `repeated_switches`)
- **[spring-paid-names]** 돈이 나가는 클라이언트는 `…PaidClient`, 그 입구는 `…PaidGateway`로 이름 짓는다. 우회를 막는 구조 테스트가 이름으로 찾는다(`service.md`의 `job-paid-one-entry`)
- **[spring-pure-no-bean]** 계산(인자만으로 값이 정해지는 함수)은 빈(`@Component` · `@Service`)으로 만들지 않고 최상위 함수나 `object`로 둔다. 빈으로 두면 부르는 쪽이 주입받아야 해서, 부르는 쪽을 시험할 때 그 계산까지 넣어 주거나 목으로 바꿔야 한다
