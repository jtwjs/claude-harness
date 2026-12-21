# step 10: review-fix-1 (글 리뷰 1회차 🟡 둘)

tdd: false (사유: ADR-072). 바꿀 파일 둘, 줄 셋. 다른 글자는 바꾸지 않는다.

## 고칠 것

1. `plugins/claude-harness/templates/.claude/rules/rule-writing.md` 「쓰는 것」의 `code-smells.md` 줄. 「…`(냄새 예외 \`<id>\`)`를 단다.」 뒤에 다음 문장을 넣는다.
   「한 줄이 둘 다면 `(냄새 \`<id>\` · 예외 \`<id>\`)` 하나로 묶는다. 예외가 둘 넘으면 「예외」 뒤에 ` · `로 잇는다.」
2. `plugins/claude-harness/skills/sdd/references/review-criteria.md` 「구조와 성능」의 「규칙 줄에 `(냄새 예외 …)`가 있으면」 줄을 이렇게 바꾼다.
   「규칙 줄 표시에 예외 id가 있으면(`(냄새 예외 \`<id>\`)`, 또는 묶은 표시 `(냄새 \`…\` · 예외 \`<id>\`)`의 「예외」 뒤) 그 규칙대로 쓴 코드는 그 냄새로 보지 않는다.」
3. 같은 파일 「테스트의 뜻」의 「⚠️ **목이 여러 개 필요한 테스트**」 줄을 이렇게 바꾼다.
   「⚠️ **목이 여러 개 필요한 테스트**를 발견하면 커버리지가 아니라 **구조 문제**로 본다. 맞는 냄새가 있으면(예: 계산에 바깥일이 섞여 목이 늘면 `side_effects_in_calculation`) 그 id로 「구조와 성능」에 올리고, 없으면 이 절의 🟡로 낸다.」

## 수용 조건

- `grep -c '· 예외' rule-writing.md` ≥ 1 · `grep -c '묶은 표시' review-criteria.md` = 1 · `grep -c '없으면 이 절의 🟡' review-criteria.md` = 1
- `git diff --numstat`: 두 파일 각 지운 줄 ≤ 2
- `bash scripts/syntax-check.sh` 종료 0
