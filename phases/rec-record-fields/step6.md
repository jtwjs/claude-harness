# Step 6: isolate-script-python

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · AC-13
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 (걸리는 번호 없음) · 「코드 지도」의 `scripts/base-branch.sh` · `skills/harness-gaps/scripts/weekly.sh` · 하네스 레포 `scripts/syntax-check.sh` · 「상세 설계」의 「격리 검사」
- docs/plans/rec-review-record-2026-12-23/ADR.md: (기대는 ADR 결정 없음)
- plugins/claude-harness/scripts/base-branch.sh · plugins/claude-harness/skills/harness-gaps/scripts/weekly.sh · scripts/syntax-check.sh: 통째로
- plugins/claude-harness/hooks/block-dangerous-bash.sh: 19~20줄(격리해서 부르는 꼴과 주석)

## 의도

- 채우는 수용 조건: AC-12 · AC-13 — 플러그인 스크립트 둘의 코드 넘기는 호출을 격리하고, 훅 폴더에 다시 생기면 검사가 잡는다

## 작업

- `base-branch.sh`: `python3 -c` → `python3 -I -c`
- `weekly.sh`: `python3 -c` 세 곳과 `python3 - … <<'PY'` 한 곳에 `-I`를 붙인다. 파일을 실행하는 호출(`python3 "$OBS" …`)은 그대로 둔다. 같은 폴더의 모듈을 불러오기 때문이다
- `scripts/syntax-check.sh`: 문법 검사 뒤에 격리 검사를 더한다. 대상은 `git ls-files -z`의 `plugins/claude-harness/hooks/` 아래 `*.sh`에서 `plugins/claude-harness/hooks/lib/hook-log.sh`를 뺀 것. 주석 줄(`#`로 시작)을 뺀 줄에서 `python3` 뒤 옵션에 `-I`가 없고 `-c` · 낱말 `-` · `<<`로 코드를 넘기는 호출을 찾는다. 걸리면 `✗ <파일>:<줄> 격리하지 않은 python3 호출`을 내고 실패로 센다. 끝 줄에 본 파일 수와 걸린 수를 같이 낸다(0건과 시작도 못 한 검사를 가른다)
- 셸의 `$(...)` 안에서 `case`를 쓰지 않는다. 판정은 `awk`로 한다(non-obvious-patterns.md)
- 머리 주석의 「대상」에 격리 검사 한 줄을 더한다
- 지금 레포에서 걸리는 것이 0건이어야 한다. 0이 아니면 그 훅을 고치지 않고 멈춘다(훅 파일은 걸린 것만 소유 경로를 본 뒤 정한다)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `bash scripts/syntax-check.sh` 종료 0, 격리 검사 0건
- 임시 레포 셋(훅 사본에 `python3 -c` · `python3 - <<` · `python3 <<` 한 줄씩)에서 종료 1과 그 파일:줄
- `bash plugins/claude-harness/scripts/base-branch.sh`의 출력이 고치기 전과 같다(`main`). `weekly.sh --dry-run`의 출력이 고치기 전과 같다

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-record-fields/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
