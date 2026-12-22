# Step 3: stop-gate

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9 · AC-10 · AC-11 · AC-20 · AC-21
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-5 · R-6 · 「코드 지도」의 `hooks/stop-gate.sh` · `hooks/lib/stop_gate.py` · 「요청 하나 따라가기」 · 「상세 설계」의 「결과물 게이트」
- docs/plans/hnw-2026-12-22/ADR.md: 「ADR-090 D3 결과물 게이트가 막는 조건」
- docs/hook-authoring.md: 기준 7줄과 「머리 주석 틀」 — 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/skills/sdd/scripts/tests_pass.py: 앱 목록을 읽는 함수와 `branch_start`(같은 법으로 읽는다. 고치지 않는다. 플러그인 훅은 스킬 스크립트를 import 하지 않고 같은 규칙을 다시 쓴다)
- plugins/claude-harness/hooks/tdd-guard.sh (따를 꼴)
- plugins/claude-harness/hooks/hooks.json (자기 줄만)
- plugins/claude-harness/templates/.claude/harness.json (자기 키 줄만)
- phases/hnw-log/index.json: step 1 `summary`(Stop 입력의 `stop_hook_active`가 실제로 오는지 잰 결과)

## 의도

- 채우는 수용 조건: AC-9 · AC-10 · AC-11 · AC-20 · AC-21 — 켠 레포에서 타입 오류를 남긴 채 끝나는 것을 한 번 막는다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- 새 파일 `plugins/claude-harness/hooks/stop-gate.sh`(껍데기)와 `plugins/claude-harness/hooks/lib/stop_gate.py`(판정과 실행)
- 머리 주석은 틀 여덟 칸을 다 채운다. 규칙 이름은 `[stop-gate]`. 틀리는 방향은 덜 막기다
- 흐름은 ARCHITECTURE 「요청 하나 따라가기」와 「상세 설계」의 「결과물 게이트」 그대로다
  1. `cwd`의 git 최상위 `.claude/harness.json`의 `hooks.stopGate`가 `true`가 아니면 `skip:off`. 설정 파일이 없거나 못 읽으면 `skip:noconfig`
  2. 바뀐 파일: 브랜치 시작점(원격 기준 브랜치, 없으면 로컬 기준 브랜치와의 merge-base. 시작점이 HEAD면 없음으로 본다) 뒤 바뀐 파일과 커밋 안 한 파일. 하나도 없으면 `skip:clean`. git 명령은 `-c core.quotePath=false … --no-renames --name-only -z`로 받는다
  3. `verify.typecheck`를 돌린다. 단일 앱 꼴은 레포 최상위에서, 앱별 꼴은 앱마다 그 폴더에서. 명령이 비었으면 그 앱은 건너뛴다. 검사 하나에 120초. 넘기면 `warn:timeout`으로 지나간다
  4. 타입 검사가 실패했고 입력의 `stop_hook_active`가 참이 아니면 막는다: 표준 출력에 `{"decision":"block","reason":"[stop-gate] …"}`. 참이면 막지 않고 `{"systemMessage":"[stop-gate] …"}` 한 줄(`warn:typecheck-again`)
  5. 타입 검사가 통과했으면 `verify."$step".test`를 돌린다. 조건: 그 명령이 있다 · 브랜치 시작점을 찾았다 · 구현 세션이 아니다. `{since}`에 시작점을 넣는다. 실패하면 막지 않고 `systemMessage` 한 줄(`warn:test`)
