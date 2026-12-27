# Step 9: fix-audit-findings

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」

## 의도

- 채우는 수용 조건: AC-3 · AC-5 — 규칙 감사에서 나온 부딪힘 둘을 고치고, 버전을 1.3.0으로 올린다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

「지금」을 「새 글자」로 적힌 차례대로 그대로 바꾼다. 적지 않은 글은 건드리지 않는다. phases/pr-plain/의 .new.md 파일은 고치지 않는다.

`plugins/claude-harness/skills/pr-write/references/body-template.md`

지금:

~~~text
틀에 정해진 꼴의 `—`는 그대로 둔다.
~~~

새 글자:

~~~text
이 틀과 검증 카드가 쓰라고 한 것(`—` · 추천 이유의 `→` 줄 · 파일 이름 · 레포 파일 링크)은 그 글의 지울 것이나 점검에 걸려도 그대로 둔다.
~~~

`plugins/claude-harness/skills/sdd/references/rule-judgment.md`

지금:

~~~text
PR 본문을 아직 안 썼으면 이 줄을 회고 초안에 적어 두었다가 옮긴다.
~~~

새 글자:

~~~text
PR 본문을 아직 안 썼으면 이 줄을 회고 초안에 적어 두었다가 옮긴다. 회차 기록에서 그 규칙의 줄도 `grade`를 `"확인 필요"`로, `fixed`를 `"한 번 고쳤지만 다시 판정에서도 어겼다"`로 바꾼다. 본문의 지적 줄은 회차 기록에서 다시 채우므로, `true`로 두면 이 줄이 빠진다.
~~~

`.claude-plugin/marketplace.json`

지금:

~~~text
"version": "1.2.0"
~~~

새 글자:

~~~text
"version": "1.3.0"
~~~

`.claude/harness.json`

지금:

~~~text
"version": "1.2.0"
~~~

새 글자:

~~~text
"version": "1.3.0"
~~~

`plugins/claude-harness/.claude-plugin/plugin.json`

지금:

~~~text
"version": "1.2.0"
~~~

새 글자:

~~~text
"version": "1.3.0"
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(검증 세션이 돌린다)
- 새 글자 5곳이 파일에 있다
- 버전 파일 셋의 버전이 모두 1.3.0이다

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
