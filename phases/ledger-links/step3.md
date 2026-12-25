# Step 3: ledger-docs

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/PRD.md: 「무엇을」 · 「키워드」 · 「상황별 동작」 · 「수용 조건」의 AC-8
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ARCHITECTURE.md: 「상세 설계」의 「글」 「명령」 「`state`」
- docs/plans/plugin-tmp-cdt-ledger-2026-12-25/ADR.md: 「바뀜과 옮김을 적는 자리」
- plugins/claude-harness/docs/principles/write-for-agents.md
- plugins/claude-harness/skills/conductor/references/ledger.md · plugins/claude-harness/skills/conductor/references/misses.md: 통째로
## 의도

- 채우는 수용 조건: AC-8. 지휘가 새 명령을 언제 부르는지, 무엇을 적지 않는지 글만 읽고 안다

## 작업

바꿀 파일은 `plugins/claude-harness/skills/conductor/references/ledger.md`와 `plugins/claude-harness/skills/conductor/references/misses.md`다. 아래 새 글자를 줄째로 쓴다.

`ledger.md`

1. 머리 목록의 「할 일 상태 · PR 상태 …」 줄 끝에 덧붙인다: ` 설계서 · 계획의 승인과 PR 보고를 받은 일도 적지 않는다. 주인은 질문함 · 설계서 · PR이다. 판정에는 그 어디에도 안 남는 결정만 적는다`
2. 표의 「나중에 잴 것이 생겼다」 칸 끝에 덧붙인다: `. 글에 결과가 어떻게 나오면 무엇을 바꿀지 쓴다. 바꿀 것이 없으면 적지 않는다`
3. 표의 `add 판정` 줄(「설계 밖의 작은 결정」) 바로 아래에 세 줄을 넣는다
   - `| 옛 판정을 근거로 쓰거나 고치려 한다 | 먼저 `find <번호>`나 `find <낱말>`로 본다. 「바뀜」이 있으면 「지금 판정」을 쓴다. 번호 앞에 `#`을 붙이지 않는다. 셸이 뒤를 주석으로 읽는다 |`
   - `| 앞 판정을 고친다 | `add 판정 "<새 결정>" --replaces <번호>` |`
   - `| 설계서나 ADR이 앞 판정을 뒤집었다 | `add 판정 "<문서의 자리>" --replaces <번호>`. 결정의 글은 옮기지 않는다 |`
4. 표의 「막힘이 풀렸다 · 부탁이 끝났거나 …」 줄을 바꾼다
   - 지금: ``close <번호>``
   - 새: ``close <번호> "<어떻게 끝났나>"`. 부탁 · 약속은 글이 없으면 닫히지 않는다(종료 2)`
5. 그 줄 바로 아래에 넣는다: `| 부탁 · 약속을 다른 줄에 합친다 | `close <번호> --into <받는 번호>`. 받는 줄은 열린 부탁 · 약속 · 트랙이다. 판정이 나서 끝난 부탁은 옮긴 것이 아니라 끝난 것이니 글을 써서 닫는다 |`
6. 「닫힌 부탁 · 약속은 닫힌 지 7일 동안 …」 목록 줄 아래에 두 줄을 넣는다
   - `- 옮긴 부탁 · 약속은 「끝난 것」에 없다. `state --json`의 「옮긴 것」 칸에 받은 줄이 열려 있는 동안과 옮긴 지 7일까지 있고, 받은 줄 끝에 「딸린 줄 N」이 보인다`
   - `- 줄을 닫을 때 「딸린 줄」이 나오면 하나씩 본다. 안 끝난 것은 `add`로 다시 적는다. 안 적으면 부탁받은 일이 표시 없이 사라진다`
7. 「`done`이 멈출 때」 절 앞에 `## 번호를 잘못 이었을 때` 절을 넣는다. 취소하는 명령은 없다는 것과 차례를 적는다. 예: 13을 바꾸려다 12를 바꾼 30을 적었다
   1. `add 판정 "<12의 글>" --replaces 30`. 12의 지금 판정이 다시 맞는 글이 된다
   2. `add 판정 "<30의 글>" --replaces 13`. 13의 지금 판정이 새 결정이 된다
   3. 부탁을 잘못 옮겼으면 `add 부탁`으로 다시 적고 맞는 줄로 `--into`를 부른다. 그대로 열어 둘 일이면 다시 적기만 한다
8. 「트랙 이름 없는 열린 부탁」 문장의 `끝난 것은 `close`로 닫는다`를 `끝난 것은 글을 붙여 `close`로 닫는다`로 바꾼다

`misses.md`

1. 원장 열 표의 「고칠 것」 줄: 지금 `아직 할 일. 없으면 비운다` → 새 `아직 할 일. 없으면 비운다. 또 난 실수는 비우지 않는다. 막을 프로그램의 자리나 `프로그램으로 못 막음: <이유>`를 적는다`
2. 「언제 무엇을 고치나」의 「있는 원인의 실수가 또 났다」 줄 끝에 덧붙인다: `. 「또 난 실수」가 됐는데 「고칠 것」이 비었으면 위 열 표대로 채운다. `state`가 빈 것의 수와 ID를 보인다`
3. 「파일의 꼴」의 예시를 읽은 결과를 적은 문단은, 예시 M-4의 「고칠 것」이 차 있으므로 그대로 둔다. 새 줄이 안 나오는 것이 맞다
4. 「부탁으로 올리기」 마지막 줄의 ``close <번호>`로 닫는다` → ``close <번호> "<만든 장치>"`로 닫는다`

- 머리의 「없음을 적지 않는다」는 🔴 줄은 그대로 둔다. `프로그램으로 못 막음:`은 이유가 있는 글이라 부딪히지 않는다
- `tdd: false` 사유: 이 레포는 테스트 파일을 두지 않는다(ADR-072). 검증 세션이 장면을 먼저 커밋하고 그 장면으로 확인한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -nE 'close <번호>`' plugins/claude-harness/skills/conductor/references/ledger.md plugins/claude-harness/skills/conductor/references/misses.md` 가 0줄이다(글도 `--into`도 없는 닫기)
- `grep -c -- '--replaces' plugins/claude-harness/skills/conductor/references/ledger.md` 가 1 이상, `grep -c '프로그램으로 못 막음' plugins/claude-harness/skills/conductor/references/misses.md` 가 1 이상

## 검증 절차

1. 구현 세션은 `python3 -m py_compile`과 임시 지휘 자리에서 명령을 손으로 불러 보는 것까지 한다. 장면 모음과 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `phases/ledger-links/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지. 장면이 틀렸다고 보면 고치지 않고 검증 세션에 알리고 멈춘다.
- 쌓기만 하는 기록(`docs/plans/` · `phases/`)은 고치지 않는다.
- `~/.claude` 아래와 실제 지휘 자리의 장부를 읽지 않는다. 손으로 부를 때는 임시 폴더에 지어낸 장부를 만들고 `CLAUDE_CONDUCTOR_CONFIG`로 그 자리를 가리킨다. 플러그인 스킬 문서는 읽어도 된다.
- 이 레포는 공개돼 있다. 사람 이름 · 실제 경로 · 실제 장부의 글을 쓰지 않는다.
