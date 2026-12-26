---
paths: ["**/*.kt", "**/*.kts", "**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.mjs", "**/*.py"]
checked: 2026-12-21
retired: ["calc-no-side-effect", "calc-no-di-for-pure", "calc-read-or-write", "calc-no-mutation", "calc-value-object", "calc-named-callback", "calc-early-return", "calc-one-level", "fail-value-first", "dep-share-at-third", "dep-no-util-name", "dep-compose-not-inherit", "hook-effect-in-hook"]
---

## 냄새 지침

이 저장소에서 작업할 때 늘 따른다. 구현할 때 아래 구조 냄새가 새로 생기거나 심해지지 않게 하라.
언어 · 프레임워크가 요구하는 모양(예: JPA 엔티티의 가변 필드와 기본 생성자, 프레임워크가 요구하는 상속 · 인터페이스 · 공개 메서드)은 냄새로 보지 않는다. 그 스택의 규칙이 이 목록보다 먼저다.

주의해야 할 구조 냄새 목록:
- mysterious_name | 기이한 이름 (Mysterious Name): 이름이 무엇을 하는지, 어떻게 쓰는지 드러내지 않는다.
- duplicated_code | 중복 코드 (Duplicated Code): 같은 코드 구조가 세 곳 이상에 있다. 이름이나 가운데 한 단계만 다른 함수도 포함한다. 두 곳까지는 쓰는 곳 안에 둔다.
- long_function | 긴 함수 (Long Function): 함수가 길어 여러 일을 한다.
- long_parameter_list | 긴 매개변수 목록 (Long Parameter List): 매개변수가 많다.
- global_data | 전역 데이터 (Global Data): 어디서든 읽고 바꿀 수 있는 데이터가 있다.
- mutable_data | 가변 데이터 (Mutable Data): 데이터 변경이 여러 곳에서 일어나 예상하지 못한 결과를 낳을 수 있다.
- divergent_change | 뒤엉킨 변경 (Divergent Change): 한 모듈이 서로 다른 이유로 여러 방식으로 바뀐다.
- shotgun_surgery | 산탄총 수술 (Shotgun Surgery): 변경 하나를 위해 여러 모듈을 조금씩 고쳐야 한다.
- feature_envy | 기능 편애 (Feature Envy): 함수가 자기 모듈보다 다른 모듈의 데이터와 더 많이 상호작용한다.
- data_clumps | 데이터 뭉치 (Data Clumps): 늘 함께 다니는 데이터 묶음이 하나의 단위로 묶이지 않고 흩어져 있다.
- primitive_obsession | 기본형 집착 (Primitive Obsession): 도메인 개념을 전용 타입 대신 원시 타입으로 표현한다.
- repeated_switches | 반복되는 switch 문 (Repeated Switches): 같은 조건 분기가 여러 곳에서 반복되거나, 핵심 로직이 종류마다 분기해 새 종류를 더할 때 기존 분기를 고쳐야 한다.
- loops | 반복문 (Loops): 파이프라인 연산으로 표현하는 편이 나은 반복문이 있거나, 목적 대신 중간 변수를 바꿔 가며 절차를 늘어놓는다.
- lazy_element | 성의 없는 요소 (Lazy Element): 하는 일이 거의 없어 구조만 늘리는 요소가 있다.
- speculative_generality | 추측성 일반화 (Speculative Generality): 지금 필요하지 않은 일반화나 확장 지점을 미리 만들었다.
- temporary_field | 임시 필드 (Temporary Field): 특정 경우에만 값이 채워지는 필드가 있다.
- message_chains | 메시지 체인 (Message Chains): 객체를 연달아 따라가며 요청한다.
- middle_man | 중개자 (Middle Man): 일 대부분을 다른 쪽에 넘기기만 한다.
- insider_trading | 내부자 거래 (Insider Trading): 모듈끼리 내부 데이터를 지나치게 주고받는다.
- large_class | 거대한 클래스 (Large Class): 클래스나 모듈이 너무 많은 일을 한다.
- alternative_classes | 서로 다른 인터페이스의 대안 클래스 (Alternative Classes with Different Interfaces): 같은 역할을 하는 클래스나 모듈들이 서로 다른 인터페이스를 가진다.
- data_class | 데이터 클래스 (Data Class): 데이터만 있고 그 데이터를 다루는 동작은 밖에 있다.
- refused_bequest | 상속 포기 (Refused Bequest): 하위 클래스가 상속받은 것 대부분을 쓰지 않거나 거부한다. 재사용만을 위해 구현을 상속한 것도 포함한다.
- comments | 주석 (Comments): 이해하기 어려운 코드를 고치지 않고 주석으로 설명해 덮는다.
- side_effects_in_calculation | 계산에 섞인 부수효과 (Side Effects in Calculations): 값을 계산하거나 판단하는 코드 안에 저장 · 네트워크 · 로그 같은 바깥 동작이 섞여 있다.
- referential_opacity | 참조 투명하지 않은 함수 (Hidden Inputs and Outputs): 인자가 아닌 바깥 값을 읽거나 반환값이 아닌 바깥을 바꿔, 같은 인자로 불러도 결과가 다르다.
- query_with_mutation | 읽으면서 바꾸는 함수 (Query with Side Effects): 값을 돌려주는 함수가 상태도 바꾼다.
- invariant_outside_data | 데이터 밖에 둔 불변식 (Invariants Outside Data): 값이 지켜야 할 조건이나 호출 순서가 타입 · 데이터 곁에 없고 부르는 쪽의 기억에 맡겨져 있다.
- inverted_dependency | 거꾸로 향한 의존 (Inverted Dependency): 도메인 · 정책 코드가 세부 구현(바꿔도 업무 규칙은 그대로여야 하는 것)에 직접 의존한다.
- cyclic_dependency | 순환 의존 (Cyclic Dependency): 모듈들이 직접 또는 간접으로 서로에게 의존한다.
- leaky_boundary | 새는 경계 (Leaky Boundary): 외부 응답 · SDK · 저장 구조의 모양이 경계에서 바뀌지 않고 안쪽 깊은 곳까지 그대로 쓰이거나, 위 계층이 중간 계층을 건너뛴다.
- duplicated_source_of_truth | 복제된 진실의 원천 (Duplicated Source of Truth): 같은 사실을 여러 곳에 따로 저장하거나, 다른 값으로 계산할 수 있는 값을 따로 저장한다.
- flag_driven_generality | 억지로 합친 공통 (Flag-Driven Generality): 모양이 같아 합친 코드에 쓰임새마다 다르게 동작시키는 플래그나 모드 인자가 늘어난다.
- leftover_code | 남겨 둔 옛 코드 (Leftover Code): 아무 데서도 쓰지 않는 코드나, 대체된 옛 구현이 새 구현과 나란히 남아 있다.
- inconsistent_patterns | 같은 일, 다른 모양 (Inconsistent Patterns): 같은 종류의 일을 모듈마다 다른 방식 · 이름 · 형식으로 한다.
- inconsistent_failures | 제각각인 실패 (Inconsistent Failure Handling): 같은 계층에서 실패를 null · 예외 · 문자열처럼 서로 다른 모양으로 알리거나, 잡은 실패를 그냥 버린다.
