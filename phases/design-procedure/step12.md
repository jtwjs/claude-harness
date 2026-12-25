# Step 12: board-list-order

보드 목록을 뽑는 줄을 세 확인의 차례로 읽히게 한다(정함: 지휘(트랙 추천 수용) · 2026-12-25). 글자 그대로 넣는다.

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## 작업

- `plugins/claude-harness/skills/sdd/references/design-brief.md` §5 「그리기 전」 첫 항목: 「PRD에 나온 화면이 모두 보드 목록에 있는지 먼저 본다. 전이표의 행 하나가 보드 하나다. 행 수와 보드 수를 맞춘다.」 → 「보드 목록은 이 차례로 뽑는다: ① PRD에 나온 화면이 모두 브리프에 있나 ② 화면마다 전이표나 `전이표 없음: <이유>`가 있나 ③ 전이표의 행 수와 보드 수가 맞나. 행 하나가 보드 하나다.」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only <기준 커밋>`이 위 파일뿐이다