- 구현 세션 판별: 훅 입력 `transcript_path`의 첫 사람 프롬프트(첫 user 글)에 `세션 역할: 구현`이 있으면 구현 세션이다. 대화 기록을 못 읽어도 구현 세션으로 본다(테스트를 돌리지 않는다)
- CRITICAL(R-6): 테스트 실패로는 막지 않는다. 구현 세션에서는 테스트 명령을 실행하지 않는다
- 막는 글: 막힌 것(실패한 명령과 출력의 끝 20줄) · 대신 할 일(오류를 고치고 끝낸다) · 여전히 되는 것(한 번 더 끝내면 막지 않고 알린다)
- 껍데기: `hook_log_on_exit stop-gate`. 결과와 상세는 `skip`(`off` · `clean` · `noconfig`) · `pass` · `blocked`(`typecheck`) · `warn`(`typecheck-again` · `test` · `timeout`). 막을 때 `HOOK_INPUT`에 입력을 둔다
- 문제가 생기면 지나간다(R-4). 상수(120초 · 끝 20줄)는 파일 위에 둔다. 검사 명령은 설정에 적힌 글자를 셸로 돌린다(다른 `verify` 실행과 같다)
- `plugins/claude-harness/hooks/hooks.json`: `Stop` 이벤트에 항목 하나를 더한다(timeout 300)
- `plugins/claude-harness/templates/.claude/harness.json`: step 2가 더한 `hooks` 키에 `"stopGate": false`를 더하고 `$comment`에 한 문장을 더한다(참이면 차례가 끝날 때 `verify.typecheck`를 돌려 오류면 한 번 막고, 바뀐 부분 테스트의 실패는 알린다)
- 가린 샘플(훅 입력): `{"session_id":"s-0005","cwd":"<임시 레포>","hook_event_name":"Stop","stop_hook_active":false,"transcript_path":"<임시 기록>"}`
- `stop_hook_active`가 실제로 오지 않는다고 잰 경우(phase hnw-log step 1의 `summary`)에는 이 step을 시작하지 않고 검증 세션에 알린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 임시 레포 준비: 커밋 하나가 있는 기준 브랜치와 작업 브랜치. `.claude/harness.json`에 `{"git":{"baseBranch":"main"},"verify":{"typecheck":"sh check.sh","$step":{"test":"sh t.sh {since}"}},"hooks":{"stopGate":true}}`. 작업 브랜치에서 파일 하나를 바꾼다. `check.sh` · `t.sh`의 종료 코드를 장면마다 바꾼다
- 장면 AC-9: `check.sh`가 종료 1이고 `oops`를 찍으면, 가린 샘플을 넣은 `bash plugins/claude-harness/hooks/stop-gate.sh`의 표준 출력이 `decision`이 `block`인 JSON이고 `reason`이 `[stop-gate]`로 시작하며 `oops`가 있다. 임시 훅 기록에 `blocked` · `typecheck` 줄이 있다
- 장면 AC-10: 설정에서 `hooks`를 빼면 출력이 비고 훅 기록 결과가 `skip`이다
- 장면 AC-11: 같은 실패에 `stop_hook_active`가 `true`면 `decision`이 없고 `systemMessage`가 있다. 훅 기록이 `warn` · `typecheck-again`이다
- 장면 AC-20: `check.sh`가 0, `t.sh`가 1이면 `decision`이 없고 `systemMessage`에 테스트가 실패했다는 글이 있다. `t.sh`가 받은 인자가 브랜치 시작점 sha다
- 장면 AC-21: 대화 기록의 첫 user 글이 `…를 읽고 세션 역할: 구현으로 실행`이면 `t.sh`가 실행되지 않는다(`t.sh`가 남기는 표시 파일이 없다). `transcript_path`가 없는 파일이어도 같다
- 장면: 작업 브랜치에 바뀐 파일이 없으면 `check.sh`가 실행되지 않고 결과가 `skip` · `clean`이다
- 장면: `check.sh`가 `sleep 200`이면(상수를 임시로 줄이지 않고) 120초쯤 뒤 종료 0이고 결과가 `warn` · `timeout`이다. 걸린 시간을 적는다
- 장면: 앱별 꼴(`"verify":{"web":{"typecheck":"sh check.sh"}}`)이면 `web` 폴더에서 `check.sh`가 돈다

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
