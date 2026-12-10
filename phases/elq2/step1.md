# Step 1: script-guards

## 읽어야 할 파일

- CLAUDE.md, `docs/elq2-2026-12-10/PRD.md`(범위 ① · ③ · ⑤, AC-1~3)
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` 전체(`LEARN_RE` · `_first_free` · `_review` · `main`의 `wrong`)
- 검증 세션이 넘긴 테스트 `hooks/tests/explain-learn-path.sh` 끝의 세 케이스(`learn_wrong_rejects_symlink_html` · `learn_review_picks_latest_wrong_suffix` · `learn_review_skips_plain_wrong_with_linked_html`)

## 작업

1. `main`의 `wrong`: 저장 폴더의 `<이름>.html`이 링크(`is_symlink()`)면 경로를 내지 않고 stderr에 한 줄을 쓰고 종료 1. 링크를 따라가 읽지 않는다. 지금 「없다」 분기와 같은 꼴로 둔다.
2. `_review`의 `wrong` 줄: 같은 HTML의 틀린 목록 사이에서는 번호가 큰 것(`.wrong.md`는 1, `.wrong-<n>.md`는 n)을 최근으로 본다. 다른 HTML끼리는 지금처럼 이름 순(날짜 머리)이다. 정렬 키만 바꾼다. 링크 거름은 그대로 둔다.
3. 독스트링의 `wrong` · `review` 설명을 바뀐 동작에 맞춘다.

## 수용 조건

- 위 세 테스트 통과, 다른 테스트 그대로 통과(판정 스크립트 둘)
- `new` · `list` 하위 명령은 바뀌지 않는다

## 하지 말 것

- 테스트 파일을 고치지 않는다. 테스트를 실행하지 않는다(검증 세션 몫).
- SKILL.md · 틀 · learn-look.md는 고치지 않는다(step 2 몫).
