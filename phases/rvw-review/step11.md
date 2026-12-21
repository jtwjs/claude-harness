# Step 11: review-fixes-2

## 읽어야 할 파일

- CLAUDE.md
- 이 파일의 「작업」에 적힌 파일과 줄만 연다

## 의도

- 새 세션 리뷰 2회차(커밋 019cb54f)에서 남은 글 지적 하나와 새 글 지적 둘을 고친다. 같은 옛 조건을 적은 코드 주석 한 줄도 같이 고친다
- 깨끗한 맥락 시험에서 나온 약점 두 줄은 더하지 않는다(사용자 결정)

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다))
1. 글 [f170656-1] 남은 곳: `agents/code-reviewer.md` description의 「(first review, or verification of risky code)」를 「(first review, or verification as set by review.verify, by default for risky code)」로 바꾼다
2. 같은 옛 조건의 코드 주석: `hooks/lib/pr_merge_ok.py` 15줄의 「위험한 코드면 code-review-verify 도」를 「검증 code-review-verify 는 `review.verify`대로(기본은 위험한 코드)」로 바꾼다. 주석만 바꾸고 코드는 건드리지 않는다
3. 글 [019cb54-1] `agents/design-reviewer.md` 73줄: 「「증명 규칙」 1의 찾는 순서(PRD · step · 커밋 · PR 본문)는 따르지 않고 `INTENT`만 본다」를 더한다. `skills/sdd/references/review-criteria.md` 8줄 표의 글 리뷰 행을 「「증명 규칙」 1의 되비추기(찾는 곳은 `INTENT`뿐) · 「등급」 · 「글 리뷰」」로 좁힌다
4. 글 [019cb54-2] `agents/design-reviewer.md` description의 「In sdd REVIEW, when rule, skill, agent texts, system docs or ADRs outside docs/plans changed」를 「In sdd REVIEW, when sdd scripts/review_call.py prints a design-reviewer text」로 바꾼다. 무엇이 글인지는 그 스크립트의 표가 정한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -n 'risky code\|위험한 코드면\|위험한 코드는' -- plugins/` 가 「by default for risky code」 · 「기본은 위험한 코드」 꼴 말고는 비어 있다(검증 세션이 본다)

## 안 고치는 것 (PR에 적는다)

- 2회차 코드 🟢: `DOC_NAMES`에 없는 `.md.tmpl`은 `docPaths`에 없으면 기록이 된다. 지금 그런 파일이 없다
- 2회차 글 메모: 같은 층 장부를 가르는 글(`operations*` · 든 폴더)과 코드(`operations.md` · 하위 폴더까지)의 차이. 지금 틀로 갈리는 경우가 없어 지적이 아니다
