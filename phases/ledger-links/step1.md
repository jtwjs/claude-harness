# Step 1: link-rows-and-state

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-12 · AC-13 · AC-14
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ARCHITECTURE.md: 「불변 규칙」 R-1 ~ R-6 · 「상세 설계」의 「칸」 「명령」 「`state`」
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ADR.md: 「바뀜과 옮김을 적는 자리」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: 통째로. 같은 파일의 `cmd_close` · `ended_asks` · `build_state` 꼴을 따른다
## 의도

- 채우는 수용 조건: AC-2 · AC-3 · AC-4 · AC-5 · AC-6 · AC-12 · AC-13(닫을 때의 알림) · AC-14. 바뀜과 옮김을 새 줄에 남기고 `state`가 끝난 일과 옮긴 일을 가른다

## 작업

바꿀 파일은 `plugins/claude-harness/skills/conductor/scripts/track_ledger.py` 하나다.

- `_CELLS`에 `바꾸는 줄` · `옮긴 줄`을 `_is_number`로 더한다. `_parse_row`는 닫는 줄이 아닌 판정에만 `바꾸는 줄`을, 부탁 · 약속의 닫는 줄에만 `옮긴 줄`을 받는다. 다른 줄에 있으면 깨진 줄(None)이다
- 잇기 계산 함수를 「읽기」 절에 둔다. `find`(다음 step)도 쓴다
  - `trail(number, links) -> list`: `links`(옛 번호 → 다음 번호)를 따라 거친 번호 목록. 한 번 지난 번호에서 멈춘다(R-6)
  - `replaced(rows) -> dict`: 옛 판정 번호 → 바꾼 판정 번호
  - `moved(rows) -> dict`: 옮긴 번호 → 받은 번호
  - `carried(rows) -> dict`: 받은 번호 → 거쳐 온 줄까지 든 딸린 번호 목록(번호순)
- `add`에 `--replaces <번호>`(int). 거절은 모두 `Stop`(종료 2)이고 확인은 잠금 안에서 한다
  - 판정이 아닌 종류에 붙임: `--replaces는 판정에만 씀`
  - 없는 번호: 지금 `close`와 같은 `#N 줄이 없음` 꼴
  - 판정이 아니거나 닫는 줄: `#N은 판정이 아니라 바꾸지 않음`
  - 이미 바뀐 판정: `#N은 이미 바뀜. 지금 판정은 #M`(M은 마지막 판정)
- `close`에 `--into <번호>`(int). 글은 있어도 된다. 성공 출력은 `#20 부탁 옮김 → #35 (#50)`이다
  - `--dropped`와 같이 주면 종료 2. 옮기는 줄이 부탁 · 약속이 아니면 종료 2
  - 받는 줄이 없으면 `#N 줄이 없음` 꼴, 자기 자신이면 `자기 자신으로 옮기지 않음`, 닫는 줄 · 제목 줄이거나 부탁 · 약속 · 트랙이 아니면 `부탁 · 약속 · 트랙으로만 옮김`이 든 글, 닫혔으면 `#N은 이미 닫힘`이 든 글. 닫힌 줄이 옮겨진 것이면 뒤에 ` (#M으로 옮겨짐)`을 붙인다(M은 마지막 줄)
  - 옮기는 약속에 날짜가 있고 받는 줄의 날짜가 다르거나 없으면 `날짜 <날짜>는 #N에 없음` 한 줄을 stdout에 낸다
- 부탁 · 약속을 글도 `--into`도 없이 닫으면 종료 2: `부탁은 글 없이 닫지 않음: close 20 "<어떻게 끝났나>" 또는 close 20 --into <옮길 번호>`. 막힘은 지금 그대로다
- 딸린 줄이 있는 줄을 닫으면 stdout에 `딸린 줄 N: 안 끝난 것이 있으면 다시 적는다`와 줄마다 `- #번호 글`을 낸다. `--into`면 머리가 `딸린 줄 N: #M으로 같이 옮겨 감`이다. `done`은 볼트에 쓰기 전에 낸다. 볼트에 못 써서 종료 1이 나도 알림은 보여야 한다. `done --check`도 낸다
- `ended_asks`는 `옮긴 줄`이 있는 닫는 줄을 뺀다(R-5). `moved_asks`를 더해 `build_state`의 새 칸 「옮긴 것」에 싣는다. 칸의 꼴 · 싣는 기간 · 줄의 칸은 ARCHITECTURE 「`state`」를 따른다
- 「남은 부탁」 · 「날짜 지남」 · 「다음 약속」 · 「도는 트랙」의 줄에 딸린 줄이 있으면 `딸린 줄`(수)을 싣고, 글 끝에 ` · 딸린 줄 N`을 붙인다. 없으면 칸도 글도 없다(R-3)
- 「놓친 것」의 첫 줄 바로 아래에 `또 난 실수 중 고칠 것이 빈 것 N: M-4 · M-7`을 낸다. 가르는 일은 `build_state`가 하고, 「놓친 것」의 줄에 `고칠 것 빈 또 난 실수`(ID 목록)로 싣는다. 0개면 글에 줄이 없다. ID는 자르지 않는다
- 파일 머리 주석(칸 · 깨진 줄 · Usage · state 설명)을 바뀐 대로 고친다
- `tdd: false` 사유: 이 레포는 테스트 파일을 두지 않는다(ADR-072). 검증 세션이 장면을 먼저 커밋하고 그 장면으로 확인한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 id가 `ldg-`로 시작하고 `ldg-find-`가 아닌 장면이 모두 통과한다(검증 세션이 돌린다)

## 검증 절차

1. 구현 세션은 `python3 -m py_compile`과 임시 지휘 자리에서 명령을 손으로 불러 보는 것까지 한다. 장면 모음과 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `phases/ledger-links/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 검증 세션에 알리고 멈춘다.
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 고치지 않는다.
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다. 손으로 부를 때는 임시 폴더에 지어낸 장부를 만들고 `CLAUDE_CONDUCTOR_CONFIG`로 그 자리를 가리킨다. 플러그인 스킬 문서는 읽어도 된다.
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다.
