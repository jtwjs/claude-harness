# step 14: dup-into-smell (「세 곳째에서 공용으로」를 중복 코드 냄새가 흡수)

tdd: false (사유: ADR-072). 근거: 사용자 결정(지휘 경유, 2026-12-22). 냄새 목록은 이 한 줄만 고친다(사용자 승인). 아래 말고 다른 글자는 바꾸지 않는다. `P/` = `plugins/claude-harness/`.

## 고칠 것

1. `P/templates/.claude/rules/code-smells.md`의 `duplicated_code` 줄을 이 줄로 바꾼다(계획 폴더 `smell-body.md`와 글자가 같아야 한다).
   `- duplicated_code | 중복 코드 (Duplicated Code): 같은 코드 구조가 세 곳 이상에 있다. 이름이나 가운데 한 단계만 다른 함수도 포함한다. 두 곳까지는 쓰는 곳 안에 둔다.`
2. `P/templates/.claude/rules/every-change.md`의 `[dep-share-at-third]` 줄을 지운다.
3. `P/templates/stacks/fe/rules/fsd.md` `[fsd-shared-no-domain]` 「공용으로 올리는 때는 `dep-share-at-third`다」 → 「공용으로 올리는 때는 냄새 `duplicated_code`다」
4. 새 냄새 글(「두 곳까지는 쓰는 곳 안에 둔다」)과 부딪히는 두 줄의 표시를 짝에서 예외로 바꾼다(규칙 쪽이 먼저, Q4 꼴).
   - `P/templates/stacks/fe/rules/hooks.md` `[hook-extract-when]`(두 곳에서 필요하면 뺀다): `(냄새 \`duplicated_code\`)` → `(냄새 예외 \`duplicated_code\`)`
   - `P/templates/stacks/fe/rules/e2e.md` `[e2e-pom-shared]`(두 스펙에서 겹치면 올린다): `(냄새 \`duplicated_code\`)` → `(냄새 예외 \`duplicated_code\`)`

## 수용 조건

- `tail -n +5 code-smells.md`와 계획 폴더 `smell-body.md`가 `diff` 0
- `grep -rn 'dep-share-at-third' plugins/` 0줄
- `grep -c '냄새 예외 \`duplicated_code\`' hooks.md` = 1 · `e2e.md` = 1
- `rule_index.py --template ... check` 오류 0 · `bash scripts/syntax-check.sh` 종료 0
