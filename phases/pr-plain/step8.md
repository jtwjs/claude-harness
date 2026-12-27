# Step 8: fix-review-findings

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · R-6과 「상세 설계」의 `human_left` 줄

## 의도

- 채우는 수용 조건: AC-3 · AC-5 — 새 세션 리뷰의 지적을 고친다. 지적 줄의 건너뜀 표시를 정한 꼴로 읽고, 서로 다르게 말하는 글을 맞춘다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

「지금」을 「새 글자」로 적힌 차례대로 그대로 바꾼다. 적지 않은 글은 건드리지 않는다. phases/pr-plain/의 .new.md 파일은 고치지 않는다.

`plugins/claude-harness/hooks/lib/pr_merge_ok.py`

지금:

~~~text
같은 절의 `안 고친 리뷰 지적:` 줄과 `안 고친 보안 지적` 줄도 줄 끝에 「건너뜀」이 없으면 하나씩 센다(사용자 2026-12-27).
~~~

새 글자:

~~~text
같은 절의 `안 고친 리뷰 지적:` 줄과 `안 고친 보안 지적` 줄도 하나씩 센다(사용자 2026-12-27). 마지막 ` — ` 바로 뒤가 `건너뜀:`인 줄은 뺀다.
~~~

`plugins/claude-harness/hooks/lib/pr_merge_ok.py`

지금:

~~~text
OPEN_FINDING = re.compile(r"[\s>*]*안 고친 (?:리뷰 지적\**[:：]|보안 지적)")
~~~

새 글자:

~~~text
OPEN_FINDING = re.compile(r"[\s>*]*안 고친 (?:리뷰 지적\**[:：]|보안 지적)")
# 지적 줄의 건너뜀 표시. 지적 줄은 이유가 자유 글이라 체크칸 줄보다 좁게 읽는다
FINDING_SKIPPED = re.compile(r"\s—\s+건너뜀\s*[:：][^—]*$")
~~~

`plugins/claude-harness/hooks/lib/pr_merge_ok.py`

지금:

~~~text
OPEN_FINDING.match(ln) and not SKIPPED.search(ln.strip())
~~~

새 글자:

~~~text
OPEN_FINDING.match(ln) and not FINDING_SKIPPED.search(ln)
~~~

`plugins/claude-harness/docs/merge-conditions.md`

지금:

~~~text
다른 하나는 줄 끝에 「건너뜀」이 없는 `안 고친 리뷰 지적:` 줄과 `안 고친 보안 지적` 줄이다(사용자, 2026-12-27)
~~~

새 글자:

~~~text
다른 하나는 `안 고친 리뷰 지적:` 줄과 `안 고친 보안 지적` 줄이다(사용자, 2026-12-27). 지적 줄은 마지막 ` — ` 바로 뒤가 `건너뜀:`일 때만 뺀다(지휘, 2026-12-27)
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
사용자가 그대로 머지하기로 했으면 줄 끝에 `건너뜀: <이유(선택)>`을 단다. 체크칸과 같이 사용자가 하거나 사용자가 시켰을 때만 단다. 보안 지적 줄에는 사용자가 원문을 본 뒤에만 단다.
~~~

새 글자:

~~~text
사용자가 그 줄을 건너뛰라고 말했을 때만 줄 맨 끝에 ` — 건너뜀: <이유(선택)>`을 단다. 그 밖에는 지적 줄에 `건너뜀:`을 쓰지 않는다. 「머지」라는 답은 건너뛰라는 말이 아니다. 보안 지적 줄에는 사용자가 원문을 본 뒤에만 단다.
~~~

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
사람이 볼 수용 조건(표의 「사람이 볼 것」 열, 옛 체크 목록은 👤)이 없으면
~~~

새 글자:

~~~text
사람이 볼 수용 조건(표의 「사람이 볼 것」 열, 옛 체크 목록은 👤. 카드 글의 가르는 물음으로 거른 뒤)이 없으면
~~~

`plugins/claude-harness/skills/sdd/references/ship.md`

지금:

~~~text
「사람이 볼 것」 열에서 다시 만든다. 그 열에 볼 줄이 없을 때만 0개다)
~~~

새 글자:

~~~text
「사람이 볼 것」 열에서 다시 만든다. 그때도 카드 글의 가르는 물음으로 거른다. 거르고 남은 줄이 없을 때만 0개다)
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
사람이 볼 번호는 표면 「사람이 볼 것」 열에 글이 있는 줄이다.
~~~

새 글자:

~~~text
사람이 볼 번호는 표면 「사람이 볼 것」 열에 글이 있는 줄 가운데 카드 글의 가르는 물음으로 거르고 남은 줄이다.
~~~

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
안 고친 지적은 PR 본문 「사람이 볼 것」 끝에 적는다(트랙의 원래 있던 문제는 보고에만).
~~~

새 글자:

~~~text
안 고친 지적은 PR 본문 「사람이 볼 것」 끝에 적는다(안 고친 🟢와 트랙의 원래 있던 문제는 보고에만).
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(검증 세션이 돌린다)
- `python3 scripts/hook-scenes.py` 어긋남 0(검증 세션이 돌린다)
- 새 글자 9곳이 파일에 있다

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
