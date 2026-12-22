# Step 3: rule-log-dir-and-deny-detail

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-4
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-7 · R-8 · 「코드 지도」의 `hooks/lib/rule_log.py` · 「상세 설계」의 「규칙 기록」
- docs/plans/hnw-2026-12-22/ADR.md: 「ADR-090 D2 거절 줄에 남기는 상세」
- docs/hook-authoring.md: 기준 7줄과 「머리 주석 틀」 — 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/lib/rule_log.py (고칠 파일)
- plugins/claude-harness/hooks/lib/identifier_check.py: `mask_quotes` · `segments` · `strip_prefix`(불러 쓴다. 고치지 않는다)
- plugins/claude-harness/hooks/lib/hook-log.sh: `hook_log_deny`(부르는 쪽. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 — 시험 줄이 진짜 기록에 안 섞이고, 거절 줄에 원문 없이 상세가 남는다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`만 고친다
- 기록 폴더를 정하는 함수 하나를 둔다. 차례: `CLAUDE_HARNESS_RULE_LOG`가 있으면 그 폴더 → 없고 `CLAUDE_HARNESS_HOOK_LOG`가 있으면 그 파일이 있는 폴더의 `rule-log` → 둘 다 없으면 `paths.rule_log_dir()`. `append`와 `after_compact`의 읽기가 둘 다 이 함수를 쓴다(R-8). `paths.py`는 고치지 않는다
- 거절 줄(`deny`)에 칸을 더한다. 꼴과 뽑는 법은 ARCHITECTURE 「상세 설계」의 「규칙 기록」 표와 그 아래 두 줄 그대로다
  - `tool` · `call`: 훅 입력의 `tool_name` · `tool_use_id`. 꼴이 안 맞으면 칸을 안 쓴다
  - `cmd`: `tool_name`이 Bash일 때만. 프로그램 이름, 그리고 정해 둔 프로그램이면 목록에 있는 하위 명령. 프로그램 목록과 프로그램마다의 하위 명령 목록은 파일 위에 상수로 모은다. 하위 명령 목록에는 그 프로그램의 실제 하위 명령 이름만 넣는다
  - `detail`: 훅이 넘긴 상세. 꼴이 맞을 때만
  - 훅 입력이 없으면(표준 입력이 비었거나 JSON이 아님) `tool` · `cmd` · `call`을 쓰지 않는다
- `rule` 칸을 만드는 지금 규칙과 있는 칸의 이름 · 값은 바꾸지 않는다(R-7)
- CRITICAL(R-1): 명령 글 · 까닭 글 · 걸린 글자는 어떤 칸에도 쓰지 않는다. 옵션의 값이 `cmd`에 들어가면 안 된다. 프로그램 이름 바로 다음 낱말이 목록에 없으면 프로그램 이름만 남긴다
- 거절 한 번에 git이 쓰는 시간 상한(`DENY_GIT_BUDGET`)은 그대로다. 새 칸을 뽑다 예외가 나도 거절 줄은 지금 칸으로 쓴다
- 머리 주석의 「오탐 방지」 · 「자리」 줄을 새 동작에 맞춘다
- 가린 샘플(훅 입력): `{"session_id":"s-0001","cwd":"/tmp/demo","hook_event_name":"PreToolUse","tool_name":"Bash","tool_use_id":"toolu_demo01","tool_input":{"command":"cd app && git push --force origin main"}}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 장면 AC-3: `TMP=$(mktemp -d)`에서 `printf '%s' '<가린 샘플>' | CLAUDE_HARNESS_HOOK_LOG=$TMP/hook.tsv python3 plugins/claude-harness/hooks/lib/rule_log.py deny probe-hook deny:demo` 뒤 `$TMP/rule-log/$(date +%Y-%m).jsonl`에 줄이 하나 있다. 진짜 규칙 기록 폴더의 줄 수는 부르기 전과 같다(검증 세션이 앞뒤로 센다)
- 장면 AC-4: 위 줄에 `"tool": "Bash"` · `"cmd": "git push"` · `"call": "toolu_demo01"`이 있다
- 장면 R-1 ①: 명령이 `npm --otp 123456 publish`면 `cmd`가 `npm`이다. `123456`이 줄에 없다
- 장면 R-1 ②: 명령이 `echo ghp_DEMOTOKEN0000`이면 `cmd`가 `echo`이고 `ghp_`가 줄에 없다
- 장면 R-1 ③: 명령이 `KEY=secretvalue curl -H x https://example.invalid`면 `cmd`가 `curl`이고 `secretvalue`가 줄에 없다
- 장면: 상세가 `hits=1`이면 `"detail": "hits=1"`이 있다. 상세가 `글자 abc`(빈칸 · 한글)면 `detail` 칸이 없다
- 장면: 표준 입력이 비면 줄은 쓰이고 `tool` · `cmd` · `call` 칸이 없다
- 장면 R-8: `CLAUDE_HARNESS_RULE_LOG=$TMP/r`도 같이 주면 줄이 `$TMP/r`에 쓰이고 `$TMP/rule-log`는 안 바뀐다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-log/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
