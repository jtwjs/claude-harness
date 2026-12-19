# Step 2: pr-body

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 불변 규칙(특히 5 · 6)
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 「리뷰 결과를 본문에 싣는다」
- 앞 step이 고친 `plugins/claude-harness/skills/sdd/references/reflect.md`와 `ship.md`

## 의도

- 채우는 수용 조건: AC-4. 머지를 정하는 사람이 PR 하나에서 다 본다.
- tdd가 false인 이유: ADR-072.

## 작업

경로는 `plugins/claude-harness/` 아래다.

1. `skills/pr-write/references/body-template.md`
   - 「결정 기록」 표에 「누가」 열을 더한다. 값은 사용자 · 지휘 · 트랙이다. 트랙이 스스로 정한 것도 여기 한 행씩 적는다.
   - 「결정 기록」의 설계 세트 줄을 `ship.md` 「PR이 여러 개인 작업」과 맞춘다. PR이 하나면 지금 꼴 그대로다. 여러 개면 PR 번호와, 되살린 세트가 온 PR · 커밋을 같은 줄에 적는다.
   - 「모델이 검증한 것」 뒤에 절 셋을 이 차례로 넣는다.
     - 「리뷰 결과」: 표 `번호 | 등급 | 한 줄 | 고쳤나`. 지적이 없으면 「없음」, 안 돌렸으면 「미실행」. 안 고쳤으면 이유를 적는다.
     - 「못 본 것」: 돌려 보지 못한 것과 까닭. 없으면 「없음」. 구현 세션이 보낸 것도 여기 모은다. 확인을 떠넘기거나 반대 증거를 설명으로 넘긴 것은 「확인 필요」로 적는다.
     - 「배포 뒤 볼 것」: 무엇을 · 언제 · 어디서. 없으면 「없음」.
   - 공개 레포면 안 고친 보안 지적은 개수만 적고, 내용은 지휘(혼자면 사용자)에게 보고한다.
   - 「회고」 절을 초안의 다섯 칸 그대로 받게 고친다.
   - 맨 위 「기본 구조」 줄을 새 차례로 맞춘다.
2. `skills/pr-write/SKILL.md` 5단계: 새 절이 고정 칸이라는 것, 레포에 PR 틀이 있어도 넣는다는 것, PR 뒤에 본문을 고칠 때는 지금 본문을 다시 읽고 자기 칸만 바꾼다는 것을 적는다. 「확인 필요」를 세는 4.6단계 규칙은 「못 본 것」의 「확인 필요」도 세게 한 구절만 더한다.
3. `templates/.github/PULL_REQUEST_TEMPLATE.md`: 사람이 만드는 PR도 같은 자리를 보게 새 절과 「누가」 열을 넣는다. 「남은 것 · 확인 필요」와 겹치지 않게 맞춘다.
4. `skills/sdd-review/SKILL.md` 「4. 회차 기록」: `issues`를 `{"grade", "text", "fixed"}` 목록으로 바꾼다. `fixed`는 `true` 또는 안 고친 이유다. 번호는 목록의 차례다. 고친 뒤 값을 바꾸라고 적는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `body-template.md`의 코드 블록 안에 `## 리뷰 결과` · `## 못 본 것` · `## 배포 뒤 볼 것`이 하나씩 있고, `## ⚠️ Risk Score:` 줄이 지금 꼴로 하나다
- 「기본 구조」 줄의 차례가 틀의 절 차례와 같다
- `sdd-review`에서 바뀐 곳은 「회차 기록」뿐이다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 틀로 본문을 하나 채워 머지 가드의 Risk Score 정규식에 걸리는지 본다.
2. 결과는 검증 세션이 `phases/flw-retro-pr/index.json`에 적는다.

## 금지사항

- `hooks/lib/pr_merge_ok.py`와 머지 조건의 개수를 적은 글을 고치지 않는다. 묶음 2 몫이다.
- `code-reviewer`를 부르는 조건을 고치지 않는다.
- 규칙 파일과 소유 경로 밖을 고치지 않는다.
- hook 우회, 요청 범위 밖 수정 금지. `~/.claude` 아래를 읽지 않는다.
