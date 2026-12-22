# Step 10: real-session-check

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hfx-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11 · AC-14 · 「상황별 동작」에서 이 step의 줄
- docs/plans/hfx-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · 「코드 지도」의 바꾸는 파일 없음 · 「테스트 전략」 · 「공통 관심사」
- docs/plans/hfx-2026-12-22/ADR.md: ADR-091 push-net-with-pre-push(「내보내는 조건」)
- docs/hook-authoring.md (훅을 만들거나 고치는 step이면 먼저 읽는다)
- .claude/rules/non-obvious-patterns.md

## 의도

- 채우는 수용 조건: AC-11 · AC-14 — 장면 검사가 통과해도 실제 세션과 실제 도구에서 깨지는 것을 리뷰 전에 찾는다

## 작업

검증 세션이 돌린다. 구현 세션은 이 step을 하지 않는다. 실행한 명령과 출력을 `summary`에 남긴다.

- 새 세션(AC-14): 고친 훅이 든 이 작업 폴더의 플러그인을 붙여 새 세션을 연다. 스크래치 원격(임시 폴더의 맨몸 레포)이 있는 레포에서 셋을 부른다
  1. 옮긴 줄 커밋의 실제 push → 막히지 않는다
  2. push 낱말이 든 `git log` 명령 → 막히지 않는다
  3. 처음 공개되는 가짜 홈 경로 줄을 더한 브랜치의 실제 push → push 직전 검사가 막고, 원격에 그 브랜치가 없다(`git ls-remote`)
- 3이 안 막히면 다시 돌리지 않고 바로 멈춘다. ADR-091의 고침을 내보내지 않고 지휘에 보고한다. 1 · 2의 실패는 한 번 더 돌린다(상한 2)
- 연결된 worktree에서 연 새 세션에서 `git commit -am x`가 막히고 `git add <파일>` 뒤 `git commit -m x`가 되는지 한 번 본다
- kit 앱 레포(AC-11): 프론트 kit 하나를 임시 폴더에 복사해 의존을 깔고, 마크다운 파일 편집 입력을 auto-format에 넣는다 → 훅 기록 `formatted` · 파일이 포맷됐다
- 같은 kit 앱 레포에서 `tdd.enabled`를 켜고 짝 테스트가 없는 대상 파일 쓰기를 tdd-guard에 넣어 실제로 막는지 한 번 본다
- 시간: 도구가 없는 폴더에서 auto-format 5회의 걸린 시간을 잰다(고치기 전 0.41 ~ 0.57초)
- 세션 시작 알림: 운영 DB 가드 설정이 있는 스크래치 레포에서 새 세션을 열어 못 막는 것 셋이 보이는지 본다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다. 이 레포의 `verify.test`는 문법 검사뿐이고 `typecheck` · `build`는 없다
- `summary`에 위 항목마다 명령과 출력 끝 몇 줄이 있다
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
