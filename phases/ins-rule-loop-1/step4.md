# Step 4: rule-index-gaps

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ins-rule-loop-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7 · AC-8 · AC-9 · AC-15 · 「상황별 동작」
- docs/plans/ins-rule-loop-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · R-8 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「새 명령(`rule_index.py gaps`)」
- docs/plans/ins-rule-loop-2026-12-22/ADR.md: ADR-097 규칙이 안 닿는 곳을 세는 법
- 바꿀 파일: plugins/claude-harness/scripts/rule_index.py
- 훅을 고치는 step이면 docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-7 · AC-8 · AC-9 · AC-15 — 규칙이 안 닿는 곳을 내는 넷째 명령이 생긴다
- tdd: false. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 확인은 아래 명령을 실제로 돌린 출력이다

## 작업

- 명령 `gaps`를 더한다(인자 없음). 대상은 `Project.files` 전부다. 규칙 폴더가 없으면 다른 명령처럼 종료 2다(지금 있는 `Usage` 길). `--template`과 같이 쓰면 `Usage`로 종료 2다
- 파일마다 `paths`가 머리에 있는 규칙 파일 가운데 `project.matches(paths, code, 파일)`이 참인 것을 모은다. `paths`가 없는(늘 실리는) 규칙 파일은 세지 않는다
- 묶음 열쇠: 파일 이름의 마지막 확장자(`.ts`). 확장자가 없으면 파일 이름 전체다
- 공통 규칙은 묶음마다 따로 가른다: 어느 규칙 파일이 그 묶음의 파일 전부에 걸리면 그 묶음에서만 공통이다
- 층(파일마다 하나): 걸리는 규칙 파일 가운데 그 묶음에서 공통이 아닌 것이 하나 이상이면 「폴더 규칙 닿음」, 걸리는 것이 있고 모두 공통이면 「공통 규칙만」, 하나도 안 걸리면 「늘 실리는 것만」
- 글 출력 1: 묶음마다 한 줄, 파일 수가 많은 순(같으면 이름 순): `<묶음> | 파일 N | 폴더 규칙 닿음 a · 공통 규칙만 b · 늘 실리는 것만 c | 공통: <규칙 파일 이름들 또는 ->`
- 글 출력 2: 폴더마다 한 줄. 폴더는 파일이 바로 든 폴더 하나다(최상위는 `.`). 「폴더 규칙 닿음」이 아닌 파일이 하나 이상인 폴더만, 그 수가 많은 순(같으면 이름 순)으로 20줄까지: `<폴더>/ | 안 닿음 n / 파일 m`. 남은 폴더가 있으면 `외 N개` 한 줄. 위 폴더로 묶지 않는다. 비율(%) 줄은 내지 않는다
- `--json`: `{"version": 1, "exts": [{"key", "files", "folder", "common", "always", "common_rules"}], "folders": [{"dir", "uncovered", "files"}], "more": N}`. `folders`도 20개까지다
- 20은 상수로 둔다(`GAP_FOLDERS = 20`). 파일을 쓰지 않는다. 파일 머리 쓰는 법 주석에 `gaps` 한 줄을 더한다
- 걸리는 규칙 id: 없음(규칙 목록 스크립트로 확인함)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`는 이것 하나다)
- `.ts` 파일 전부에 걸리는 규칙 파일 하나 · 한 폴더에만 걸리는 규칙 파일 하나가 있는 임시 레포에서 `python3 plugins/claude-harness/scripts/rule_index.py gaps`: 묶음 줄이 확장자마다 하나, 규칙이 폴더로 안 닿는 폴더가 폴더 줄에 있다. `%`가 든 줄이 없다. 종료 0
- 폴더 규칙이 안 닿는 폴더가 21개 이상인 임시 레포: 폴더 줄 20줄과 `외 N개` 줄
- `.claude/rules`가 없는 임시 레포: 종료 2와 이유 한 줄
- `--json gaps`가 JSON으로 읽히고 `version`이 1이다
- `for` · `list` · `check`의 출력이 step 3 끝과 같다(같은 임시 레포에서 앞뒤를 견준다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 원격 없는 임시 레포에서 돌리고 출력과 종료 코드를 본다. 구현 세션은 문법 검사만 돌린다.
2. ARCHITECTURE 「불변 규칙」의 R-3 · R-5 · R-8 과 「경계·의존 방향」을 대조한다.
3. 결과는 검증 세션이 `phases/ins-rule-loop-1/index.json`의 이 step에 적는다: 성공 `completed` + `summary` · 판정 상한을 넘으면 `error` + `error_message` · 판단 불가면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 새 테스트 파일 · 새 훅 · 새 에이전트 · 새 스크립트 파일을 만들지 않는다. 「바꿀 파일」 밖의 파일을 고치지 않는다. 규칙 틀(`plugins/claude-harness/templates/.claude/rules/`)과 이 레포의 `.claude/rules/` · 버전 파일은 고치지 않는다.
- 커밋 글과 코드 주석에 사람 이름 · 홈 폴더 경로를 쓰지 않는다. 실제 규칙 기록 폴더에 줄을 쓰지 않는다(시험은 `CLAUDE_HARNESS_RULE_LOG`를 임시 폴더로 돌린다).
