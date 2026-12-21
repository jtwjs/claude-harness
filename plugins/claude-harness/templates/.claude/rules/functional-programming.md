---
paths: ["**/src/**/*.ts", "**/src/**/*.tsx", "**/src/**/*.js", "**/src/**/*.jsx", "**/lib/**/*.ts", "**/src/main/kotlin/**/*.kt"]
checked: 2026-12-20
---

# 계산과 바깥일 가르기

목표는 바깥일(저장 · 호출 · 시각 · 난수 · 로그)을 없애는 것이 아니라 계산과 떼어 놓는 것이다. 언제, 몇 번 부르는지에 따라 결과가 달라지면 바깥일이다. 바뀌는 객체의 값을 읽는 것도 그렇다. 함수형은 계산 자리의 도구라 다른 자리에 억지로 입히지 않는다. 객체와 함수 사이에서 애매하면 상태를 쥐는지 본다. 쥐면 객체, 안 쥐면 함수다. ⏬ 그래도 애매하거나 어느 층에 둘지 정할 때 `.claude/references/functional-design.md`를 연다. (냄새 예외 `data_class` · `feature_envy` · `referential_opacity`)

- **[calc-no-side-effect]** 냄새 `side_effects_in_calculation` · `referential_opacity`의 이 스택판: 전역 · 설정 · 현재 시각 · 난수는 인자로 받는다(시각은 서비스가 Clock을 받아 넘긴다). 바깥일은 값을 돌려받은 쪽이 가장 바깥에서 한다 (냄새 `side_effects_in_calculation` · `referential_opacity`)
- **[calc-no-di-for-pure]** 순수 함수를 빈(`@Component`)이나 `@Injectable`로 만들지 않는다. 주입할 것이 없는데 시험에 컨테이너가 낀다
- **[calc-read-or-write]** 냄새 `query_with_mutation`의 이 스택판: 상태를 바꾸는 함수는 결과 요약(결정 · id · 건수)을 돌려줘도 된다. 읽기 DB 분리 · 이벤트 소싱까지 가지 않는다 (냄새 예외 `query_with_mutation`)
- **[calc-no-mutation]** 냄새 `mutable_data`의 이 스택판: 받은 값을 직접 바꾸지 않고 복사본을 고쳐 돌려준다. 안쪽 객체까지 같다 (냄새 `mutable_data`)
- **[calc-value-object]** 만들 때 지킬 조건이 있는 값(`Email` · `Money` · 기간)은 만들 때 검증하고 뒤로는 불변인 값 객체로 둔다. 안 그러면 검증이 부르는 곳마다 흩어져 빠진다 (냄새 `primitive_obsession` · `invariant_outside_data`)
- **[calc-named-callback]** 호출 자리에는 이름 있는 함수나 한 줄 위임(`() => remove(id)` · `filter { it.active }`)만 쓴다. 조건 · 여러 문장 · 변환이 들어가면 이름을 붙여 뺀다(계산이면 규칙 자리로, 바깥일이면 핸들러로). 스코프 함수(`let` · `apply`)를 겹쳐 쓰지 않는다. 안 그러면 같은 로직이 호출 자리마다 복사되고 시험할 이름이 없다
- **[calc-early-return]** (권함) 실패 · 예외 경우를 먼저 빠져나가고 본 흐름은 들여쓰기 없이 쓴다
- **[calc-one-level]** (권함) 한 함수에 업무 규칙과 인덱스 · 반복문 조작을 같이 두지 않는다 (냄새 `loops`)
- **[fail-value-first]** (권함) 던지기 전에 실패를 값으로 돌려줄 수 있는지 먼저 본다. `try/catch`는 실행 흐름을 바꾼다
- **[dep-share-at-third]** 세 곳째에서 쓰일 때 공용으로 올린다. 그 전에는 쓰는 슬라이스 · 패키지 안에 둔다. 다른 규칙이 `shared/lib`를 계산의 자리로 적어도 올리는 때는 이 줄이 정한다(예외: 처음부터 한 벌만 두는 `cn()`). 훅과 스토어의 자리에는 걸지 않는다. 일찍 올리면 쓰는 곳마다 다른 사정이 한 함수에 쌓인다 (냄새 예외 `duplicated_code`)
- **[dep-no-util-name]** 공용 함수의 파일 이름은 하는 일로 짓고 `Util`을 쓰지 않는다. 쓰면 아무거나 들어와 커진다 (냄새 `mysterious_name`)
- **[dep-compose-not-inherit]** 재사용은 조합(함수 합성 · 위임)으로 하고, 상속은 프레임워크가 요구할 때만(예외 계층 등) 쓴다 (냄새 `refused_bequest`)

⏬ 아래에 걸리면 `.claude/references/implementation-patterns.md`를 읽고 시작한다(예시는 TS다. Kotlin은 `copy()`와 sealed로 같다): 목이 둘 이상 필요하다(패턴 1) · 함수 안에서 전역 · 설정 · 시각을 읽는다(2 · 3) · 중첩 데이터를 고친다(4) · 규칙과 반복문이 섞였다(5) · `try/catch`가 흐름을 바꾼다(6).
