# Step 4: pr-body-order

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-plain-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-4 · AC-6
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-4 · R-6 · 「코드 지도」의 마지막 두 행 · 「상세 설계」
- plugins/claude-harness/skills/pr-write/references/body-template.md
- phases/pr-plain/body-template.new.md
- plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md
- phases/pr-plain/pull-request-template.new.md
- plugins/claude-harness/skills/pr-write/SKILL.md: 「5단계」

## 의도

- 채우는 수용 조건: AC-1 · AC-4 · AC-6 — PR 틀 둘과 PR을 쓰는 스킬이 같은 차례를 쓴다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

아래 글자는 정해진 것이다. 뜻을 풀어 다시 쓰지 않는다. 「지금」을 「새 글자」로 그대로 바꾼다. 적지 않은 글은 건드리지 않는다.

파일 둘은 통째로 바꾼다. 바꾼 뒤 `diff`로 같은지 본다.

- `plugins/claude-harness/skills/pr-write/references/body-template.md` ← `phases/pr-plain/body-template.new.md`
- `plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md` ← `phases/pr-plain/pull-request-template.new.md`

`plugins/claude-harness/skills/pr-write/SKILL.md`

지금:

~~~text
틀에 있는 절은 옮기거나 접지 않는다. 틀에 없는 칸만 더한다. 「사람이 볼 것」 · 「전 → 후」 · 「바뀌지 않은 것」 세 칸과 Risk Score 표 가운데 틀에 없는 것을 첫 섹션 아래에 이 순서로 추가한다.
~~~

새 글자:

~~~text
「전 → 후」는 늘 본문 맨 위에 둔다. 틀에 없으면 맨 위에 더하고, 틀의 다른 자리에 있으면 맨 위로 옮긴다. 틀에 있는 그 밖의 절은 옮기거나 접지 않는다. 틀에 없는 칸만 더한다. 「사람이 볼 것」 · 「바뀌지 않은 것」 두 칸과 Risk Score 표 가운데 틀에 없는 것을 「전 → 후」 다음 절 아래에 이 순서로 추가한다.
~~~

`plugins/claude-harness/skills/pr-write/SKILL.md`

지금:

~~~text
틀의 「사람이 볼 것」이 첫 섹션 바로 아래에 있으면
~~~

새 글자:

~~~text
틀의 「사람이 볼 것」이 「전 → 후」 다음 절 바로 아래에 있으면
~~~

`plugins/claude-harness/skills/pr-write/SKILL.md`

지금:

~~~text
지우지 않고, 쓸 것이 없으면 `해당 없음: <이유>` 한 줄을 둔다. PR마다
~~~

새 글자:

~~~text
지우지 않는다. 쓸 것이 없으면 「전 → 후」에는 `보이는 것은 그대로다: <무엇을 고쳤나>`를, 「바뀌지 않은 것」에는 `해당 없음: <이유>`를 한 줄 둔다. PR마다
~~~

`plugins/claude-harness/skills/pr-write/SKILL.md`

지금:

~~~text
본문 첫머리(템플릿이 있으면 첫 섹션)는 `sdd` ⑤ 마무리의 세 줄 요약을 그대로 쓴다(형식 정본은 그 절). `sdd` 밖에서 불렸으면 같은 세 줄을 지금 쓴다.
~~~

새 글자:

~~~text
Summary에는 `sdd` ⑤ 마무리의 세 줄 요약 가운데 「왜」와 「위험」 두 줄을 글자 그대로 쓴다(형식 정본은 그 절). `sdd` 밖에서 불렸으면 같은 두 줄을 지금 쓴다. 레포 틀에 Summary가 없으면 「전 → 후」 다음 절(「무엇을 · 왜」 등)에 이 두 줄을 쓰고 Summary 절을 따로 더하지 않는다.
~~~

`plugins/claude-harness/skills/pr-write/SKILL.md`

지금:

~~~text
틀에 그 절이 없으면 첫 섹션 바로 아래에 둔다.
~~~

새 글자:

~~~text
틀에 그 절이 없으면 「전 → 후」 다음 절 바로 아래에 둔다.
~~~

`plugins/claude-harness/skills/sdd/references/ship.md`

지금:

~~~text
같은 세 줄을 PR 본문 첫머리 · `review` 카드 「작업 요약」 · 지휘 보고가 그대로 쓴다 — 곳마다 새로 쓰면 세 곳이 서로 다른 말을 한다.
~~~

새 글자:

~~~text
같은 세 줄을 `review` 카드 「작업 요약」과 지휘 보고가 그대로 쓴다. PR 본문의 Summary는 그 가운데 「왜」와 「위험」 두 줄을 글자 그대로 쓴다. 「무엇」은 본문 맨 위 「전 → 후」가 말한다. 곳마다 새로 쓰면 세 곳이 서로 다른 말을 한다.
~~~

