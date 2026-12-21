---
paths: ["**/domain/**", "**/service/**", "**/*Service.kt", "**/*.service.ts"]
checked: 2026-12-20
---

# 도메인: 규칙 있는 곳만 불변 모델

여기는 두 스택 공통이다. 언어 모양은 스택 규칙에 있다. ⏬ 함수와 객체를 고르기 애매하면 `.claude/references/functional-design.md`를 연다.

층의 자리: 범용 계산은 일반 함수 · 규칙은 `domain/` · 바깥일은 서비스 · 조립은 컨트롤러.

## 모델

- **[domain-model-when]** 도메인 모델은 불변 값이다. 쓰기 경로이면서, 상태 전이표가 있거나 업무 규칙이 둘 이상 엮일 때만 만든다. 조회에 규칙이 있으면 판정 · 필터를 범용 계산 함수로 둔다. 규칙 없는 CRUD는 서비스가 엔티티 · DTO로 바로 읽고 쓴다. 뗄 계산이 없는 곳의 모델은 매핑 코드만 늘린다 (냄새 `lazy_element` · 예외 `leaky_boundary` · `mutable_data` · `data_class`)
- **[dep-domain-pure]** `domain/`은 프레임워크 · ORM을 import 하지 않는다. 하면 규칙을 시험할 때 컨테이너를 띄워야 한다 (냄새 `inverted_dependency`) (장치: archunit `domainIsPure` @ `**/*.kt`)
- **[calc-decide-inputs]** 판정 함수 `decide(상태, 명령, 지금 시각)`는 시각 · ID를 인자로 받는다. 안에서 읽으면 같은 입력에 답이 달라진다 (냄새 `referential_opacity` · 예외 `data_class` · `feature_envy`) (장치: archunit `domainDoesNotReadClockOrRandom` @ `**/*.kt`)
- **[calc-decide-result]** 판정 함수는 수락(다음 상태 · 이벤트)이나 거절(사유)을 값으로 돌려준다
- **[domain-decide-no-mock]** 판정 함수는 목 없이 단위 테스트한다. 목이 필요하면 바깥일이 섞인 것이다 (냄새 `side_effects_in_calculation`)
- **[domain-one-mapping]** 엔티티와 도메인 사이는 매핑 함수 한 쌍(`toDomain` · `toEntity`)만 둔다. 엔티티는 ORM 사정대로 가변으로 둔다 (냄새 예외 `mutable_data` · `data_class`)

## 읽기

- **[domain-read-direct]** 조회는 쿼리에서 응답 DTO로 바로 읽고, `decide`는 쓰기에만 쓴다. 도메인 매핑이 끼면 목록 하나가 느리고 길어진다 (냄새 예외 `leaky_boundary`)
- **[domain-row-per-consumer]** 같은 쿼리를 둘 이상(컨트롤러 · 배치 등)이 쓰면 쿼리는 행 타입(`…Row`)을 돌려주고 변환은 쓰는 쪽이 한다. 한쪽 응답에 맞춘 DTO를 같이 쓰면 한 API의 변경이 다른 쪽을 깬다

## 쓰기

순서: 읽기 → `decide` → 수락이면 상태 저장 · 커밋 뒤 발행, 거절이면 상태를 바꾸지 않는다.

- **[state-no-write-before-decide]** `decide` 전에 업무 상태(엔티티 상태 · 잔액 · 전이)를 바꾸지 않는다. 트랜잭션은 예외에만 되돌아간다. 쓰고 나서 거절을 값으로 돌려주면 그 쓰기가 커밋된다. 멱등 키를 먼저 넣는 INSERT는 업무 상태가 아니라 괜찮다
- **[domain-record-rejection]** 누가 요청했고 왜 거절됐는지 남겨야 하는 일이면 거절도 기록한다. 상태 변경만 수락일 때 한다

## 실패

- **[fail-value-or-throw]** 호출자가 다르게 행동할 수 있는 실패(이미 취소됨 · 한도 초과)는 값으로, 할 수 있는 게 없는 고장(DB 다운 · 타임아웃)은 예외로 다룬다. 고장을 값으로 돌려주면 모든 호출자가 못 고칠 일을 처리한다 (냄새 예외 `inconsistent_failures`)
- **[fail-reject-4xx]** 컨트롤러는 결정 종류로 나눠 거절을 4xx로 돌려준다. 갈래가 빠지면 컴파일 오류가 나게 쓴다 (냄새 예외 `repeated_switches`)
- **[domain-no-fp-library]** Either 같은 함수형 라이브러리를 들이지 않고, 모든 함수를 순수하게 만들거나 엔티티를 불변으로 강제하지 않는다. 언어의 유니온 · sealed로 충분하다 (냄새 예외 `referential_opacity`)
