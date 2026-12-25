# Step 13: token-source-order

글 리뷰 1회차의 지적 하나를 고친다. 글자 그대로 넣는다.

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## 작업

- `plugins/claude-harness/skills/sdd/references/plan.md` §3-b 스타일 정본 줄: 「장부가 없거나 그 칸이 「미정」이면 `.claude/design/DESIGN.md`가 있는지 보고 있으면 적는다. 그것도 없으면 값을 어디서 읽을지 §2의 질문으로 묻는다.」 → 「장부가 없거나 그 칸이 「미정」이면 `.claude/design/design-system-map.md`에 적힌 토큰 파일을, 없으면 `.claude/design/DESIGN.md`를 적는다. 둘 다 없으면 값을 어디서 읽을지 §2의 질문으로 묻는다.」 까닭: 디자인 시스템이 있는 레포에는 `DESIGN.md`가 없다. 레포에 답이 있는데 사람에게 묻고, 그 답이 화면 대조의 정본과 어긋날 수 있다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only <기준 커밋>`이 위 파일뿐이다
