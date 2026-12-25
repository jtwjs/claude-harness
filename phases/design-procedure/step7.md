# Step 7: order-words

구현 세션이 step 4에서 짚은 둘을 고친다. 실제 확인(step 6)보다 먼저 돈다. 아래 글자 그대로 넣는다. 자리가 글자와 안 맞으면 고치지 말고 알린다.

- `tdd: false`: 이 레포에는 테스트가 없다(ADR-072)

## 작업

- `plugins/claude-harness/skills/sdd/SKILL.md` ③ REVIEW 행: `→ 「체크리스트」 → 「새 세션 리뷰」`를 `→ 🎨 화면 대조(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-reconcile.md`) → 「체크리스트」 → 「새 세션 리뷰」`로 바꾸고, 같은 칸 끝의 ` 🎨 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design-reconcile.md``를 지운다. 까닭: `review.md`의 차례와 같게 한다
- `plugins/claude-harness/skills/sdd/references/plan.md` §3-b 마지막 줄의 「같은 칸에 스타일 정본도 적는다」를 「「읽어야 할 파일」에 스타일 정본도 적는다」로 바꾼다. 까닭: 윗줄이 칸 둘을 말해 어느 칸인지 갈린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only <기준 커밋>`이 위 두 파일뿐이다
