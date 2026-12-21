# step 13: drop-fp-rule (공용 함수형 규칙을 지우고 두 줄만 옮긴다)

tdd: false (사유: ADR-072). 근거: 사용자 결정(지휘 경유, 2026-12-22) A. 앞서 정한 「겹치는 3줄만 줄이고 9줄은 둔다」를 뒤집는다. 아래 말고 다른 글자는 바꾸지 않는다. 경로 앞 `P/` = `plugins/claude-harness/`.

## 지운다 (git rm)

- `P/templates/.claude/rules/functional-programming.md`
- `P/templates/.claude/references/functional-design.md`
- `P/templates/.claude/references/implementation-patterns.md`

## 옮긴다

1. `P/templates/.claude/rules/every-change.md` 마지막 규칙 줄 뒤에, 지우기 전 함수형 규칙의 `[dep-share-at-third]` 줄을 글자 그대로(표시 `(냄새 예외 \`duplicated_code\`)` 포함) 한 줄 더한다.
2. `P/templates/stacks/be/kotlin-spring/rules/spring-domain.md` 마지막 규칙 줄 뒤에:
   `- **[spring-pure-no-bean]** 계산(인자만으로 값이 정해지는 함수)은 빈(\`@Component\` · \`@Service\`)으로 만들지 않고 최상위 함수나 \`object\`로 둔다. 주입할 것이 없는데 시험에 스프링 컨테이너가 낀다`
3. `P/templates/stacks/be/nestjs/rules/nestjs.md` 마지막 규칙 줄 뒤에:
   `- **[nest-pure-no-injectable]** 계산(인자만으로 값이 정해지는 함수)은 \`@Injectable\`로 만들지 않고 모듈 밖 함수로 둔다. 주입할 것이 없는데 시험에 테스트 모듈이 낀다`

## 고친다

4. `P/scripts/rule_lay.py` `candidates()`: `kotlin = …` 줄과 `elif src.name == "functional-programming.md":` 갈래(세 줄)를 지운다.
5. `P/skills/harness-init/SKILL.md`
   - :208 「`.claude/rules/` 규칙 여덟과 `.claude/references/implementation-patterns.md`(구현 패턴 6개). 아래」 → 「`.claude/rules/` 규칙 여덟. 아래」
   - :222 「규칙은 TS면 `typescript.md` · `functional-programming.md`, Kotlin이면 `functional-programming.md`, ⑨면」 → 「규칙은 TS면 `typescript.md`, ⑨면」
6. `P/templates/stacks/README.md`
   - :16 「공통 층 `be/rules/` + 공통 `functional-programming`. Kotlin」 → 「공통 층 `be/rules/`. Kotlin」
   - :17 「TS 조건부 두 파일(`typescript` · `functional-programming`) + 공통 층」 → 「TS 조건부 파일 `typescript` + 공통 층」
7. `P/templates/stacks/be/kotlin-spring/pack.md:44` 「 + 공통 `rules/functional-programming.md`(적재적소 표 · 함수 3층이 Kotlin에도 걸린다)」를 지운다.
8. `P/templates/stacks/{be/nestjs,fe/react-vite,fe/nextjs}/pack.md:3` 「`rules/{typescript,functional-programming}.md`」 → 「`rules/typescript.md`」(세 파일).
9. `P/templates/.claude/rules/testing.md` `[test-mock-smell]` 「가르는 법은 ⏬ `.claude/references/implementation-patterns.md` 패턴 1이다」 → 「어느 냄새인지는 `code-smells.md`의 `side_effects_in_calculation` · `referential_opacity`로 본다」
10. `P/templates/stacks/be/rules/domain.md:8` 「 ⏬ 함수와 객체를 고르기 애매하면 `.claude/references/functional-design.md`를 연다.」를 지운다.
11. `P/agents/code-reviewer.md:100` 예시의 「규칙 calc-no-mutation」 → 「규칙 state-copy-update」.

`fe/rules/fsd.md:29`의 `dep-share-at-third`는 id가 every-change로 옮겨 살아 있어 고치지 않는다.

## 수용 조건

- `grep -rn 'functional-programming\|functional-design\|implementation-patterns' plugins/` 0줄
- `grep -c 'dep-share-at-third' every-change.md` = 1 · `spring-pure-no-bean` · `nest-pure-no-injectable` 각 1
- `rule_index.py --template ... check` 폴더 일곱 모두 오류 0(본문 크기 알림은 보고)
- `bash scripts/syntax-check.sh` 종료 0
