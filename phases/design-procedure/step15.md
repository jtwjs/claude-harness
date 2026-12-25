# Step 15: audit-conflicts-rest

step 14에서 넣지 않은 셋과 모자란 하나를 구현 세션의 추천 글자로 고친다. 글자 그대로 넣는다. 부딪히면 고치지 말고 알린다.

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## 작업

모두 `plugins/claude-harness/skills/sdd/references/` 아래다.

**`plan.md`**

- §3-b 첫 문단: 「시안 평가 글(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-critique.md`)로 돌아간다.」 뒤에: 「그 작업 탭에 평가할 보드가 없으면 시안 그리기 글(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-brief.md`)부터 한다. 외부 시안만 있으면 그 글 §4대로 레포에 들인 뒤 평가한다.」
- §2: 「시안 평가로 돌아갈 계획이면 질문을 보내지 않고, 찾아 둔 질문은 시안 평가 글 §3의 질문에 더한다.」 → 「시안 그리기나 시안 평가로 돌아갈 계획이면 질문을 보내지 않는다. 찾아 둔 질문은 시안 그리기로 가면 그 글 §2의 질문에, 시안 평가로 가면 그 글 §3의 질문에 더한다.」

**`review.md`** 🎨 줄

- 「그 대조표와 `올린 것` · `올릴 것` 줄을 「결과」에 붙이고 PR 본문 「리뷰 결과」로 옮긴다.」 → 「그 대조표와 `올린 것` · `올릴 것` 줄을 「결과」에 붙인다. 대조표의 🔴 가운데 방향이 「디자인 → 코드」인 것만 「수정 제안」에 넣는다. 나머지 🔴는 화면 대조 글 §2의 조치를 따른다. 대조표의 🟡는 허용한 오차라 지적으로 세지 않는다. PR 본문 「리뷰 결과」에는 안 고친 🔴 행과 `올린 것` · `올릴 것` 줄, 못 돌렸으면 `화면 대조 미실행` 줄만 옮긴다.」

**`design-reconcile.md`**

- §1 첫 항목: 「시안과 **같은 뷰포트**(desktop·mobile 각각).」 → 「시안과 **같은 뷰포트**로, 디자인 장부에 적힌 화면 크기마다 뜬다. 장부가 없거나 그 칸이 「미정」이면 desktop·mobile 각각이다.」
- §2 토큰 줄: 「`design-system-map.md`에 적힌 토큰 파일이다.」 → 「`design-system-map.md`에 적힌 토큰 파일이고, 그것도 없으면 `DESIGN.md`다.」

**`design-brief.md`** §3 브리프 구성

- 「화면/뷰포트」 칸: 「화면 목록, mobile/desktop」 → 「화면 목록, 디자인 장부에 적힌 화면 크기. 장부가 없거나 그 칸이 「미정」이면 mobile/desktop」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only <기준 커밋>`이 위 네 파일뿐이다
