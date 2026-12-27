# Step 7: fix-ambiguous-words

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-6

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 다시 시험한 글에서 두 뜻으로 읽힌 말과, 자리가 빠진 표 이름을 고친다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

「지금」을 「새 글자」로 그대로 바꾼다. 적지 않은 글은 건드리지 않는다. phases/pr-plain/의 .new.md 파일은 고치지 않는다.

`plugins/claude-harness/skills/sdd/references/review.md`

지금:

~~~text
그 가운데 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

새 글자:

~~~text
옮기는 것 가운데 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

`plugins/claude-harness/skills/sdd/references/ship.md`

지금:

~~~text
그 가운데 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

새 글자:

~~~text
옮기는 것 가운데 `"원래 있던 문제"`는 혼자일 때만 옮기고
~~~

`plugins/claude-harness/skills/sdd/references/human-card.md`

지금:

~~~text
볼 것 줄은 수용 조건 표의 「사람이 볼 것」 글로 시작한다
~~~

새 글자:

~~~text
볼 것 줄은 PRD 「수용 조건」 표의 「사람이 볼 것」 글로 시작한다
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(검증 세션이 돌린다)
- 새 글자 3곳이 파일에 있다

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
