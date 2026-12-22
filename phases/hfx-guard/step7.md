# Step 7: identifier-single-watch

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hfx-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-9 · AC-15 · AC-21 · AC-22 · AC-24 · 「상황별 동작」에서 이 step의 줄
- docs/plans/hfx-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-5 · R-7 · R-8 · 「코드 지도」의 `plugins/claude-harness/hooks/lib/identifier_check.py` · `plugins/claude-harness/hooks/identifier-check.sh` · 「상세 설계」의 「push 직전 검사가 있는 세션의 Bash 단계」 · 「공통 관심사」
- docs/plans/hfx-2026-12-22/ADR.md: ADR-091 push-net-with-pre-push
- docs/hook-authoring.md (훅을 만들거나 고치는 step이면 먼저 읽는다)
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/hooks/lib/identifier_check.py: `scan_command()` · `scan_segments()` · `check_push()` · `check_push_command()` · `main()`
- plugins/claude-harness/hooks/identifier-check.sh (머리 주석과 `--hook` 넘기는 줄)
- plugins/claude-harness/hooks/lib/identifier_session.py (읽기만)

## 의도

- 채우는 수용 조건: AC-8 · AC-9 · AC-15 · AC-21 · AC-22 · AC-24 — 나가는 커밋을 보는 곳을 push 직전 검사 하나로 줄인다

## 작업

- `--hook on`으로 불렸을 때 Bash 단계의 `check_push()` 호출 두 곳을 건너뛴다: `scan_command()`의 안전망과 `scan_segments()`의 고른 push 조각. 고친 뒤 `check_push()`를 부르는 길이 남지 않으면 그 함수와 그 함수만 쓰던 코드를 지운다(다른 코드는 지우지 않는다)
- 그대로 도는 것(R-5): `names_push()` 뒤의 `skip_word()` · gh 쓰기 조각의 글 검사 · 본문 파일 검사 · 원문 낱말의 gh 안전망
- `--hook off`의 길(`check_plain_push`)은 고치지 않는다(R-4)
- `lib/identifier_session.py`와 표시 읽는 법은 고치지 않는다
- `identifier_check.py`와 `identifier-check.sh`의 머리 주석을 고친 동작에 맞춘다. 남는 구멍을 적는다: 세션이 받은 환경과 git이 아닌 것으로 도는 push는 push 직전 검사가 있는 세션에서 어느 검사도 안 볼 수 있다. 꼴 셋은 ADR-091의 「결과」에 있는 그대로 옮긴다
- 명령 글을 새로 풀어 읽는 코드를 더하지 않는다(R-7)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다. 이 레포의 `verify.test`는 문법 검사뿐이고 `typecheck` · `build`는 없다
- `python3 scripts/hook-scenes.py` 종료 0 (검증 세션이 이 step 앞에 AC-8 · AC-9 · AC-15 · AC-21 · AC-22 · AC-24 장면을 더해 둔다)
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
