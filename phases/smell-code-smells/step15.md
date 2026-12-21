# step 15: audit-fix (규칙 감사 지적 둘)

tdd: false (사유: ADR-072). 아래 말고 다른 글자는 바꾸지 않는다. `P/` = `plugins/claude-harness/`.

## 고칠 것

1. 지운 id를 다시 못 쓰게 한다(`rule-writing.md` 머리 칸 표 「`retired` 지운 id. 다시 쓰지 않는다」). `P/templates/.claude/rules/code-smells.md` 머리의 `checked:` 줄 다음에 이 줄을 넣는다(본문은 바꾸지 않는다).
   `retired: ["calc-no-side-effect", "calc-no-di-for-pure", "calc-read-or-write", "calc-no-mutation", "calc-value-object", "calc-named-callback", "calc-early-return", "calc-one-level", "fail-value-first", "dep-share-at-third", "dep-no-util-name", "dep-compose-not-inherit"]`
2. 겹침을 없앤다. `P/templates/stacks/be/kotlin-spring/rules/spring-domain.md`의 「- 범용 계산은 최상위 · 확장 함수로 둔다. 호출 자리의 분기 있는 여러 줄 람다는 `private fun`으로 뺀다. 순수 함수를 `@Component`로 만들지 않는다」 줄에서 끝 문장 「 순수 함수를 `@Component`로 만들지 않는다」를 지운다(같은 뜻이 `[spring-pure-no-bean]`에 있다).

## 수용 조건

- `rule_index.py --template ... check` 폴더 일곱 오류 0(지운 id를 다시 쓴 곳이 있으면 오류가 난다)
- `diff <(tail -n +7 code-smells.md) smell-body.md` 0(머리가 한 줄 늘어 6줄 + 빈 줄)
- `grep -c '순수 함수를 `@Component`로' spring-domain.md` = 0
- `bash scripts/syntax-check.sh` 종료 0
