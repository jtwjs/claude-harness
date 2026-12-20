# Step 1: testing-rules

`tdd: false`. 사유: ADR-072(이 레포는 테스트를 두지 않는다). 규칙 글이라 허락을 받은 검증 세션이 직접 쓴다.

## 읽어야 할 파일

- docs/plans/rul-2026-12-20/DESIGN-DOC.md: 6절 「테스트 작성 규칙」 · 부록 A의 `testing` 줄
- docs/plans/rul-2026-12-20/ADR.md: D7
- plugins/claude-harness/templates/.claude/rules/testing.md
- plugins/claude-harness/templates/stacks/fe/rules/testing-fe.md

## 의도

- 채우는 수용 조건: AC-9의 규칙 글 몫
- PR #276을 머지할 때 지휘가 남긴 셋(규칙에 없는 줄 · 부딪치는 두 규칙 · 강도가 갈린 줄)도 같이 푼다

## 작업

- `testing.md` 0절을 `test-per-criterion` · `test-edge-when-costly` · `test-behavior-only`로 바꾼다. 절 번호 0 · 1 · 2는 다른 글이 가리켜 그대로 둔다. 5절은 step 2가 `implement.md`로 옮긴다
- `testing-fe.md`에 `story-two-states`를 더한다. 흐름마다 통합을 쓰라는 말을 완료 기준에 든 흐름으로 바꾼다
- `testing-fe-setup.md` · `react-ui.md`를 같은 말로 맞춘다
- `dep-share-at-third`가 다른 규칙의 `shared` 자리보다 먼저라고 한 줄로 정한다. 계산에만 건다
- 필터 replace를 `state-url-history` 규칙으로 뺀다. FSD가 아닌 레포의 컴포넌트 폴더를 `react-one-folder`에 더한다
- 장부 틀은 고치지 않는다(허락 밖)

## Acceptance Criteria

- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 오류 0
- `testing.md`의 본문이 4,096바이트 안이다 → 4,267바이트로 끝났다. 맞추려면 부딪침을 푸는 문장을 빼야 해서 두었다. 알림이고 오류가 아니다
- 새 맥락 에이전트가 바뀐 파일의 옛 글 전체와 새 글을 나란히 놓고 견준 결과가 줄 지도에 있다

## 금지사항

- 이 레포의 `.claude/rules/` · `CLAUDE.md`와 장부 틀을 고치지 않는다
- 새 테스트 파일을 만들지 않는다(ADR-072)
