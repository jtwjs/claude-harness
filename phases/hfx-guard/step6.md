# Step 6: identifier-notices

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hfx-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · AC-7 · AC-15 · AC-23 · 「상황별 동작」에서 이 step의 줄
- docs/plans/hfx-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-7 · R-8 · 「코드 지도」의 `plugins/claude-harness/hooks/lib/identifier_check.py` · 「상세 설계」의 「알림 글」
- docs/hook-authoring.md (훅을 만들거나 고치는 step이면 먼저 읽는다)
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/hooks/lib/identifier_check.py: `check_body_file()` · `scan_command()` · `raw_exits()` · `report()` · `report_skip()`
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-6 · AC-7 · AC-15 · AC-23 — 식별자가 걸린 것이 아닌 막음이 실제 까닭을 말하게 한다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`의 알림만 고친다. 종료 코드는 고치기 전과 같다(R-2)
- 본문 파일을 못 읽은 걸림(경로에 `$`나 백틱이 있음)만 있을 때: 알림 머리가 「본문 파일 경로에 변수가 있어 읽지 못했다」이고, 「경로를 글자로 적어 다시 부른다」를 말한다. 「개인 식별자가 있다」 글자를 쓰지 않는다. 식별자 걸림이 같이 있으면 지금 머리를 쓰고 이 까닭을 한 줄로 더한다
- gh 쓰기 조각은 없는데 원문 낱말의 gh 안전망(`raw_gh`)으로 걸렸을 때: 알림에 「글 안의 gh 낱말 때문에 내보내는 명령으로 봤다」와 다시 부를 꼴(검색은 검색 도구로 · 경로는 상대 경로로)을 더한다
- 걸림을 고르는 판정(`scan_command()`의 갈래 · `raw_exits()`)은 바꾸지 않는다. 어느 갈래로 걸렸는지만 알림에 넘긴다
- 알림에 목록 낱말 원문과 홈 경로를 쓰지 않는다(R-8)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다. 이 레포의 `verify.test`는 문법 검사뿐이고 `typecheck` · `build`는 없다
- `python3 scripts/hook-scenes.py` 종료 0 (검증 세션이 이 step 앞에 AC-6 · AC-7 · AC-15 · AC-23 장면을 더해 둔다)
- `tdd: false` — 이 레포는 훅 · 규칙 재설계 전까지 새 테스트를 쓰지 않는다(하네스 레포 ADR-072). 동작은 장면 · 사본 검사가 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `verify.test`와 판정 스크립트를 돌리지 않는다. `python3 scripts/hook-scenes.py`는 자기 결과를 보려고 돌려도 된다(판정은 검증 세션이 한다).
2. 아키텍처 체크리스트 대조 — `docs/plans/hfx-2026-12-22/ARCHITECTURE.md`의 「경계 · 의존 방향」 · 「불변 규칙」, `.claude/rules/`의 판정.
3. 결과는 검증 세션이 `phases/hfx-guard/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 장면 표(`scripts/hook-scenes.py`의 `SCENES`)의 기대 값과 준비 함수는 검증 세션이 쓴다. 구현 세션은 고치지 않는다. 틀렸다고 보면 이유를 메시지로 남기고 멈춘다(step 1의 실행기 · 사본 짝 · 표본 장면 둘 · 준비 함수 둘은 구현 세션이 쓴다).
- 고치지 않는 파일: `plugins/claude-harness/hooks/lib/rule_log.py` · `hooks/lib/hook-log.sh` · `hooks/lib/ledger.py` · `hooks/hypothesis-gate.sh` · `scripts/hook-usage.sh` · `plugins/claude-harness/skills/conductor/**` · `skills/sdd/references/**` · `dotfiles/**`. 고쳐야 하면 멈추고 알린다.
- 공개 레포다. 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록 내용을 쓰지 않는다.
- 통째 담기(`git add -A` · `git add .` · `git commit -a`)를 쓰지 않는다. 자기 파일만 경로로 담는다.
- 훅이나 권한에 거절당하면 다른 명령으로 돌려 하지 않고 검증 세션에 알린다.
