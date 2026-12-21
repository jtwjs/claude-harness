# step 16: fact-fix (옮긴 두 줄의 이유 문장이 틀림)

tdd: false (사유: ADR-072). 근거: web-fact-checker 1차 자료 확인(Spring 단위 시험 문서 「`new`로 만들어 컨테이너 없이 시험한다」, NestJS 시험 문서 「클래스를 직접 만드는 isolated testing」). 「시험에 컨테이너 · 테스트 모듈이 낀다」는 틀린 이유다. 아래 말고 다른 글자는 바꾸지 않는다. `P/` = `plugins/claude-harness/`.

## 고칠 것

1. `P/templates/stacks/be/kotlin-spring/rules/spring-domain.md` `[spring-pure-no-bean]` 끝 문장 「주입할 것이 없는데 시험에 스프링 컨테이너가 낀다」 → 「빈으로 두면 부르는 쪽이 주입받아야 해서, 부르는 쪽을 시험할 때 그 계산까지 넣어 주거나 목으로 바꿔야 한다」
2. `P/templates/stacks/be/nestjs/rules/nestjs.md` `[nest-pure-no-injectable]` 끝 문장 「주입할 것이 없는데 시험에 테스트 모듈이 낀다」 → 「`@Injectable`로 두면 부르는 쪽이 주입받아야 해서, 부르는 쪽을 시험할 때 그 계산까지 넣어 주거나 목으로 바꿔야 한다」

## 수용 조건

- `grep -c '컨테이너가 낀다' spring-domain.md` = 0 · `grep -c '테스트 모듈이 낀다' nestjs.md` = 0
- `grep -c '부르는 쪽을 시험할 때' spring-domain.md` = 1 · `nestjs.md` = 1
- `rule_index.py --template ... check` 오류 0 · `bash scripts/syntax-check.sh` 종료 0
