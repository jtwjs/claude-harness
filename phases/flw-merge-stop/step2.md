# Step 2: merge-condition-texts

## 읽어야 할 파일

- `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`
- `docs/plans/flw-2026-12-19/ARCHITECTURE.md`의 불변 규칙과 「코드 지도: 묶음 2」
- step 1이 고친 `plugins/claude-harness/hooks/lib/pr_merge_ok.py`의 머리 설명

## 의도

- 채우는 수용 조건: AC-9의 「옛 조건 개수를 적은 글이 0곳」. 가드와 글이 다른 말을 하지 않는다.
- tdd가 false인 이유: ADR-072.

## 작업

경로는 `plugins/claude-harness/` 아래다.

1. 머지 조건을 옮겨 적은 글에 「사람이 볼 것」에 남은 항목 없음을 더한다. 개수(「네 조건」 · 「다섯 조건」 · 「다섯을」 · 「둘 다」)는 빼고 이름으로만 적는다. 다음에 조건이 바뀔 때 숫자가 틀리지 않게 하려는 것이다.
   - `skills/conductor/SKILL.md` 47줄, `skills/conductor/references/decisions.md` 15줄
   - `templates/.claude/references/track-brief.md` 42 · 43 · 72줄, `templates/.claude/references/tracks.md` 88줄
   - `skills/pr-write/SKILL.md` 67 · 69 · 70줄, `skills/pr-write/references/risk-score.md` 3줄
2. `skills/conductor/references/seat.md` 42 · 43줄과 `decisions.md` 21줄은 조건을 하나씩 적지 않는다. 새 조건과 어긋나는 말이 없으면 그대로 둔다.
3. 남은 항목이 있을 때의 길을 `decisions.md` 15줄에 한 번 적는다: 트랙은 머지하지 않고 보고한다. 지휘가 머지 질문 줄에 항목을 같이 보이고 머지 명령을 부른다. 사용자가 확인 창에서 정한다. 줄마다 체크하지 않아도 된다.
4. 체크와 「건너뜀」은 사용자가 하거나 사용자가 시켰을 때만 단다. 트랙이 스스로 달지 않는다. `skills/pr-write/SKILL.md` 96줄에 적는다. 가드는 누가 체크했는지 모르기 때문이다.
5. 같은 줄과 `skills/pr-write/references/body-template.md`의 「사람이 볼 것」 주석에서 「✅ 로 체크」를 체크칸 `[x]`로 고친다. 가드가 세는 것은 체크칸이다.
6. 「사람이 볼 것」 절을 늘 둔다(ADR-077 D13). 항목이 없으면 절 안에 `없음` 한 줄을 쓴다.
   - `skills/pr-write/references/body-template.md`: 「기본 구조」 줄의 「(👤 항목이 있을 때)」와 절 주석의 「없으면 이 절을 뺀다」를 고친다.
   - `skills/pr-write/SKILL.md` 96줄의 「넣지 않는다」를 고친다. 레포에 PR 틀이 있어도 넣는다. PR을 만들기 전에 본문에 이 절이 있는지 본다는 한 줄을 더한다.
   - `templates/.github/PULL_REQUEST_TEMPLATE.md`: 「배포 뒤 볼 것」 뒤에 절을 더한다. 빈 체크칸을 미리 두지 않는다. 채우지 않으면 가드가 남은 항목으로 센다.
   - `skills/sdd-review/SKILL.md` 42줄의 「표시가 없으면 이 칸을 생략한다」를 `없음`으로 맞춘다. 이 파일의 다른 곳은 고치지 않는다.
   - 가드는 절이 없어도 통과시킨다는 것은 `pr_merge_ok.py`에만 적는다.
7. 레포 루트 `.claude/rules/non-obvious-patterns.md`의 「머지 조건을 바꾸면」 줄 하나를 고친다(지휘 허락). 개수로 찾는 법(`세 조건\|네 조건`)을 조건 이름으로 찾는 법으로 바꾸고, 「조건 개수와 이름을 따로 적는다」를 지금에 맞춘다. 다른 줄은 건드리지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `plugins/`에서 머지 조건을 가리키는 「네 조건」 · 「다섯 조건」 · 「다섯을」 · 「넷뿐」이 0곳이다. 시스템 문서의 「네 조건」(`system-docs.md` · `ship.md` · `reflect.md`)은 다른 이야기라 남는다
- 「사람이 볼 것」 절을 빼라고 하는 글이 0곳이다
- 규칙 파일에서 바뀐 줄은 하나다(`git diff --numstat`이 1 · 1)
- 조건 이름을 둘 이상 늘어놓은 글마다 새 조건이 있다. 「규칙 파일 변경 0」 · 「규칙 diff 없음」 · 「Risk」 · 「CI 통과」로 찾아 하나씩 읽는다

## 검증 절차

1. 검증 세션이 개수와 이름으로 각각 찾아 줄마다 읽는다.
2. 결과는 검증 세션이 `phases/flw-merge-stop/index.json`에 적는다.

## 금지사항

- 다른 머지 조건의 뜻을 바꾸지 않는다. `code-reviewer`를 부르는 조건을 고치지 않는다.
- 작업 7의 한 줄 말고는 규칙 파일(`CLAUDE.md`, `.claude/rules/`)과 소유 경로 밖을 고치지 않는다. hook 우회 금지. `~/.claude` 아래를 읽지 않는다.
