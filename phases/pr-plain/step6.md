# Step 6: fix-doc-trial-gaps

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-6

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 바뀐 글을 새 에이전트에게 따라 하게 했더니 나온 빈칸과, 옛 글과 견줘 빠진 조건을 고친다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

아래 글자는 정해진 것이다. 「지금」을 「새 글자」로 그대로 바꾼다. 같은 파일을 여러 번 고치니 적힌 차례대로 한다. 적지 않은 글은 건드리지 않는다. phases/pr-plain/의 .new.md 파일은 고치지 않는다.

`plugins/claude-harness/skills/sdd/references/human-card.md`

지금:

~~~text
`AC-4` 같은 수용 조건 번호와 새로 지은 이름은 쓰지 않고 무엇인지 풀어 쓴다
~~~

새 글자:

~~~text
`AC-4` 같은 번호나 새로 지은 이름만 쓰지 않고 무엇인지 풀어 쓴다. 검증 카드에는 수용 조건 번호를 아예 쓰지 않는다
~~~

`plugins/claude-harness/skills/sdd/references/human-card.md`

지금:

~~~text
열을 채울 때도 이 물음으로 가른다
~~~

새 글자:

~~~text
열을 채울 때도 이 물음으로 가른다. 리뷰에서 카드를 쓸 때 표의 줄마다 다시 묻는다. 뺀 줄은 답을 낼 수 있는 쪽에 맡기고, 그 결과를 회고 초안에 적는다
~~~

`plugins/claude-harness/skills/sdd/references/human-card.md`

지금:

~~~text
번호 없이 그 글로 수용 조건을 찾는다
~~~

새 글자:

~~~text
번호 없이 그 글로 수용 조건을 찾는다. 「통과:」에는 그 글을 되풀이하지 않고, 열었을 때 무엇이 보이면 되는지를 쓴다. 표가 없는 작은 일이면 볼 것의 이름으로 시작한다
~~~

`plugins/claude-harness/skills/sdd/references/human-card.md`

지금:

~~~text
없으면 `궁극:` 줄에 「추정」을 붙인다
~~~

새 글자:

~~~text
없으면 `궁극:` 줄에 「추정」을 붙인다. 추천이 「고칠 것 있다」면 이유를 고칠 것에서 시작한다: `<고칠 것> → <고치면 좋아지는 것>`. 추천의 확신도는 이유의 근거를 실물로 봤으면 「확인함」이고, 아니면 「추정」이다
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
docs/principles/write-for-readers.md`를 따른다.
~~~

새 글자:

~~~text
docs/principles/write-for-readers.md`를 따른다. 틀에 정해진 꼴의 `—`는 그대로 둔다.
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
안 고친 리뷰 지적은 이 절 끝에 목록이 아닌 맨 글로 쓴다.
~~~

새 글자:

~~~text
안 고친 리뷰 지적은 이 절 끝에 목록이 아닌 맨 글로 쓴다. 지적은 회차 기록(`phases/<묶음>/index.json`의 `reviews`)에서 옮긴다. 빠뜨리면 머지 가드가 못 센다.
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
사용자가 하거나 사용자가 시켰을 때만 단다.
~~~

새 글자:

~~~text
사용자가 하거나 사용자가 시켰을 때만 단다. 보안 지적 줄에는 사용자가 원문을 본 뒤에만 단다.
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
🟢는 쓰지 않는다. 보고의
~~~

새 글자:

~~~text
🟢는 원래 있던 문제여도 쓰지 않는다. 보고의
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
`안 고친 보안 지적 N개`만 쓴다.
~~~

새 글자:

~~~text
`안 고친 보안 지적 N개`만 쓴다. N에는 🟢도 센다.
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
혼자면 PR 본문 「사람이 볼 것」 끝에 쓴다.
~~~

새 글자:

~~~text
혼자면 🟡 이상과 `확인 필요`만 PR 본문 「사람이 볼 것」 끝에 쓴다.
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
예외로 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

새 글자:

~~~text
그 가운데 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
공개 레포의 안 고친 보안 지적은 내용을 옮기지 않고 개수만 쓴다.
~~~

새 글자:

~~~text
공개 레포의 안 고친 보안 지적은 내용을 옮기지 않고 개수만 쓴다. 이 개수에는 🟢도 센다.
~~~

`plugins/claude-harness/skills/sdd/references/ship.md`

지금:

~~~text
`"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

새 글자:

~~~text
그 가운데 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
<어긴 자리의 링크> — <안 고친 이유>`. 볼 것 줄로 쓰지 않는다.
~~~

새 글자:

~~~text
<어긴 자리의 링크> — 한 번 고쳤지만 다시 판정에서도 어겼다`. PR 본문을 아직 안 썼으면 이 줄을 회고 초안에 적어 두었다가 옮긴다. 볼 것 줄로 쓰지 않는다.
~~~

`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
PR 본문에는 쓰지 않는다. 가린 지적이면
~~~

새 글자:

~~~text
「사람이 볼 것」에는 넣지 않는다. 가린 지적이면
~~~

`plugins/claude-harness/skills/conductor/references/decisions.md`

지금:

~~~text
4. 머지 명령을 부른다. 확인 창에서 사용자가 한 번 정한다
~~~

새 글자:

~~~text
4. 머지 명령을 부른다. 확인 창에서 사용자가 한 번 정한다. 안 고친 지적 줄이 있으면 채팅에서 「머지」를 받았어도 확인 창이 뜬다. 창을 없애려고 「건너뜀」을 대신 달지 않는다
~~~

`plugins/claude-harness/skills/sdd/references/flow.md`

지금:

~~~text
PR 본문 「사람이 볼 것」 끝(안 고친 지적)
~~~

새 글자:

~~~text
PR 본문 「사람이 볼 것」 끝(안 고친 지적). 그 줄은 머지 가드도 읽는다
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(검증 세션이 돌린다)
- 빈 본문 틀을 `human_left`에 넣으면 1 이상
- 새 글자 17곳이 파일에 있다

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
