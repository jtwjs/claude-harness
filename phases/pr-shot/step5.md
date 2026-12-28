# Step 5: unpin-conductor-name

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pr-shot-2026-12-28/PRD.md: 「무엇을」 · 「결정」 · 「수용 조건」의 AC-7 · AC-8
- docs/plans/pr-shot-2026-12-28/ARCHITECTURE.md: 「코드 지도」의 `skills/conductor/references/`와 `templates/.claude/references/` · 「상세 설계」의 「지휘 이름」
- plugins/claude-harness/scripts/brief_check.py(고치지 않는다. 「보고할 곳」을 보는 법만 읽는다)

## 의도

- 채우는 수용 조건: AC-7 · AC-8 — 글이 지휘 이름을 정하지 않는다. 같은 말을 하는 줄이라 한 step에 둔다

## 작업

모든 경로는 `plugins/claude-harness/` 아래다. 글자는 아래에 적힌 그대로 넣는다. 글이 틀렸다고 보면 고치지 않고 검증 세션에 알린다.

찾은 글자: `` `conductor` `` · `rename conductor` · `<레포>-conductor`. 스킬 이름으로 쓴 `conductor`(예: `` `conductor` §8 ``)는 고치지 않는다. `skills/harness-init/SKILL.md`의 `지휘 세션(…)`은 비목표라 고치지 않는다.

### `skills/conductor/references/seat.md`

「세션 종류」 표의 지휘 행 둘째 칸

지금:

~~~~
| 지휘 | `conductor` (옛 사본은 `<레포>-conductor`) |
~~~~

바꾼 뒤:

~~~~
| 지휘 | 정해 두지 않는다. 지금 세션의 이름(`ListAgents` 첫 줄)을 그대로 쓴다 |
~~~~

「처음 돌 때」의 이름 줄 전체

지금:

~~~~
- **세션 이름부터 맞춘다.** `ListAgents` 결과 첫 줄 `This session is <이름>`이 `conductor`(지휘 자리) 또는 옛 이름 `<레포>-conductor`(설정 없이 레포 안)가 아니면, 사용자에게 `/rename conductor` 한 줄을 그대로 보여 주고 다음 단계로 가지 않는다. 세션은 자기 이름을 스스로 바꾸지 못한다(`/rename`은 사용자 입력 명령). 같은 이름이 목록에 이미 있으면 그 세션이 살아 있는 지휘 세션인지 먼저 묻는다
~~~~

바꾼 뒤:

~~~~
- **세션 이름부터 본다.** `ListAgents` 결과 첫 줄 `This session is <이름>`의 이름을 그대로 쓰고, 지시문 「보고할 곳」에 적는다. `offline`이 아닌 다른 세션이 같은 이름을 쓸 때만, 그 세션이 살아 있는 지휘 세션인지 묻고 사용자에게 `/rename <다른 이름>` 한 줄을 보여 준 뒤 다음 단계로 가지 않는다. 세션은 자기 이름을 스스로 바꾸지 못한다(`/rename`은 사용자 입력 명령). 트랙이 열린 동안에는 이름을 바꾸지 않는다. 트랙이 그 이름으로 보고한다
~~~~

### `skills/conductor/references/doorbell.md`

「세션 이름」 문단의 세 문장

지금:

~~~~
사람이 연 세션은 시작 때 `/rename`으로 정한다. 이름은 「세션 종류」 표를 따른다(지휘 `conductor` · 옛 사본 지휘 `<레포>-conductor`). 옛 이름으로 보냈는데 그 세션이 없으면 `conductor`로 보내 보고, 그래도 없으면 사용자가 옮긴다.
~~~~

바꾼 뒤:

~~~~
사람이 연 트랙 세션은 시작 때 `/rename`으로 정한다. 이름은 「세션 종류」 표를 따른다. 지휘에는 지시문 「보고할 곳」의 이름으로 보낸다. 그 이름의 세션이 없으면 사용자가 옮긴다.
~~~~

### `templates/.claude/references/track-brief.md`

「보고할 곳」 행

지금:

~~~~
| 보고할 곳 | `conductor` — 보내는 법은 공통 글 「보고할 곳」 |
~~~~

바꾼 뒤:

~~~~
| 보고할 곳 | `<지휘 세션 이름>` — 보내는 법은 공통 글 「보고할 곳」 |
~~~~

### `templates/.claude/references/tracks.md`

이름 문단의 앞 두 문장

지금:

~~~~
지휘 세션 이름은 `conductor`다(지휘 자리 하나가 레포 여럿을 맡는다 — `conductor` 「지휘 자리」). 이 사본을 업그레이드하기 전 옛 이름 `<레포>-conductor`도 계속 받는다. 각 세션은
~~~~

바꾼 뒤:

~~~~
지휘 세션의 이름은 정해 두지 않는다. 지휘가 지금 쓰는 이름을 지시문 「보고할 곳」에 적는다(지휘 자리 하나가 레포 여럿을 맡는다 — `conductor` 「지휘 자리」). 그 밖의 세션은
~~~~

세션 종류 표의 지휘 행

지금:

~~~~
| 지휘 | `conductor` | 닫지 않는다 | — |
~~~~

바꾼 뒤:

~~~~
| 지휘 | 지휘 세션의 지금 이름 | 닫지 않는다 | — |
~~~~

넘길 것 4번

지금:

~~~~
보고할 곳(`conductor`)
~~~~

바꾼 뒤:

~~~~
보고할 곳(지휘 세션의 지금 이름)
~~~~

## Acceptance Criteria

- `tdd: false`. 이 레포의 플러그인에는 테스트가 없다(ADR-072)
- `bash scripts/syntax-check.sh` 종료 0(`verify.test`. 검증 세션이 돌린다)
- `grep -rnE 'rename conductor|<레포>-conductor|지휘 \| `conductor`|보고할 곳(\(| \| )`conductor`' plugins/claude-harness`에 `skills/harness-init/SKILL.md`의 줄만 나온다
- 채우지 않은 `track-brief.md`를 `brief_check.py`에 넣으면, 지휘 설정이 있을 때와 없을 때 모두 종료 1이고 「빠진 칸: 보고할 곳」이 나온다
- `python3 scripts/hook-scenes.py`의 「어긋남」이 0이다(고치기 전 1160개 · 0)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행하고, 바뀐 글이 「작업」의 글자와 같은지 본다. 구현 세션은 테스트를 돌리지 않는다.
2. ARCHITECTURE.md 「불변 규칙」과 견준다.
3. 결과는 검증 세션이 `phases/pr-shot/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 사람 이름 · 개인 컴퓨터의 실제 경로 · 특정 브라우저 도구의 이름(Playwright는 뺀다)을 쓰지 않는다. 이 레포는 공개돼 있다.