`plugins/claude-harness/docs/track-common.md`

지금:

~~~text
(PR 본문 첫머리와 같은 세 줄)
~~~

새 글자:

~~~text
(「왜」와 「위험」 줄은 PR 본문 Summary와 같다)
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
혼자면 PR 본문 「사람이 볼 것」 끝에 안 고친 지적과 같은 꼴로 쓴다.
~~~

새 글자:

~~~text
혼자면 PR 본문 「사람이 볼 것」 끝에 쓴다. 꼴은 본문 틀의 그 절 주석에 있다.
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
`fixed`가 `true`가 아닌 지적만 옮긴다.
~~~

새 글자:

~~~text
`fixed`가 `true`가 아닌 🟡 이상과 `확인 필요`만 옮긴다. 안 고친 🟢는 보고의 「남은 문제」에만 쓴다.
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
PR 본문에 적을 것(안 고친 🟢의 개수 · 「못 본 것」)이 있으면
~~~

새 글자:

~~~text
PR 본문 「못 본 것」에 적을 것이 있으면
~~~

`plugins/claude-harness/skills/sdd/references/ship.md`

지금:

~~~text
`index.json`의 `reviews`에서 `fixed`가 `true`가 아닌 지적(
~~~

새 글자:

~~~text
`index.json`의 `reviews`에서 `fixed`가 `true`가 아닌 🟡 이상과 `확인 필요` 지적(
~~~

`plugins/claude-harness/skills/sdd/references/doc-trial.md`

지금:

~~~text
남은 행을 안 고친 지적으로 PR 본문 「사람이 볼 것」 끝에 적는다.
~~~

새 글자:

~~~text
남은 행을 PR 본문 「사람이 볼 것」 끝에 `안 고친 글 시험 막힘: <한 줄>`로 적는다.
~~~

`plugins/claude-harness/skills/sdd/references/interview.md`

지금:

~~~text
남은 지적과 안 고친 이유는 PR 본문 「사람이 볼 것」 끝에 쓴다.
~~~

새 글자:

~~~text
남은 지적과 안 고친 이유는 PR 본문 「사람이 볼 것」 끝에 쓴다. 남은 🟢는 PR 본문에 쓰지 않고 마지막 보고에 쓴다.
~~~

`plugins/claude-harness/skills/sdd/references/flow.md`

지금:

~~~text
| 마무리 | 세 줄 요약 | 검증 세션 | PR 본문을 보는 사용자 ·
~~~

새 글자:

~~~text
| 마무리 | 세 줄 요약 | 검증 세션 | PR 본문을 보는 사용자(「왜」와 「위험」 두 줄) ·
~~~

`plugins/claude-harness/skills/conductor/references/decisions.md`

지금:

~~~text
     - 볼 것이 있으면 PR 본문의 검증 카드(
~~~

새 글자:

~~~text
     - PR 본문의 「전 → 후」 절과 Summary의 「위험」 줄. 검증 카드에는 무엇이 바뀌고 무엇이 위험한지가 없다. 본문에 그 절이나 줄이 없으면 「없음」이라고 쓴다
     - 볼 것이 있으면 PR 본문의 검증 카드(
~~~

`plugins/claude-harness/skills/harness-init/SKILL.md`

지금:

~~~text
레포에 이 파일이 있고 그 안에 「확인 기록」 제목이 있을 때만 안내 한 줄을 보인다: 「템플릿 PR 틀에서 접힌 확인 기록이 없어졌어요. PR 본문에는 사람이 볼 것만 남아요. 받으려면
~~~

새 글자:

~~~text
레포에 이 파일이 있고 그 안에 「전 → 후」 제목이 없을 때만 안내 한 줄을 보인다: 「템플릿 PR 틀의 맨 위가 「전 → 후」로 바뀌고 접힌 확인 기록이 없어졌어요. 받으려면
~~~

`plugins/claude-harness/skills/harness-init/SKILL.md`

지금:

~~~text
제목이 없거나 레포에 이 파일이 없으면 안내하지 않는다 |
~~~

새 글자:

~~~text
그 제목이 있거나 레포에 이 파일이 없으면 안내하지 않는다 |
~~~


`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
PR 본문에는 `안 고친 보안 지적 N개`의 수에 더한다.
~~~

새 글자:

~~~text
PR 본문의 `안 고친 보안 지적 N개`에는 되돌린 줄까지 센 수를 쓴다.
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`verify.test`다. 검증 세션이 돌린다)
- `diff`로 틀 둘이 각각 `.new.md`와 같다
- 채우지 않은 틀 둘을 `human_left`에 넣으면 각각 1 이상
- `git grep -nE '안 고친 🟢 지적 N개|🟢는 개수만|안 고친 🟢의 개수|PR 본문 첫머리|본문 첫머리\(' -- plugins` 출력 없음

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
