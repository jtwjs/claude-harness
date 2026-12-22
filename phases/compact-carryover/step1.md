# Step 1: pre-compact-hook

`tdd: false` — 이 레포에는 테스트가 없다(ADR-072(훅 · 규칙 재설계 전까지 테스트를 두지 않는다)). 수용 조건은 실행 출력으로 본다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-carryover-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1, AC-2
- docs/plans/pmt-carryover-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1, R-2, R-7 · 「코드 지도」의 `hooks/pre-compact.sh`, `hooks/hooks.json` · 「상세 설계」의 「압축 직전 훅」 · 「훅 등록」
- docs/hook-authoring.md (통째로. 「기준 7줄」과 「머리 주석 틀」을 따른다) — 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/whole-read.sh (따를 패턴: 머리 주석 · `lib/hook-log.sh` 부르는 법 · `hook_log_on_exit`)
- plugins/claude-harness/hooks/lib/hook-log.sh (기록 한 줄의 칸)
- plugins/claude-harness/hooks/hooks.json (등록 꼴)

## 의도

- 채우는 수용 조건: AC-1, AC-2 — 압축 직전에 남길 것 한 단락을 요약 지시로 넘긴다

## 작업

- 새 파일 `plugins/claude-harness/hooks/pre-compact.sh`(실행 권한을 준다)
  - 머리 주석은 훅 작성 기준의 틀을 따른다. 배경: 압축 뒤 세션이 단계 밖의 안 한 일을 잃는다. 틀리는 방향: 못 읽어도 같은 글을 낸다
  - 표준 입력을 읽는다. 입력의 `trigger` 값이 `manual`이나 `auto`면 기록의 상세 칸에 그 값을 쓴다. 그 밖의 값 · 못 읽음 · python3 없음이면 상세는 빈 값이다. `trigger` 값을 그대로 기록에 넣지 않는다(둘 중 하나일 때만)
  - 표준 출력으로 아래 한 줄을 글자 그대로 낸다

    `요약에 다음을 남긴다: 안 한 일 · 기다리는 답 · 미룬 측정과 그 까닭, 합의한 문서의 자리.`

  - 기록: `lib/hook-log.sh`의 `hook_log_on_exit pre-compact`. 결과는 `pass`
  - 어느 길로 끝나도 종료 0이다(R-1). 압축을 막는 종료 2 · `decision` 출력을 쓰지 않는다
  - 대화 내용 · 파일 내용 · 경로를 출력에 넣지 않는다(R-2)
- `plugins/claude-harness/hooks/hooks.json`에 `PreCompact` 키를 더한다. 거름(`matcher`)은 두지 않는다. 명령은 `bash "${CLAUDE_PLUGIN_ROOT}/hooks/pre-compact.sh"`, `timeout`은 10이다. 다른 키는 건드리지 않는다
- 가린 샘플(훅 입력):

  `{"session_id":"s-0001","transcript_path":"/tmp/x/t.jsonl","cwd":"/tmp/x/repo","hook_event_name":"PreCompact","trigger":"manual","custom_instructions":""}`

  자동 압축은 `"trigger":"auto"`다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`.claude/harness.json`의 `verify.test`)
- AC-1: 위 샘플을 `CLAUDE_HARNESS_HOOK_LOG=<임시 파일>`과 함께 `bash plugins/claude-harness/hooks/pre-compact.sh`에 넣으면 종료 0이고, 표준 출력에 「안 한 일」 · 「기다리는 답」 · 「미룬 측정」이 있고, 출력의 글자 수가 500 아래다
- AC-2: `"trigger":"auto"` 샘플의 표준 출력이 AC-1의 출력과 글자가 같다
- 빈 입력 · JSON이 아닌 입력에도 종료 0이고 같은 글이 나온다(R-7)
- 임시 기록 파일에 훅 이름 `pre-compact`가 든 줄이 입력마다 한 줄 는다
- `python3 -c 'import json;d=json.load(open("plugins/claude-harness/hooks/hooks.json"));print(len(d["hooks"]["PreCompact"]))'`가 1을 낸다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/pmt-carryover-2026-12-23/ARCHITECTURE.md`의 경계 규칙, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/compact-carryover/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
