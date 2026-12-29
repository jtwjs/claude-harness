# Step 1: taken-file-place

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-observe-2026-12-29/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md: 「불변 규칙」의 R-13 · 「상세 설계」의 「받은 표시의 키」 줄
- plugins/claude-harness/paths.json
- plugins/claude-harness/hooks/lib/paths.py (통째로. `LOCAL_KEYS` · `_local()` · `rule_log_dir()`)
- plugins/claude-harness/hooks/lib/rule_log.py: `log_dir()`(시험용 자리를 고르는 차례)

## 의도

- 채우는 수용 조건: AC-10의 「받은 표시 파일」의 자리. 다음 step의 훅이 이 함수로 자리를 얻는다

## 작업

- `plugins/claude-harness/paths.json`: `local`에 `"handoffTaken": "handoff-taken.jsonl"`을 `ruleLog` 다음에 더한다. `version`은 그대로 둔다. 키를 더하기만 한다
- `plugins/claude-harness/hooks/lib/paths.py`
  - `LOCAL_KEYS`에 `handoffTaken`을 더한다
  - `handoff_taken_file() -> str`: 받은 표시 파일의 경로. 만들지는 않는다. 차례: 환경 변수 `CLAUDE_HARNESS_HOOK_LOG`가 있으면 그 파일과 같은 폴더의 `local.handoffTaken` 이름(시험으로 돈 줄이 실제 표시에 섞이지 않게) → 없으면 `<local.dir>/<local.handoffTaken>`. 키가 없거나 비었으면 `rule_log_dir()`과 같은 `ContractUnreadable`을 낸다
  - `rule_log_dir()`과 겹치는 「키 둘을 보고 이어 붙이는」 줄은 작은 함수 하나로 묶어 둘이 같이 쓴다. `rule_log_dir()`의 동작은 그대로다
- 명령 줄(`USAGE`)은 더하지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 — 검증 세션이 판정한다
- `python3 scripts/hook-scenes.py` 종료 0(이미 있는 장면이 그대로 통과한다)
- `CLAUDE_HARNESS_HOOK_LOG=/tmp/x/h.tsv python3 -c "import sys; sys.path.insert(0,'plugins/claude-harness/hooks/lib'); import paths; print(paths.handoff_taken_file())"`가 `/tmp/x/handoff-taken.jsonl`을 낸다. 변수가 없으면 `.config/claude-harness/handoff-taken.jsonl`로 끝나는 경로를 낸다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/handoff-take/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다.
- 셋째 PR의 일(훅 기록의 여덟째 · 아홉째 칸 · 게이트 줄 · `records.json` · 받은 사실을 쓴 기록)은 하지 않는다.
