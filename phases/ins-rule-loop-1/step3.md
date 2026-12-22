# Step 3: rule-index-zero-notice

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ins-rule-loop-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-14 · 「상황별 동작」
- docs/plans/ins-rule-loop-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · R-8 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「규칙 검사의 0개 알림(`rule_index.py check`)」
- (없음. ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」의 0개 파일에 걸린 규칙)
- 바꿀 파일: plugins/claude-harness/scripts/rule_index.py
- 훅을 고치는 step이면 docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-6 · AC-14 — 규칙 검사가 0개 파일에 걸린 규칙 파일을 알림 한 줄로 낸다
- tdd: false. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 확인은 아래 명령을 실제로 돌린 출력이다

## 작업

- `cmd_check`에서 규칙 파일마다 본다: 머리에 `paths`가 있고 비지 않았는데 `project.files` 가운데 `project.matches(paths, code, 파일)`이 참인 것이 하나도 없으면 0개다. `code:`로 걸리는 파일이 있으면 0개가 아니다
- 0개인 규칙 파일이 하나 이상이면 알림 한 줄을 더한다: `걸리는 파일 0개: <규칙 파일 shown 이름을 `, `로 이은 것> (N개)`. 없으면 줄을 더하지 않는다. `--json`에서는 `notices`에 같은 글이 한 줄 든다
- `--template`이면 보지 않는다(`project`가 없다). 종료 코드는 바꾸지 않는다. 다른 알림 · 오류의 글과 차례는 그대로다
- 파일 머리 쓰는 법 주석의 `check` 설명이 필요하면 한 구절 더한다
- 걸리는 규칙 id: 없음(규칙 목록 스크립트로 확인함)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`는 이것 하나다)
- 코드 파일이 있고 `paths:`가 없는 폴더만 가리키는 규칙 파일 둘 · `paths:`는 안 걸리지만 `code:`가 걸리는 규칙 파일 하나가 있는 임시 레포에서 `python3 plugins/claude-harness/scripts/rule_index.py check`: `걸리는 파일 0개` 알림이 한 줄, 그 줄에 두 파일 이름이 있고 셋째 이름은 없다. 종료 0
- 이 레포에서 `python3 plugins/claude-harness/scripts/rule_index.py --template --rules plugins/claude-harness/templates/.claude/rules check`: `걸리는 파일 0개` 줄이 없다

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
