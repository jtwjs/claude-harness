# Step 7: real-run

kind: measure · tdd: false — 바꿀 파일이 없다. 검증 세션이 한다.

## 작업

1. 실제 환경: 「해당 없음: 글만 바뀜」인지 본다. 훅 · 스크립트가 바뀌었으면 그 파일을 실제 입력으로 돌린다.
2. 규칙 수와 규칙 글 크기를 시작 커밋(e16cbc4a)과 머리에서 같은 셈법으로 재 summary에 적는다. `git diff --stat e16cbc4a HEAD -- plugins/claude-harness/templates .claude/rules CLAUDE.md` 가 비면 전후가 같다.
3. 바뀐 에이전트 둘을 고친 글로 한 번씩 실제로 부른다: 설계 검토자(「확정 전」, 대상은 이 작업의 설계서)와 원인 찾기(이 레포의 지난 고침 하나). 새 줄이 출력에 나오는지 summary에 적는다. 세션이 부르는 것은 설치본이라, 고친 글을 읽혀 따로 돌린 것인지 설치본인지도 적는다.
