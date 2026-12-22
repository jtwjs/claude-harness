# Step 4: prompt-kind-and-signal

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-14 · AC-15
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-7 · 「코드 지도」의 `hooks/lib/prompt_kind.py` · `hooks/hypothesis-gate.sh` · `hooks/hooks.json` · 「상세 설계」의 「신호 기록」 · 「규칙 기록」의 `at: "신호"` 줄
- docs/plans/hnw-2026-12-22/ADR.md: 「ADR-090 D2 거절 줄에 남기는 상세」
- docs/hook-authoring.md: 기준 7줄과 「머리 주석 틀」 — 첫 파일을 쓰기 전에 읽는다
- plugins/claude-harness/hooks/hypothesis-gate.sh (안에 든 파이썬을 옮긴다)
- plugins/claude-harness/hooks/lib/rule_log.py (고칠 파일)
- plugins/claude-harness/hooks/hooks.json (자기 줄만 더한다)

## 의도

- 채우는 수용 조건: AC-14 · AC-15 — 사람이 친 되풀이 낱말이 원문 없이 기록에 쌓인다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/prompt_kind.py`
  - `hypothesis-gate.sh` 안의 `python3 -c '…'` 판별 글을 그대로 옮긴다. 정규식과 판정 차례를 바꾸지 않는다
  - 함수 `kind(prompt) -> int`: 0 거름 · 3 질문함 답(머리 줄 없음) · 4 질문함 답(머리 줄 있음) · 1 사람
  - CLI: 표준 입력으로 훅 입력 JSON을 받아 그 값으로 끝난다. JSON이 아니거나 `prompt`가 글자가 아니면 1
  - 머리 주석은 `hypothesis-gate.sh`에 있던 판별 설명(무엇을 거르고 무엇을 안 거르나)을 옮겨 쓴다
- `plugins/claude-harness/hooks/hypothesis-gate.sh`
  - 안에 든 `python3 -c '…'`를 `python3 "$HERE/lib/prompt_kind.py"` 호출로 바꾼다. `_kind`를 쓰는 아래 줄들과 지시문(`printf`)은 이 step에서 바꾸지 않는다
  - 옮긴 판별 설명 주석은 지우고 「판별은 lib/prompt_kind.py」 한 줄을 둔다
- `plugins/claude-harness/hooks/lib/rule_log.py`
  - 명령 `signal`을 더한다. 훅 입력의 `prompt`를 `prompt_kind.kind`로 가른다. 0이면 끝난다
  - 낱말 목록은 파일 위에 상수로 둔다: 매번 · 또 · 자꾸 · 계속 · 몇 번째 · 아까도. 낱말의 앞이나 뒤 글자가 한글 · 영문 · 숫자면 잡지 않는다. 여럿이 잡히면 목록에서 앞선 낱말 하나만 쓴다
  - 쓰는 줄의 칸은 `t` · `repo` · `session` · `at`(값 `신호`) · `signal`뿐이다. `commit` · `dirty` · `source`는 쓰지 않고 git 상태(`status`)도 읽지 않는다. 레포 이름을 얻는 git 호출 하나는 `DENY_GIT_BUDGET` 안에서 한다
  - `.claude/harness.json`이 없는 레포에서도 쓴다. 표준 출력은 늘 비어 있다. 어떤 경우에도 종료 0
- `plugins/claude-harness/hooks/hooks.json`: `UserPromptSubmit`의 훅 목록에 `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/lib/rule_log.py" signal`(timeout 10) 한 항목을 더한다. 다른 줄은 건드리지 않는다
- CRITICAL(R-1): 프롬프트 글은 어디에도 쓰지 않는다
- 가린 샘플(훅 입력): `{"session_id":"s-0002","cwd":"/tmp/demo","hook_event_name":"UserPromptSubmit","prompt":"이거 매번 틀리네"}`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 장면 AC-14: 가린 샘플을 `CLAUDE_HARNESS_HOOK_LOG=$TMP/hook.tsv python3 plugins/claude-harness/hooks/lib/rule_log.py signal`에 넣으면 `$TMP/rule-log/`의 달 파일에 `"at": "신호"` · `"signal": "매번"` 줄이 하나 있다. 그 줄에 `틀리네`가 없고, 키는 `t` · `repo` · `session` · `at` · `signal` 다섯뿐이다. 표준 출력은 비어 있다
- 장면 AC-15: `prompt`가 `A 또는 B`면 줄이 늘지 않는다. `또 틀렸네`면 `"signal": "또"` 줄이 는다
- 장면: `prompt`가 `<task-notification>매번</task-notification>`만이면 줄이 늘지 않는다
- 장면(옮기기 전후 같음): 아래 여섯 프롬프트를 `prompt_kind.py`에 넣은 종료 코드가 옮기기 전 `hypothesis-gate.sh`의 판별과 같다 — 사람 글(1) · `Plannotator Inbox: 제목 (abc)`(3) · `The plannotator plugin sent a message:` + 줄바꿈 + 그 꼴(4) · `[seat] wake x`(0) · `[Cross-session idle notice] x`(0) · `<cross-session-message from="a">x</cross-session-message>`만(0)
- `python3 -c 'import json;json.load(open("plugins/claude-harness/hooks/hooks.json"))'` 통과. `git diff --numstat -- plugins/claude-harness/hooks/hooks.json`의 지운 줄(둘째 열)이 닫는 괄호 줄 말고는 없다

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
