# Step 6: review-fix

리뷰 1회차(새 맥락 code-reviewer, 머리 77b8534)의 🟡 둘을 고친다. 나머지 🟡 · 🟢은 알려진 한계로 PR에 적는다(고치지 않는다).

## 읽어야 할 파일

- CLAUDE.md, docs/elq-2026-12-10/ARCHITECTURE.md(「세컨드브레인 밖 읽기」 줄) · ADR.md
- `plugins/claude-harness/skills/explain/scripts/learn_path.py`의 `_review`
- `plugins/claude-harness/skills/explain/SKILL.md` 「## 학습용」 절의 「복습 장」 줄
- `plugins/claude-harness/skills/explain/references/learn-look.md` 「문항 칸」(떠올려 쓰기 꼴)
- 검증 세션이 넘긴 테스트 `hooks/tests/explain-learn-path.sh`의 `learn_review_skips_symlink`(지금 실패)

## 작업

1. `learn_path.py` `_review`: 저장 폴더 안의 링크(심볼릭 링크)는 복습 후보(`past` · `wrong` 둘 다)에서 뺀다. 링크를 따라가 읽지 않는다. `list` · `new` · `wrong` 하위 명령은 고치지 않는다. 독스트링 `review` 설명에 「링크는 건너뛴다」를 더한다.
2. `SKILL.md` 「복습 장」 줄: 옮길 원본 문항이 떠올려 쓰기(`data-kind="recall"`)면 보기 없이 떠올려 쓰기 꼴(`learn-look.md` 「문항 칸」) 그대로 옮긴다는 한 문장을 더한다. 보기를 지어내지 않는다. 학습용 절 밖은 고치지 않는다.

## 수용 조건

- `learn_review_skips_symlink` 통과, 다른 테스트 그대로 통과(판정 스크립트 둘)
- `SKILL.md` 학습용 절 「복습 장」 줄에 `recall` 또는 「떠올려 쓰기」가 1번 이상
- 지운 줄 수(`git diff --numstat` 둘째 열) 합 4 이하

## 하지 말 것

- 테스트 파일을 고치지 않는다. 테스트를 실행하지 않는다(검증 세션 몫).
- 틀(`learn-template.html`) · `learn-look.md` · 정렬 규칙(이름 순)은 고치지 않는다.
