# Step 1: judge-call-only

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ins-rule-loop-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-13 · 「상황별 동작」
- docs/plans/ins-rule-loop-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-4 · R-8 · R-9 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「판정을 부르는 스크립트(`judge_call.py`)」
- docs/plans/ins-rule-loop-2026-12-22/ADR.md: ADR-095 고친 뒤 다시 판정
- 바꿀 파일: plugins/claude-harness/skills/sdd/scripts/judge_call.py
- 훅을 고치는 step이면 docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-13 — 다시 판정에 넘길 글을 스크립트가 만든다. AC-13은 글을 만드는 데까지만 이 step이 채운다
- tdd: false. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 확인은 아래 명령을 실제로 돌린 출력이다

## 작업

- `구현` 명령에 `--only <id...>`(하나 이상)를 더한다. `계획` 명령에는 더하지 않는다
- 모든 글에 `NTH:` 줄을 `AT:` 바로 다음에 넣는다. `--only`가 없으면 `NTH: 1`, 있으면 `NTH: 2`다
- `--only`가 있으면 `rule_index.py --root <root> --json list`의 `rules` 가운데 `source`가 `hook`이 아닌 것의 id로 넘긴 id를 본다. 없는 id가 있으면 그 id를 stderr에 알리고 종료 2다(`Stop`)
- `--only`가 있으면 「바뀐 파일 없음」 · 「AI가 볼 규칙 없음」으로 끝내지 않는다. `RULES:`는 넘긴 id만(넘긴 차례), `RULE FILES:`는 그 id가 든 규칙 파일이다
- `--only`가 있고 바뀐 파일이 없으면 `TARGET:` 아래 `- 없음` 한 줄, 마지막 줄 `DIFF: 없음`을 낸다. diff 파일은 쓰지 않는다
- `--only`가 없을 때의 출력은 `NTH: 1` 줄이 더해진 것 말고 지금과 같다
- 파일 머리의 쓰는 법 주석과 「기록 훅이 읽는다」 주석에 `--only`와 `NTH:`를 적는다
- 걸리는 규칙 id: 없음(규칙 목록 스크립트로 확인함)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`는 이것 하나다)
- 임시 git 레포(원격 없음, `.claude/rules/`에 id가 붙은 규칙 파일 하나와 그 규칙에 걸리는 바뀐 파일)에서 `python3 plugins/claude-harness/skills/sdd/scripts/judge_call.py 구현 --base <ref> --only <있는 id>`: 종료 0, `RULES:` 줄에 그 id만, `NTH: 2` 줄이 있다
- 같은 레포에서 `--only no-such-id`: 종료 2, stderr에 `no-such-id`가 있다
- 바뀐 파일을 지워 바뀐 파일이 없는 상태에서 `--only <있는 id>`: 종료 0, `- 없음`과 `DIFF: 없음`이 있다
- `--only` 없이 부르면 `NTH: 1`이 있다. `계획` 명령의 글에도 `NTH: 1`이 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 원격 없는 임시 레포에서 돌리고 출력과 종료 코드를 본다. 구현 세션은 문법 검사만 돌린다.
2. ARCHITECTURE 「불변 규칙」의 R-3 · R-4 · R-8 · R-9 과 「경계·의존 방향」을 대조한다.
3. 결과는 검증 세션이 `phases/ins-rule-loop-1/index.json`의 이 step에 적는다: 성공 `completed` + `summary` · 판정 상한을 넘으면 `error` + `error_message` · 판단 불가면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 새 테스트 파일 · 새 훅 · 새 에이전트 · 새 스크립트 파일을 만들지 않는다. 「바꿀 파일」 밖의 파일을 고치지 않는다. 규칙 틀(`plugins/claude-harness/templates/.claude/rules/`)과 이 레포의 `.claude/rules/` · 버전 파일은 고치지 않는다.
- 커밋 글과 코드 주석에 사람 이름 · 홈 폴더 경로를 쓰지 않는다. 실제 규칙 기록 폴더에 줄을 쓰지 않는다(시험은 `CLAUDE_HARNESS_RULE_LOG`를 임시 폴더로 돌린다).
