# Step 9: first-look-no-table

구현 세션이 step 8에서 짚은 하나를 고친다. 글자 그대로 넣는다.

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## 작업

- `plugins/claude-harness/skills/sdd/references/design-critique.md` 「처음 보는 눈」: 「전이표에서 그 상태에 보일 부품과 문구에 견준다.」 뒤에 한 문장을 더한다: 「전이표가 없으면 「화면 목적」과 브리프의 「인터랙션」 답에 견준다.」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only <기준 커밋>`이 위 파일뿐이다
