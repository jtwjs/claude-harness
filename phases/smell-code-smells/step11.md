# step 11: review-fix-2 (올리기 전 글 시험 지적)

tdd: false (사유: ADR-072). 바꿀 파일 셋. 아래 말고 다른 글자는 바꾸지 않는다.

## 고칠 것

1. `plugins/claude-harness/templates/.claude/rules/functional-programming.md` `[calc-no-side-effect]` 줄. 머리 「전역 · 설정 · 현재 시각 · 난수는 인자로 받는다」를 「계산 함수는 전역 · 설정 · 현재 시각 · 난수를 인자로 받는다」로 바꾼다(맞대기: 옛 첫 문장을 빼며 「계산하는 함수 안에서」 범위가 빠짐).
2. `plugins/claude-harness/agents/code-reviewer.md` 출력 꼴의 「냄새 지적은 등급 바로 뒤에 `냄새 <id>`를 쓴다(예: …)」 줄을 이렇게 바꾼다(예시와 200자 이유는 남긴다).
   「냄새 지적은 등급 바로 뒤에 `냄새 <id>`, 이어 `규칙 <스택판 규칙 id>`(없으면 쓰지 않는다)를 쓰고, `수정 제안`에 「이렇게 써라」 고칠 꼴 한 줄을 쓴다(예: `- [abc1234-2] 🟡 냄새 mutable_data 규칙 calc-no-mutation a.ts:7 — …`). 남은 지적 글은 200자에서 잘려서, 뒤에 쓰면 어느 냄새인지 사라진다. 첫 리뷰 1회차의 냄새는 번호 단 🟡로 낸다. 한 자리에 냄새가 여럿이면 지적 하나로 묶고 id를 ` · `로 잇는다. 증거는 그 줄을 보이는 `grep -n` 출력 한 줄이다」
3. `plugins/claude-harness/skills/sdd/references/review-criteria.md` 「구조와 성능」의 「규칙 줄 표시에 예외 id가 있으면(…) 그 규칙대로 쓴 코드는 그 냄새로 보지 않는다.」 끝에 다음 문장을 붙인다.
   「파일 머리말 줄에 달린 예외는 그 파일 규칙 전체에 걸린다.」

## 수용 조건

- `grep -c '계산 함수는 전역' functional-programming.md` = 1 · `grep -c '번호 단 🟡' code-reviewer.md` = 1 · `grep -c '머리말 줄에 달린 예외' review-criteria.md` = 1
- functional-programming.md 본문 ≤ 4096B(`rule_index.py --template ... check`에 이 파일 알림 없음)
- `git diff --numstat`: 파일마다 지운 줄 ≤ 1 · `bash scripts/syntax-check.sh` 종료 0
