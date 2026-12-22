# Step 8: moved-line-boundary

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hfx-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-22 · AC-25 · AC-26 · AC-27 · 「상황별 동작」에서 이 step의 줄
- docs/plans/hfx-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 · R-8 · 「코드 지도」의 `plugins/claude-harness/hooks/lib/identifier_check.py` · 「상세 설계」의 「원격 최신 커밋 줄 빼기」 · 「요청 하나 따라가기」
- docs/hook-authoring.md (훅을 만들거나 고치는 step이면 먼저 읽는다)
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/hooks/lib/identifier_check.py: `check_commits()` · `scan_log()` · `Checker` · `check_pre_push()` · `check_plain_push()` · `ask_remote()`
- .claude/rules/non-obvious-patterns.md (추적 브랜치를 근거로 쓰지 않는다 · git diff 이름 받기)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-22 · AC-25 · AC-26 · AC-27 — 이미 원격에 있는 줄을 옮긴 커밋이 통과하게 한다

## 작업

- `check_commits(chk, repo, shas, exclude)`에 줄 빼기를 넣는다. 견줄 커밋 하나(`base`)를 인자로 더 받는다. 자세한 규칙은 ARCHITECTURE 「원격 최신 커밋 줄 빼기」의 여섯 줄 그대로다
- 걸림 기록에 더한 줄의 원문과 종류를 같이 담게 `Checker`(또는 `scan_log()`가 넘기는 값)를 고친다. 줄 원문은 알림과 훅 기록에 쓰지 않는다(R-8)
- 견줄 트리는 올리는 그 브랜치의 원격 최신 커밋(`base`) 하나의 트리뿐이다. `check_pre_push()`는 나가는 줄(지우는 줄 뺌)이 정확히 하나이고 그 원격 sha가 0이 아닐 때만 그 sha를 넘긴다. `check_plain_push()`는 그 주소에 물은 답에서 올리는 원격 브랜치 이름의 sha를 넘긴다(지금 `RemoteRefs`는 이름과 커밋 목록만 가져, 이름별 sha를 담게 고친다). 이 컴퓨터에 그 커밋이 없으면 넘기지 않는다. `exclude` 전체 · 경계 커밋 · `refs/remotes/*`와는 견주지 않는다(R-3 · 질문 17)
- 빼는 것은 「더한 줄」 걸림뿐이다. 커밋 메시지 · 파일 경로 · 새 이름 · 태그 글 걸림은 그대로 둔다(R-3)
- `base`가 없거나 조회가 실패하면 빼지 않는다. 새 브랜치 첫 올림 · 브랜치 둘 이상을 한 번에 올릴 때 · 다른 원격 브랜치에만 있는 줄은 빼지 않는다(AC-26 · AC-27). 원격의 옛 커밋에만 있고 원격 최신 파일에서 지워진 줄은 빼지 않는다(AC-25)
- 걸린 더한 줄이 하나도 없으면 원격 최신 트리를 읽는 git 호출을 하지 않는다
- git 출력은 사용자 설정에 흔들리지 않게 지금 `LOG_PINNED`가 하는 것처럼 고정한 옵션으로 받는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과 — 검증 세션이 판정한다. 이 레포의 `verify.test`는 문법 검사뿐이고 `typecheck` · `build`는 없다
- `python3 scripts/hook-scenes.py` 종료 0 (검증 세션이 이 step 앞에 AC-1 · AC-2 · AC-3 · AC-22 · AC-25 · AC-26 · AC-27 장면을 더해 둔다)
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
