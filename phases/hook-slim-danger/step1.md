# Step 1: record-time-and-test

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-7 · AC-8 · 「결정」
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-5 · R-6 · 「상세 설계」의 「훅 기록」 · 「코드 지도」의 이 step의 파일
- docs/plans/plugin-hook-slim-2026-12-26/ADR.md: 훅의 구조
- plugins/claude-harness/hooks/lib/hook-log.sh
- plugins/claude-harness/hooks/worktree-guard.sh
- plugins/claude-harness/hooks/commit-sweep.sh
- plugins/claude-harness/hooks/shared-commit.sh
- scripts/hook-usage.sh
- plugins/claude-harness/hooks/hooks.json (어느 훅이 셸에 걸리나만 본다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-6 · AC-7 · AC-8 — 기록에 걸린 시간과 세션이 남아야 앞뒤를 견준다

## 작업

- `hook-log.sh`의 `hook_log_on_exit`가 시작 시각을 변수에 둔다. 값은 `date +%s%N`이다
- `hook_log`는 지금 부르는 `date` 한 번에 끝 시각도 같이 받는다. 끝에서 `date`를 한 번 더 부르지 않는다
- 두 값이 모두 숫자일 때만 차이를 ms로 바꿔 다섯째 칸에 쓴다. 1ms보다 작으면 1을 쓴다. 훅이 `HOOK_MS`를 이미 정했으면 그 값을 쓴다. `%N`을 모르는 `date`면 빈칸이다
- 세션 칸에 `test`를 쓰는 때는 셋이 다 맞을 때다: 입력을 받았다 · 입력의 `tool_name`이 `Bash`다 · `transcript_path`가 없거나 그 파일이 없다. 그 밖에는 지금처럼 `session_id`이고, 입력이 없으면 빈칸이다
- 입력의 칸은 지금 `hook_sid`처럼 입력 앞 4,000자에서만 찾고, 프로세스를 띄우지 않는다. 명령 글 안에 든 같은 이름에 걸리지 않아야 한다
- 워크트리 훅 셋은 입력을 두 번에 나눠 받는다. 일찍 끝나는 길은 앞부분만 있으면 된다
  1. `git rev-parse` 앞에서 `IFS= read -r -d '' -n 4000`으로 앞부분만 `HOOK_INPUT`에 받는다. 표준 입력이 닫혀 있어도 오류 글을 내지 않는다
  2. 워크트리 세션이면, 1의 `read`가 종료 0일 때만(뒤가 더 있을 때다) 나머지를 `cat`으로 받아 뒤에 붙인다. 글자 수(`${#HOOK_INPUT}`)로 가르지 않는다. bash 3.2의 `-n`은 바이트로 센다
  - 이 두 걸음은 `hook-log.sh`에 함수로 두고 세 훅이 같이 쓴다. `hook-log.sh`를 못 불러온 때에도 세 훅의 판정은 지금처럼 돈다
- `scripts/hook-usage.sh`는 일곱째 칸이 `test`인 줄을 건수와 시간에서 빼고, 맨 아래에 「시험으로 돈 줄 N개(위에서 뺌)」 한 줄을 낸다. 칸이 여섯인 옛 줄은 지금처럼 센다
- 훅의 종료 코드 · 표준 출력 · 표준 오류는 바꾸지 않는다
- `tdd: false` 사유: 하네스 레포 ADR-072(플러그인에는 테스트를 두지 않는다). 장면은 검증 세션이 `scripts/hook-scenes.py`에 먼저 쓴다. 구현 세션은 그 파일을 고치지 않는다
- 막는 훅이 놓치는 길을 찾으면 레포 글과 커밋에 쓰지 않는다. 개수만 쓰고, 내용은 검증 세션에 메시지로 보낸다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션이 고른 장면이 모두 통과한다. 고르지 않은 장면의 결과는 바뀌지 않는다

## 검증 절차

1. 검증 세션이 장면과 판정 스크립트를 돌린다. 구현 세션은 `syntax-check.sh`만 돌린다
2. ARCHITECTURE.md의 의존 방향과 불변 규칙을 대 본다
3. 결과는 검증 세션이 `phases/hook-slim-danger/index.json`에 적는다

## 금지사항

- hook 우회 · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일과 `docs/hook-authoring.md`를 고치지 않는다. 고쳐야 하면 멈추고 알린다.
