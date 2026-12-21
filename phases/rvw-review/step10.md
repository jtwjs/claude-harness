# Step 10: review-fixes-1

## 읽어야 할 파일

- CLAUDE.md
- 이 파일의 「작업」에 적힌 파일과 줄만 연다

## 의도

- 새 세션 리뷰 1회차(커밋 f1706569)의 지적 일곱을 고친다. 코드 리뷰 1건, 글 리뷰 6건이다
- 리뷰어 글(`agents/code-reviewer.md` · `agents/design-reviewer.md`)도 이번 리뷰가 찾은 결함은 고친다. 사용자가 막은 것은 깨끗한 맥락 시험에서 나온 약점 두 줄(받아들였어도 보안 · 데이터 경계면 확인 필요 · 재현은 실제 치는 꼴)을 더하는 것과 재시험뿐이다(지휘 바로잡음, 2026-12-21). 그 두 줄은 더하지 않는다

## 작업

- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072(훅 · 규칙 재설계 때까지 테스트를 걷어 낸다))
1. 코드 [f170656-1] `plugins/claude-harness/hooks/lib/review_kind.py`의 `TEXT_ENDS`: `.tmpl`로 끝나는 파일 모두가 아니라 `.md.tmpl`로 끝나는 파일만 글 쪽으로 가른다. 나머지 `.tmpl`(`app.yaml.tmpl` · `run.sh.tmpl`)은 코드로 떨어진다. 같은 값을 쓰는 다른 곳이 있으면 `grep -rn TEXT_ENDS plugins/`로 찾아 같이 본다
2. 글 [f170656-1] 검증 체크가 필요한 때를 「위험한 코드는 `code-review-verify`도」로만 적은 곳을 설정에 맞게 고친다. 고칠 꼴: 「코드는 `code-review`, 검증 `code-review-verify`는 설정 `review.verify`대로(기본은 위험한 코드), 글은 `doc-review`」. 대상: `skills/conductor/SKILL.md` · `skills/conductor/references/decisions.md`(두 곳) · `templates/.claude/references/track-brief.md` · `skills/pr-write/SKILL.md`. 고친 뒤 `grep -rn '위험한 코드는' plugins/`가 리뷰어 글 말고는 비어야 한다
3. 글 [f170656-2] 글 리뷰가 보는 글의 목록에 틀과 `.claude/` 아래 글이 빠졌다. `skills/sdd/references/review-criteria.md` 「글 리뷰」 첫 줄과 `skills/sdd/references/review.md` 「변경 종류」 첫 줄에 「틀(templates)의 글 · `.claude/` 아래 글」을 더하고, 「기본 표는 `hooks/lib/review_kind.py`가 정본」이라고 가리킨다
4. 글 [f170656-4] `skills/sdd/references/review.md` 「손으로 부르는 때」의 값 목록에 `LEDGERS` · `ADR` 줄을 더한다. `LEDGERS`: 바뀐 코드 파일에 머리의 `paths:`가 맞는 장부 파일의 절대 경로, 없으면 「장부 없음」. `ADR`: 설계 폴더 `ADR.md`의 절대 경로, 없으면 「못 찾음」

5. 글 [f170656-5] `agents/code-reviewer.md` 「맥락」의 장부 줄: `LEDGERS`의 장부와 같은 층(프론트 · 백엔드 · 운영)의 장부 파일 모두에서 「멈춤」 절을 읽게 한다. 「적히지 않은 장부는 열지 않는다」의 예외로 적는다. `skills/sdd-plan/SKILL.md`의 같은 규칙(「멈춤」 절은 같은 층의 장부 파일 모두에서)과 뜻을 맞춘다. 같은 층 장부를 찾는 법: `LEDGERS`의 파일이 든 폴더의 이름 앞부분(`frontend*` · `backend*` · `operations*`)이 같은 파일
6. 글 [f170656-3] `agents/design-reviewer.md`의 description: 「rule, skill, agent or design texts changed」에서 「design texts」를 「system docs or ADRs outside docs/plans」로 바꾼다. 설계서는 기록이라 글 리뷰가 보지 않는다(`review.md` 「변경 종류」)
7. 글 [f170656-7] `agents/design-reviewer.md` 글 리뷰: `INTENT`가 없거나 한 줄로 되비출 수 없으면 무엇이 없는지 보고하고 결과 줄 없이 멈춘다고 적는다. design-reviewer는 Read · Grep · Glob만 있어 커밋 메시지 · PR 본문을 못 연다(검증 세션 바로잡음). `review-criteria.md`의 읽을 절 표에서 글 리뷰 행에 「증명 규칙」 1을 더한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `review_kind.kind()`가 `deploy/app.yaml.tmpl` · `templates/run.sh.tmpl`을 코드로, `CLAUDE.md.tmpl`을 글로 가른다(검증 세션이 돌려 본다)
- 위 2의 grep 결과
- 5 · 6 · 7: 고친 줄을 검증 세션이 옛 글과 견줘 읽는다

## 안 고치는 지적 (PR 「리뷰 결과」로 옮긴다)

- 글 [f170656-6]: 이번 diff 밖의 줄이다(원래 있던 문제)
- 코드 🟢 둘(위험 폴더 이름의 대소문자 · 다시 쓴 지적이 새 번호로 남음): 제안이라 고치지 않는다
