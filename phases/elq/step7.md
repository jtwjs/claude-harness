# Step 7: review-fix-2

리뷰 2회차(새 맥락 code-reviewer, 머리 16ae051)의 🟡 하나를 고친다. 🟢(learn-look.md · 틀 주석 글 맞추기 · 하드 링크)는 PR에 알려진 한계로 적는다.

## 읽어야 할 파일

- CLAUDE.md, `plugins/claude-harness/skills/explain/scripts/learn_path.py`의 `LEARN_RE` · `_review`
- 검증 세션이 넘긴 테스트 `hooks/tests/explain-learn-path.sh`의 `learn_review_skips_wrong_with_linked_html`(지금 실패)

## 작업

`_review`가 `wrong` 후보를 고를 때, 짝 원본 HTML이 저장 폴더 안 링크인 틀린 목록은 뺀다. 짝 이름은 틀린 목록 이름에서 `.wrong.md` 또는 `.wrong-<n>.md` 꼬리를 `.html`로 바꾼 것이다. 짝이 없으면 지금처럼 후보로 둔다. 링크를 따라가 읽지 않는다. 독스트링 `review` 설명에 이 한 줄을 더한다. `list` · `new` · `wrong` 하위 명령과 이름 순 정렬은 고치지 않는다.

## 수용 조건

- `learn_review_skips_wrong_with_linked_html` 통과, 다른 테스트 그대로 통과(판정 스크립트 둘)
- 지운 줄 수(`git diff --numstat` 둘째 열) 합 3 이하

## 하지 말 것

- 테스트 파일을 고치지 않는다. 테스트를 실행하지 않는다(검증 세션 몫).
- SKILL.md · 틀 · learn-look.md는 고치지 않는다.
