# Step 2: ledger-done-folder

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-17 · AC-18
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-9 · 「코드 지도」의 `skills/conductor/scripts/track_ledger.py` · `skills/conductor/references/ledger.md` · 「상세 설계」의 「옮겨진 할 일 노트」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py: `note_file` · `todo_path` · `vault_missing` · `vault_plan` · `log_line` · `write_vault` · `build_state`
- plugins/claude-harness/skills/conductor/references/ledger.md: 「볼트에 덜 적음」

## 의도

- 채우는 수용 조건: AC-17 · AC-18 — 끝난 할 일 노트가 하위 폴더로 옮겨져도 장부 스크립트가 찾는다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- `plugins/claude-harness/skills/conductor/scripts/track_ledger.py`
  - `note_file(rel)`: `<세컨드브레인>/<rel>.md`가 파일이 아니면 `<rel의 폴더>/done/<rel의 이름>.md`를 본다. 세컨드브레인 밖 검사(`resolve()`한 경로의 부모에 세컨드브레인이 있어야 한다)는 찾은 파일에도 한다. 둘 다 없으면 지금처럼 `Stop(「할 일 노트가 없음: …」)`
  - 찾은 자리의 세컨드브레인 기준 상대 경로(`.md` 없이)를 부르는 쪽이 알 수 있게 한다. 돌려주는 꼴은 구현이 정하되, 부르는 곳(`todo_path` · `vault_missing` · `vault_plan` · `build_state`)을 모두 맞춘다
  - `vault_plan`의 링크 검사(`is_symlink()`)는 찾은 자리의 파일에 한다. 링크면 쓰지 않고 멈춘다(R-9)
  - `log_line`의 `[[경로|이름]]`은 찾은 자리의 경로를 쓴다. 장부의 「할 일 노트」 칸과 `write_vault`가 돌려주는 바뀐 파일 목록도 찾은 자리로 쓴다(지휘가 그 경로로 커밋한다)
  - 장부 파일(`ledger.jsonl`)의 있는 줄은 고치지 않는다. `add 트랙 --todo`가 적는 값은 받은 그대로다
  - 하위 폴더 이름 `done`은 파일 위에 상수로 둔다. 다른 폴더는 찾지 않는다
- `plugins/claude-harness/skills/conductor/references/ledger.md` 「볼트에 덜 적음」의 둘째 문단을 새 동작에 맞춘다
  - 지금: 「할 일 노트가 옮겨졌거나 이름이 바뀌었으면 다시 불러도 적지 못한다. 노트를 장부에 적힌 자리로 되돌리고 다시 부르거나, …」
  - 새 글자: 「할 일 노트가 같은 폴더의 `done` 하위 폴더로 옮겨졌으면 거기서 찾는다. 다른 곳으로 옮겨졌거나 이름이 바뀌었으면 다시 불러도 적지 못한다. 노트를 장부에 적힌 자리로 되돌리고 다시 부르거나, 할 일 상태를 고치고 log에 끝 줄을 손으로 적는다. 끝 줄에 「트랙 `<이름>` 끝」과 PR 번호가 있으면 덜 적음에서 빠진다.」
- 실제 세컨드브레인의 경로 · 노트 이름을 코드 · 주석 · 장면에 쓰지 않는다. 장면은 임시 폴더로 만든다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 임시 준비: 임시 지휘 자리와 임시 세컨드브레인(`tasks/demo-note.md`: 머리에 `status` · `updated` · `project: "[[hub/x|x]]"`, 그리고 log 파일)을 만들고 지휘 설정을 가리키는 환경을 준다. 설정을 바꿔 끼우는 법은 `plugins/claude-harness/hooks/lib/conductor.py`의 머리 주석을 따른다. `gh`는 `CLAUDE_CONDUCTOR_GH`로 가짜를 끼운다
- 장면 AC-17: `add 트랙 … --todo tasks/demo-note`로 적은 뒤 노트를 `tasks/done/demo-note.md`로 옮긴다. `state --json`의 그 트랙 「할 일」 칸이 `ok`이고 상태가 있다. `done <트랙> --result x --without pr --without inbox`가 종료 0이고, log의 새 줄 링크가 `[[tasks/done/demo-note|demo-note]]`이며, 옮겨진 노트의 status가 바뀌었다
- 장면 AC-18: 노트를 두 자리 모두에서 없애면 `done`이 종료 1이고 stderr에 「할 일 노트가 없음」이 있다. 장부에 닫는 줄이 안 붙는다
- 장면 R-9 ①: `tasks/done/demo-note.md`가 링크면 `done`이 쓰지 않고 멈춘다
- 장면 R-9 ②: `tasks/done`이 세컨드브레인 밖 폴더를 가리키는 링크면 멈춘다(「세컨드브레인 밖」)
- 장면: 노트가 원래 자리에 있으면 앞과 같은 출력이다(log 링크가 `[[tasks/demo-note|demo-note]]`)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-seat/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
