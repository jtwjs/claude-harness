# Step 2: no-rule-row

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-12 · AC-23
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-8 · 「상세 설계」의 「규칙 기록」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-137의 「D10 지침 판정이 비는 레포」
- docs/hook-authoring.md
- plugins/claude-harness/skills/sdd/scripts/judge_call.py · plugins/claude-harness/hooks/lib/rule_log.py의 `base` · `dir_column` · `work_columns` · `append`(work_columns는 앞 step이 만들었다)
- plugins/claude-harness/skills/sdd/scripts/fact_use.py의 `row`(훅 입력이 없는 스크립트가 세션 번호를 얻는 본보기) · plugins/claude-harness/hooks/lib/hook_fail.py의 `record`

## 의도

- 채우는 수용 조건: AC-8. 깨지지 않아야 하는 것: AC-12 · AC-23. 볼 규칙이 없어 판정을 안 부른 것과 판정을 잊은 것을 기록에서 가른다

## 작업

- `plugins/claude-harness/hooks/lib/rule_log.py`: 새 함수 `no_rules(data, at, why)`. 판정 종류의 줄 하나를 `append`로 쓴다. `data`는 부르는 쪽이 만든 `{"session_id": …, "cwd": <레포 최상위>}`다. 이 함수 안에 `session_id` 글자 키를 쓰면 정본 검사가 줄의 키로 센다
  - 레포에 `.claude/harness.json`이 없으면 쓰지 않는다(`judge`와 같다)
  - 키: `base`가 주는 것(세션은 `CLAUDE_CODE_SESSION_ID`, 없거나 빈 글이면 null) · `branch`(구할 때만) · `work_columns` · `model`은 null · `result`는 「규칙 없음」. `source`는 `script`다. `why`는 아래의 까닭이고 못 갈랐으면 키를 뺀다. `dir`은 부른 폴더가 아니라 레포 최상위(`repo.root`) 폴더의 이름이다. 하위 폴더에서 불러도 같아야 한다. `rule` · `nth` · `call` · `tokens`는 쓰지 않는다
- `plugins/claude-harness/skills/sdd/scripts/judge_call.py`: 「AI가 볼 규칙 없음 — 부르지 않는다」를 내는 자리에서만 `no_rules`를 부른다. 글을 낸 뒤에 부른다
  - 까닭 `why`를 가른다: 규칙 폴더가 없거나 id가 붙은 규칙이 하나도 없으면 「id 없음」, id가 붙은 규칙이 하나라도 있으면 「볼 것 없음」이다. `scripts/rule_index.py`의 `load_rule_file`로 규칙 파일을 읽는다. 고르는 파일은 그 스크립트의 `run`과 같다(하위 폴더의 `*.md`, 장부 `LEDGER`는 뺀다). 린트 설정을 묻는 `list`는 부르지 않는다. 볼 규칙이 0개일 때만 읽고, 읽기나 불러오기에 실패하면 `why` 없이 줄을 쓴다. 이 파일에 `rule_index`라는 함수가 이미 있으니 모듈은 다른 이름으로 받는다
  - `ai_rules` 안에서 부르지 않는다. `review_call.py`도 그 함수를 쓴다
  - 「바뀐 파일 없음 — 부르지 않는다」에는 줄을 남기지 않는다. 규칙이 없는 것이 아니라 볼 것이 없는 것이다
  - `rule_log`는 이 자리에서만 불러온다. 파일 머리에서 불러오면 `review_call.py`가 정한 불러오는 차례가 바뀐다
  - 줄을 못 써도(불러오기 실패 포함) 출력과 종료 코드가 그대로다. 못 쓰면 `hook_fail.record`로 훅 기록에 `rule-log-judge`의 error 한 줄을 남긴다. 상세는 오류 종류의 이름뿐이고, 세션 번호가 있으면 `{"session_id": …}`를 넘긴다. 그 줄도 못 남기면 조용히 끝난다
  - 머리 글의 「부르지 않는다」 줄에, 규칙 기록에 「규칙 없음」 한 줄이 남는다는 것과 못 남겨도 출력과 종료 코드가 같다는 것을 적는다
- `plugins/claude-harness/records.json`: 판정 종류에만 더한다. `version`은 앞 step이 5로 올렸으니 그대로 둔다
  - `means` 뒤에: 「볼 규칙이 없어 에이전트를 부르지 않았으면 「규칙 없음」 한 줄이다」
  - `source`의 뜻 뒤에: 「script는 판정을 부르는 스크립트가 쓴 줄이고 1.25.0부터 있다」
  - `session`의 뜻 뒤에: 「모르면 null이다」
  - 키 `why`: 「볼 규칙이 없던 까닭 낱말. 뜻은 values에 있다. 「규칙 없음」 줄에만 있고, 가르지 못했으면 키가 없다. 있을 때만. 1.25.0부터 있다」
  - `values.why`: 「id 없음」은 「레포의 규칙 파일에 id가 붙은 규칙이 하나도 없다. 규칙 폴더가 없는 때도 든다. 이 레포에서는 지침을 못 잰다」, 「볼 것 없음」은 「id가 붙은 규칙은 있지만 이번 파일에서 에이전트가 볼 것이 없다. 걸린 규칙이 모두 기계나 사람이 보는 규칙인 때도 든다」
  - `values.result`의 「규칙 없음」: 「바뀐 파일에 걸리는 규칙 가운데 에이전트가 볼 것이 하나도 없어 부르지 않았다. 까닭은 why에 있다. 지켰다는 뜻이 아니다. 스크립트를 돌릴 때마다 한 줄이다. rule 키가 없다. 1.25.0부터 있다」
- 장면은 검증 세션이 넘기기 전에 커밋한다: 규칙에 id가 없는 레포의 계획과 구현 · 까닭 둘과 못 가른 때 · 세션 번호가 없을 때 · 바뀐 파일 없음 · 하네스 없는 레포 · 리뷰를 부르는 스크립트 · 기록에 못 쓸 때 · 하위 폴더 · 정본 검사에 `no_rules` 더하기

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: `python3 scripts/hook-scenes.py`의 어긋남 0. id가 하나도 없는 레포에서 돌리면 「규칙 없음」 줄이 하나이고 `repo` · `branch` · `stage` · `at`이 있다(AC-8). 단계 파일의 네 꼴에서 출력과 종료 코드가 같다(AC-12). 단계가 「회고」면 「회고」로 남는다(AC-23)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/judge-rows/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 주고 `CLAUDE_HARNESS_RULE_LOG`는 비운다.
- `judge_call.py`의 출력 글자를 바꾸지 않는다. 부르는 쪽이 그 글을 읽는다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
