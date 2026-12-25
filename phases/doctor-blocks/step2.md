# Step 2: hook-log-session-column

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · R-6 · R-7 · 「상세 설계」의 「훅 기록의 세션 칸」
- docs/hook-authoring.md
- plugins/claude-harness/hooks/lib/hook-log.sh
- scripts/hook-usage.sh
- scripts/hook-scenes.py: `hook_input` · `last_log` · `run_scene`

## 의도

- 채우는 수용 조건: AC-8 — 막힘이 어느 작업에서 났는지 가르려면 기록 줄에 세션이 있어야 한다
- `tdd: false` — 이 레포에는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- `hook-log.sh`의 `hook_log`가 줄 끝에 일곱째 칸으로 세션 id를 쓴다. 앞 여섯 칸의 글자와 차례는 그대로다. 파일 머리의 「한 줄 = …」 설명도 고친다.
- 세션 id는 `HOOK_INPUT`의 앞 4,000자에서 `"session_id"` 칸의 값을 셸의 글자 맞추기로 뽑는다. macOS의 bash 3.2에서 돌아야 한다. `grep` · `sed` · `python3` · `$(...)`를 새로 부르지 않는다. 값에 영문 · 숫자 · `-` · `_`가 아닌 글자가 있거나 못 찾으면 빈 칸이다.
- 아래 훅은 입력을 받는 줄에서 `HOOK_INPUT`에도 담는다. 읽는 자리는 그대로 둔다. 읽고 버리던 훅은 꼴을 바꾸기 전에 macOS의 bash 3.2에서 프로세스 수를 잰다. 늘지 않는 꼴(예: `HOOK_INPUT=$(</dev/stdin)`)을 고른다. 그런 꼴이 없으면 고치지 않고 잰 값과 함께 검증 세션에 알린다.
  - 다른 변수에 담던 훅: `auto-format.sh` · `stop-gate.sh` · `whole-read.sh` · `hypothesis-gate.sh`
  - 읽고 버리던 훅: `cadence-reminder.sh` · `conductor-context.sh` · `prod-db-check.sh` · `weekly-readiness-check.sh`
- `hypothesis-gate.sh`는 프롬프트 글을 어디에도 남기지 않는다고 적혀 있다. 그 약속을 지킨다. `HOOK_INPUT`에는 세션 id를 뽑을 수 있는 만큼만 남기거나, `unset _in` 자리에서 `HOOK_INPUT`을 세션 칸만 든 짧은 글로 바꾼다.
- 입력을 읽지 않는 훅(`identifier-session.sh` · `identifier-pre-push.sh`)과, 입력을 읽기 전에 끝나는 길은 고치지 않는다. 세션 칸이 비는 것이 맞다.
- `hook_log_deny`는 막은 줄에서만 `HOOK_INPUT`을 쓴다. 그 동작을 바꾸지 않는다.
- `scripts/hook-usage.sh`는 고치지 않는다. 칸이 여섯인 줄과 일곱인 줄이 섞여도 숫자가 같은지는 검증 세션이 본다.
- `scripts/hook-scenes.py`에 기대 칸 `log_session`을 더한다. 기록 마지막 줄의 일곱째 칸을 견준다. 기대를 안 적은 장면은 지금처럼 돈다. 장면은 아래를 더한다.
  - 막은 줄(`block-dangerous-bash.sh`) · 지나간 줄(`block-dangerous-bash.sh`) · 읽고 버리던 훅 하나에서 `log_session`이 `s-0001`이다
  - 입력에 `session_id`가 없으면 빈 칸이다
  - 값에 허용하지 않는 글자가 있으면 빈 칸이다
  - 명령 글 안에 `"session_id"`라는 글자가 따로 있어도 진짜 칸의 값이 나온다. 진짜 칸이 앞에 있는 입력으로 만든다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 종료 0
- `bash scripts/hook-usage.sh`를 여섯 칸 줄과 일곱 칸 줄이 섞인 임시 기록으로 돌리면, 일곱째 칸을 지운 기록과 출력이 같다
- 고치기 전과 뒤에 훅 하나가 띄우는 프로세스 수가 같다(검증 세션이 잰다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트와 `scripts/hook-scenes.py`를 돌리지 않는다. `bash scripts/syntax-check.sh`와, 고친 파일을 임시 폴더에서 한두 번 불러 보는 것은 해도 된다.
2. 검증 세션이 ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/doctor-blocks/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · `.claude/harness.json` 수정 금지. 버전 파일 셋은 검증 세션이 마지막에 올린다.
- 쌓기만 하는 기록(`docs/plans/` · ADR 본문 · `phases/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 가드를 비켜 가는 꼴을 찾으면 코드 주석 · 커밋 메시지에 쓰지 않는다. 검증 세션에 메시지로 보낸다.
