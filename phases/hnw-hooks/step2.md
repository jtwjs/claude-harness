# Step 2: whole-read

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · AC-13
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-5 · 「코드 지도」의 `hooks/whole-read.sh` · `hooks/lib/whole_read.py` · `templates/.claude/harness.json` · 「상세 설계」의 「통째 읽기」
- docs/hook-authoring.md: 기준 7줄과 「머리 주석 틀」 — 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/tdd-guard.sh (따를 꼴: 껍데기가 기록하고 판정은 파이썬)
- plugins/claude-harness/hooks/lib/hook-log.sh: `hook_log_on_exit`
- plugins/claude-harness/hooks/hooks.json (자기 줄만)
- plugins/claude-harness/templates/.claude/harness.json (자기 키 줄만)

## 의도

- 채우는 수용 조건: AC-12 · AC-13 — 정해 둔 폴더의 프롬프트 파일을 잘라 읽지 못한다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- 새 파일 `plugins/claude-harness/hooks/whole-read.sh`(껍데기)와 `plugins/claude-harness/hooks/lib/whole_read.py`(판정)
- 머리 주석은 `docs/hook-authoring.md`의 틀 여덟 칸을 다 채운다. 규칙 이름은 `[whole-read]`. 틀리는 방향은 덜 막기다
- 판정(`whole_read.py`): 훅 입력 JSON을 받는다. 아래를 모두 채울 때만 막는다
  - `tool_name`이 `Read`이고 `tool_input`에 `limit`이 있거나 `offset`이 1보다 크다
  - `cwd`의 git 최상위에 `.claude/harness.json`이 있고 `hooks.wholeRead`가 글자 목록이다
  - `file_path`가 그 git 최상위 안이고(실제 경로로 본다), 레포 기준 경로가 목록의 패턴 하나에 맞는다(`**`는 깊이를 가리지 않는다)
  - 파일이 있고 100KB 이하다
  - 정한 범위가 파일 전체를 덮지 않는다(`offset`이 1 이하이고 `limit`이 줄 수 이상이면 덮는다)
- 막을 때: 종료 2와 stderr. 글은 `[whole-read]`로 시작하고 막힌 것(레포 기준 경로와 받은 `offset` · `limit`) · 대신 할 일(`offset` · `limit` 없이 다시 읽는다) · 여전히 되는 것(패턴 밖 파일 · 100KB를 넘는 파일)을 쓴다
- 껍데기: `hook_log_on_exit whole-read`. 결과 낱말은 `pass` · `blocked`(상세 `partial`) · `skip`(상세 `off`). 막을 때 `HOOK_INPUT`에 입력을 둔다(거절 줄이 남는다)
- 문제가 생기면 지나간다(R-4): python3 없음 · 설정이 JSON이 아님 · 키의 꼴이 다름 · 예외. 상수(100KB)는 파일 위에 둔다
- `plugins/claude-harness/hooks/hooks.json`: `PreToolUse`에 matcher `Read` 항목 하나를 더한다
- `plugins/claude-harness/templates/.claude/harness.json`: 끝에 `hooks` 키를 더한다. `$comment`에 `wholeRead`를 한 문장으로 설명한다(레포 기준 패턴 목록. 이 안의 100KB 이하 파일은 줄 수를 정해 읽지 못한다. 비었거나 없으면 훅이 지나간다). 값은 `"wholeRead": []`. 다른 키의 줄은 건드리지 않는다
- 가린 샘플(훅 입력): `{"session_id":"s-0004","cwd":"<임시 레포>","hook_event_name":"PreToolUse","tool_name":"Read","tool_use_id":"toolu_demo02","tool_input":{"file_path":"<임시 레포>/prompts/a.md","limit":50}}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 장면 AC-12: 임시 레포에 `.claude/harness.json`(`{"hooks":{"wholeRead":["prompts/**"]}}`)과 200줄짜리 `prompts/a.md`를 두고 가린 샘플을 `bash plugins/claude-harness/hooks/whole-read.sh`에 넣는다(`CLAUDE_HARNESS_HOOK_LOG=$TMP/hook.tsv`). 종료 코드 2, stderr가 `[whole-read]`로 시작하고 `prompts/a.md` · `limit`이 있다. 임시 훅 기록에 `blocked` 줄, 옆 `rule-log`에 거절 줄이 있다
- 장면 AC-13: `file_path`가 `<임시 레포>/src/a.md`면 종료 0이고 stderr가 빈다
- 장면: `limit`이 300(파일은 200줄)이면 종료 0. `limit` · `offset`이 없으면 종료 0
- 장면: `prompts/big.md`가 100KB를 넘으면 `limit`이 있어도 종료 0
- 장면(R-5): 설정에 `hooks` 키가 없으면 종료 0이고 훅 기록 결과가 `skip`이다
- 장면(R-4): 설정 파일이 깨진 JSON이면 종료 0
- 장면: `prompts/link.md`가 레포 밖 파일을 가리키는 링크면 종료 0(레포 밖은 보지 않는다)
- `python3 -c 'import json;json.load(open("plugins/claude-harness/templates/.claude/harness.json"))'` 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
