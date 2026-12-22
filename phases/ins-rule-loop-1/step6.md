# Step 6: docs-gaps-callers

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/ins-rule-loop-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10 · AC-11 · 「상황별 동작」
- docs/plans/ins-rule-loop-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-5 · R-9 · 「코드 지도」의 이 step 파일 · 「상세 설계」의 「부르는 자리(점검 · 처음 깔기 · 업그레이드)」
- docs/plans/ins-rule-loop-2026-12-22/ADR.md: ADR-097 규칙이 안 닿는 곳을 세는 법
- 바꿀 파일: plugins/claude-harness/skills/harness-doctor/SKILL.md · plugins/claude-harness/skills/harness-init/SKILL.md
- 훅을 고치는 step이면 docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-10 · AC-11 — 점검 · 처음 깔기 · 업그레이드가 규칙 검사 다음에 새 명령을 부른다
- tdd: false. 사유: 이 레포는 테스트를 두지 않는다(ADR-072). 확인은 아래 명령을 실제로 돌린 출력이다

## 작업

- 먼저 `grep -n 'rule_index.py' plugins/claude-harness/skills/harness-doctor/SKILL.md plugins/claude-harness/skills/harness-init/SKILL.md`로 규칙 검사(`check`)를 부르는 줄을 다 찾는다
- `harness-init/SKILL.md`: 처음 깔기의 규칙 검사 줄 바로 다음과 업그레이드 모드의 규칙 견주기에서 규칙 검사를 부르는 곳(없으면 규칙 견주기의 마지막 단계 다음)에 한 줄씩 더한다. 이 파일에서 고치는 것은 그 두 줄뿐이다. 글: 「규칙이 안 닿는 곳을 본다: `python3 "$(claude-harness root)/scripts/rule_index.py" gaps`. 출력을 줄이지 않고 그대로 보인다. 종료 2면 이유 한 줄을 보이고 넘어간다」
- `harness-doctor/SKILL.md`: 규칙 검사를 적은 곳 다음에 같은 명령을 부르는 줄을 더한다. 종료 2면 「확인 못 함」으로 적는다. 0개 알림(`걸리는 파일 0개`)이 규칙 검사 출력에 나오면 그대로 보인다는 한 구절을 같이 적는다
- 명령을 부르는 꼴(`$(claude-harness root)` 대 `${CLAUDE_PLUGIN_ROOT}`)은 그 파일의 바로 옆 규칙 검사 줄과 같게 쓴다. 강조 없이 평범한 문장으로 쓴다
- 걸리는 규칙 id: 없음(규칙 목록 스크립트로 확인함)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포의 `verify`는 이것 하나다)
- `bash scripts/syntax-check.sh` 통과
- `grep -c 'rule_index.py" gaps\|rule_index.py gaps' <두 파일>`: init 2 · doctor 1 이상
- `git diff --numstat`에서 `harness-init/SKILL.md`의 더한 줄이 2 · 지운 줄이 0이다
- 검증 세션이 임시 폴더에서 두 글이 적은 순서대로 스크립트를 돌려 규칙 검사 다음에 새 명령의 출력이 나오는지 본다(AC-10 · AC-11의 Then)

## 검증 절차

1. 검증 세션이 위 AC 명령을 원격 없는 임시 레포에서 돌리고 출력과 종료 코드를 본다. 구현 세션은 문법 검사만 돌린다.
2. ARCHITECTURE 「불변 규칙」의 R-5 · R-9 과 「경계·의존 방향」을 대조한다.
3. 결과는 검증 세션이 `phases/ins-rule-loop-1/index.json`의 이 step에 적는다: 성공 `completed` + `summary` · 판정 상한을 넘으면 `error` + `error_message` · 판단 불가면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 새 테스트 파일 · 새 훅 · 새 에이전트 · 새 스크립트 파일을 만들지 않는다. 「바꿀 파일」 밖의 파일을 고치지 않는다. 규칙 틀(`plugins/claude-harness/templates/.claude/rules/`)과 이 레포의 `.claude/rules/` · 버전 파일은 고치지 않는다.
- 커밋 글과 코드 주석에 사람 이름 · 홈 폴더 경로를 쓰지 않는다. 실제 규칙 기록 폴더에 줄을 쓰지 않는다(시험은 `CLAUDE_HARNESS_RULE_LOG`를 임시 폴더로 돌린다).
