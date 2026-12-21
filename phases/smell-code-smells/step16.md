# step 16: fact-fix (옮긴 두 줄의 이유 문장이 틀림)

tdd: false (사유: ADR-072). 근거: web-fact-checker 1차 자료 확인(Spring 단위 시험 문서 「`new`로 만들어 컨테이너 없이 시험한다」, NestJS 시험 문서 「클래스를 직접 만드는 isolated testing」). 「시험에 컨테이너 · 테스트 모듈이 낀다」는 틀린 이유다. 아래 말고 다른 글자는 바꾸지 않는다. `P/` = `plugins/claude-harness/`.

## 고칠 것

1. `P/templates/stacks/be/kotlin-spring/rules/spring-domain.md` `[spring-pure-no-bean]` 끝 문장 「주입할 것이 없는데 시험에 스프링 컨테이너가 낀다」 → 「빈으로 두면 부르는 쪽이 주입받아야 해서, 부르는 쪽을 시험할 때 그 계산까지 넣어 주거나 목으로 바꿔야 한다」
2. `P/templates/stacks/be/nestjs/rules/nestjs.md` `[nest-pure-no-injectable]` 끝 문장 「주입할 것이 없는데 시험에 테스트 모듈이 낀다」 → 「`@Injectable`로 두면 부르는 쪽이 주입받아야 해서, 부르는 쪽을 시험할 때 그 계산까지 넣어 주거나 목으로 바꿔야 한다」

3. 사용자 결정(지휘 경유, 2026-12-22): 커스텀 훅과 E2E도 세 곳으로 맞춘다. 예외 표시를 짝으로 되돌리고 줄을 고친다.
   - `P/templates/stacks/fe/rules/hooks.md` `[hook-extract-when]` 줄 전체를 이 줄로:
     `- **[hook-extract-when]** 같은 상태 로직이 세 곳째에서 필요하면 훅으로 뺀다. 두 곳까지는 쓰는 화면 안에 두고, 일찍 빼면 화면마다 다른 사정이 훅 하나에 쌓인다. 상태 · effect가 섞여 화면 코드가 안 읽힐 때도 뺀다. \`useState\` 하나는 빼지 않는다 (냄새 \`duplicated_code\`)`
   - `P/templates/stacks/fe/rules/e2e.md` `[e2e-pom-shared]` 줄의 「두 스펙에서 겹치는 셀렉터는 POM으로 올린다.」 → 「세 스펙째에서 겹치는 셀렉터는 POM으로 올린다.」, 끝 표시 `(냄새 예외 \`duplicated_code\`)` → `(냄새 \`duplicated_code\`)`

## 수용 조건

- `grep -c '컨테이너가 낀다' spring-domain.md` = 0 · `grep -c '테스트 모듈이 낀다' nestjs.md` = 0
- `grep -c '부르는 쪽을 시험할 때' spring-domain.md` = 1 · `nestjs.md` = 1
- `grep -c '냄새 예외 `duplicated_code`' hooks.md e2e.md` 둘 다 0 · `grep -c '세 곳째에서 필요하면' hooks.md` = 1 · `grep -c '세 스펙째에서' e2e.md` = 1
- `rule_index.py --template ... check` 오류 0 · `bash scripts/syntax-check.sh` 종료 0
