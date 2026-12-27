# Step 3: review-card

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-plain-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-6
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · 「경계 · 의존 방향」 · 「상세 설계」
- plugins/claude-harness/skills/sdd/references/human-card.md
- phases/pr-plain/human-card.new.md
- plugins/claude-harness/skills/sdd/references/rule-judgment.md: 「다시 판정」

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 검증 카드를 네 칸으로 바꾸고 볼 것을 가른다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

아래 글자는 정해진 것이다. 뜻을 풀어 다시 쓰지 않는다. 「지금」을 「새 글자」로 그대로 바꾼다. 적지 않은 글은 건드리지 않는다.

`plugins/claude-harness/skills/sdd/references/human-card.md`: 파일 전체를 `phases/pr-plain/human-card.new.md`의 글자로 바꾼다. 바꾼 뒤 둘이 같은지 `diff`로 본다.

`plugins/claude-harness/skills/sdd/references/design.md`

지금:

~~~text
「개인 기록 관련 사실」에서 고른다. `(회사 자료)`가 붙은 사실은 공개 레포에서 고르지 않는다. 이 표는 PRD로 복사된다
~~~

새 글자:

~~~text
「개인 기록 관련 사실」에서 고른다. 적을지는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md` 「검증」의 물음으로 가른다. `(회사 자료)`가 붙은 사실은 공개 레포에서 고르지 않는다. 이 표는 PRD로 복사된다
~~~

`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
PR 본문 「사람이 볼 것」에 어김마다 체크하지 않은 줄을 하나 넣는다. 줄의 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`의 「볼 것과 여는 법」 줄을 따른다: `- [ ] 다시 판정에서도 어긴 규칙: <규칙 글 한 줄>(<id>) — <어긴 자리의 링크> — 통과: 그 자리가 규칙을 지키거나, 안 고치는 이유가 PR에 적혀 있다`. 「사람이 볼 것」이 「없음」이던 PR이면 「없음」 대신 그 글의 검증 카드를 쓰고, 이 줄을 카드의 볼 것 줄로 넣는다.
~~~

새 글자:

~~~text
PR 본문 「사람이 볼 것」 끝에 어김마다 안 고친 지적 줄을 하나 쓴다: `안 고친 리뷰 지적: 확인 필요 <어긴 규칙 글 한 줄>, <어긴 자리의 링크> — <안 고친 이유>`. 볼 것 줄로 쓰지 않는다. 어겼는지는 에이전트가 이미 판정했다. 머지 가드가 이 줄을 세어 멈춘다(`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 3번).
~~~

`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
규칙과 자리를 쓰지 않고 `다시 판정: 보안 지적 <번호> 어김`과 `- [ ] 다시 판정에서도 남은 보안 지적 <번호> — 통과: 사용자가 원문을 보고 정했다`만 쓴다.
~~~

새 글자:

~~~text
규칙과 자리를 쓰지 않는다. 회고 초안에는 `다시 판정: 보안 지적 <번호> 어김`을 쓰고, PR 본문에는 `안 고친 보안 지적 N개`의 수에 더한다.
~~~

`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
「사람이 볼 것」에는 넣지 않는다. 가린 지적이면
~~~

새 글자:

~~~text
PR 본문에는 쓰지 않는다. 가린 지적이면
~~~

`plugins/claude-harness/skills/sdd/references/ship.md`

지금:

~~~text
       - 「사람이 볼 것」에: 다시 판정에서도 어긴 규칙의 체크 줄(
~~~

새 글자:

~~~text
       - 같은 자리에: 다시 판정에서도 어긴 규칙의 안 고친 지적 줄(
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`verify.test`다. 검증 세션이 돌린다)
- `diff phases/pr-plain/human-card.new.md plugins/claude-harness/skills/sdd/references/human-card.md` 출력 없음
- `git grep -nE '다시 판정에서도 (어긴 규칙|남은 보안 지적).*통과|괄호로 단다|에이전트가 못 본 것' -- plugins` 출력 없음
- `git grep -lF '테스트나 다른 에이전트가 낼 수 있나' -- plugins`가 `human-card.md` 하나만 낸다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다
2. 검증 세션이 「불변 규칙」과 바뀐 줄을 견준다
3. 검증 세션이 `phases/pr-plain/index.json`에 결과를 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정** 금지. `scripts/hook-scenes.py`와 `dotfiles/tests/`를 고치지 않는다
- 새 훅 · 새 검사 · 새 테스트를 만들지 않는다
- 쌓기만 하는 기록(`docs/plans/` · `phases/` · ADR)은 고치지 않는다
- `~/.claude` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 읽어도 된다
- 이 step만의 멈춤 조건: 「지금」 글자가 파일에 정확히 한 번 나오지 않으면 고치지 않고 검증 세션에 알린다
