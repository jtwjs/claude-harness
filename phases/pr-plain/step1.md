# Step 1: guard-counts-open-findings

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-pr-plain-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · AC-3 · AC-4
- docs/plans/plugin-pr-plain-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-5 · R-6 · 「상세 설계」 · 「ADR 문턱을 못 넘은 기술 결정」
- SECURITY.md: 막는 장치를 고치기 전에 통째로 읽는다
- docs/hook-authoring.md: 통째로 읽는다
- plugins/claude-harness/hooks/lib/pr_merge_ok.py: `human_left` · `visible_lines` · 머리 주석
- plugins/claude-harness/docs/merge-conditions.md

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 — 남은 지적 줄이 있으면 가드가 멈춘다

## 작업

TDD 아님: ADR-072(이 레포는 플러그인 테스트를 두지 않는다).

`plugins/claude-harness/hooks/lib/pr_merge_ok.py`

- `human_left(body)`의 시그니처와 돌려주는 값의 뜻은 그대로다: 남은 수, 절이 없으면 0, 가를 수 없으면 `None`
- 모듈 상수로 정규식 하나를 더한다. 줄 앞의 공백 · `>` · `*`를 건너뛴 뒤 `안 고친 리뷰 지적` + `:`(또는 `：`)이나 `안 고친 보안 지적`으로 시작하는 줄에 맞는다. `**안 고친 리뷰 지적:**`처럼 굵게 쓴 줄도 맞는다
- 「사람이 볼 것」 절 안이고 `ITEM`에 맞지 않는 줄이 이 정규식에 맞으면, `SKIPPED`에 걸리지 않을 때 `left`에 1을 더한다. `ITEM`에 맞는 줄의 셈은 바꾸지 않는다(두 번 세지 않는다)
- 절 밖의 같은 글자, `원래 있던 문제:` · `안 고친 글 시험 막힘:` · `안 고친 🟢 지적 N개` 줄은 세지 않는다
- 머리 주석의 조건 3에 이 줄도 센다는 것과 정한 날(사용자 2026-12-27)을 적는다. `human_left`의 docstring도 맞춘다
- 거절 글(`「사람이 볼 것」 N개 남음`)의 글자는 바꾸지 않는다. 있는 장면이 그 글자를 본다

아래 글은 「지금」을 「새 글자」로 그대로 바꾼다.

`plugins/claude-harness/docs/merge-conditions.md`

지금:

~~~text
남은 항목은 PR 본문의 그 절에서 체크칸이 `[x]`가 아니고 줄 끝에 「건너뜀」도 없는 항목이다(하네스 레포 ADR-077 D6)
~~~

새 글자:

~~~text
PR 본문의 그 절에서 둘을 센다. 하나는 체크칸이 `[x]`가 아니고 줄 끝에 「건너뜀」도 없는 볼 것이다(하네스 레포 ADR-077 D6). 다른 하나는 줄 끝에 「건너뜀」이 없는 `안 고친 리뷰 지적:` 줄과 `안 고친 보안 지적` 줄이다(사용자, 2026-12-27)
~~~

`plugins/claude-harness/docs/merge-conditions.md`

지금:

~~~text
- 체크리스트의 지적: 가드는 새 세션 리뷰의 지적만 본다.
~~~

새 글자:

~~~text
- 체크리스트의 지적: 가드는 새 세션 리뷰의 지적과, PR 본문에 적힌 안 고친 지적 줄만 본다. 본문에 안 적힌 지적은 못 본다.
~~~

`plugins/claude-harness/docs/merge-conditions.md`

지금:

~~~text
다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다
~~~

새 글자:

~~~text
본문에 그 줄이 빠졌고 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다
~~~

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(`verify.test`다. 검증 세션이 돌린다)
- 검증 세션이 `human_left`에 본문을 넣는다: 볼 것 2개와 이유 체인 → 2 · 「없음」 → 0 · PR #394 → 2 · 「없음」과 `안 고친 리뷰 지적:` 줄 → 1 · 「없음」과 `안 고친 보안 지적 2개` → 1 · 그 줄 끝에 「건너뜀」 → 0 · `원래 있던 문제:` 줄만 → 0 · 채우지 않은 틀 둘 → 각각 1 이상
- `python3 scripts/hook-scenes.py` 종료 0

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
