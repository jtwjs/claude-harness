# Step 3: plan-and-review-texts

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 불변 규칙과 「코드 지도: 묶음 4」
- `docs/plans/flw-2026-12-19/DESIGN-DOC.md`의 「누가 어느 칸을 읽나」 · 「에이전트가 더 잘 읽게 고치기」
- 고칠 파일: `plugins/claude-harness/skills/sdd-plan/SKILL.md` · `skills/sdd-review/SKILL.md` · `skills/sdd/references/implement.md` · `agents/test-writer.md` · `skills/pr-write/references/body-template.md` · `skills/conductor/references/decisions.md`(관문 2의 설명), `README.md`는 틀리게 되는 줄만

## 의도

- 채우는 수용 조건: AC-11. 에이전트는 필요한 칸만 읽고, 리뷰를 시작할 때 설계서가 바뀌었는지 한 번 더 본다.
- tdd가 false인 이유: ADR-072.

## 작업

1. `sdd-plan/SKILL.md`
   - step 틀의 「세 장을 통째로 읽기」를 필요한 칸으로: PRD 「무엇을」 한 문장은 늘, 그리고 이 step의 `AC-N` · `R-N` · 코드 지도의 파일 · ADR의 결정 주제. 자세한 내용이 필요하면 ARCHITECTURE의 칸 이름을 댄다. 설계서를 따로 가리키지 않는다
   - §0의 관문 줄: 종료 2의 까닭이 셋(열린 「정할 것」 · 복사한 칸이 다름 · 설계서가 바뀜)임을 적고, 뒤의 둘은 세션이 관문이 낸 법대로 고친 뒤 한 번 다시 돌린다. 열린 「정할 것」은 지금처럼 묻는다. 「견주다 오류」면 한 번 다시 돌리고, 그래도 같으면 넘어가지 않는다. 지휘가 있으면 지휘에, 없으면 사용자에게 오류 글을 그대로 알린다
   - 옛 꼴의 세 장이면 번호가 없는 칸은 칸 이름으로 가리킨다
2. `sdd-review/SKILL.md`
   - 시작할 때 `gate.py`를 한 번 더 돌린다. 종료 2면 🟡로 적고 고친 뒤 이어 간다. 「견주다 오류」는 `sdd-plan` §0과 같은 길이라고 가리킨다. 코드가 바뀐 설계와 맞는지도 본다
   - 「사람이 볼 것」: 수용 조건 표의 「사람이 볼 것」 열이 찬 번호, 옛 꼴이면 `👤`가 붙은 번호. 출력 꼴은 그대로다
   - 「맡는 쪽」은 표의 열에서 읽는다
   - `code-reviewer`를 부르는 조건과 「쓴 원칙」 줄은 건드리지 않는다
3. `👤`나 수용 조건의 체크 목록 꼴을 말하는 나머지 글(`test-writer.md` · `body-template.md` · 지시문 틀 등)을 낱말 여러 개로 찾아 두 꼴을 다 읽게 맞춘다
4. `decisions.md` 관문 2: 관문이 견주기 둘도 본다고 한 구절 더한다. 머지 조건 글은 건드리지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- step 틀에서 세 장을 통째로 읽으라는 글이 0곳이다
- 수용 조건의 옛 꼴(체크 목록 · `👤`)과 새 꼴(표의 열)을 둘 다 읽는 글이 된다

## 검증 절차

1. 검증 세션이 위 명령과 글 대조를 한다. 구현 세션은 문법 검사만 돌린다.
2. 결과는 검증 세션이 `phases/flw-three-docs/index.json`에 적는다.

## 금지사항

- `agents/code-reviewer.md`를 고치지 않는다(5단계 몫). 묶음 5 · 6의 몫을 고치지 않는다.
- 규칙 파일, `docs/plans/`, `phases/`, 소유 경로 밖을 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
