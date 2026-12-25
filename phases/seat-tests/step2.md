# Step 2: drop-hint-segment

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-7 · 「코드 지도」의 `dotfiles/sync.sh` · `dotfiles/ccstatusline/settings.json` · `dotfiles/claude/statusline-skill-hints.sh`
- .claude/rules/dotfiles-non-obvious-patterns.md: 「[동기화]」 줄
- dotfiles/tests/test_sync_yes.py: `STATUS_SCRIPTS`(옛 목록을 따로 적은 기존 시험)

## 의도

- 채우는 수용 조건: AC-13. 늘 비어 있는 권고 칸을 상태줄에서 뺀다

## 작업

- 넘기기 전에 검증 세션이 `dotfiles/tests/test_sync_yes.py`의 `STATUS_SCRIPTS`에서 `statusline-skill-hints.sh`를 빼고 커밋한다
- `dotfiles/sync.sh`의 `STATUS_SCRIPTS`에서 `statusline-skill-hints.sh`를 뺀다. 다른 이름과 줄 끝 주석은 그대로다
- `dotfiles/ccstatusline/settings.json`의 `lines`에서 `statusline-skill-hints.sh`를 부르는 넷째 줄(배열 하나)을 통째로 뺀다. 빈 배열을 남기지 않는다. 들여쓰기와 다른 칸은 그대로다
- `dotfiles/claude/statusline-skill-hints.sh`를 `git rm`으로 지운다
- `dotfiles/README.md`의 상태줄 표 행에서 「상태줄 4줄」을 「상태줄 3줄」로 바꾸고 「 ④ 하네스 스킬 권고」를 뺀다
- 레포에서 `skill-hints`가 쓰이는 곳은 위 파일들과 셋 더다: `plugins/claude-harness/hooks/cadence-reminder.sh` · `plugins/claude-harness/hooks/weekly-readiness-check.sh` · `scripts/hook-scenes.py`. 이 셋은 옛 권고 기록을 다루는 플러그인 쪽이고 다른 작업의 파일이라 고치지 않는다
- `tdd: false` 사유: 설정에서 빼는 일이다(ADR-072)
- 고정할 규칙(dotfiles/CLAUDE.md): 「홈 절대 경로를 쓰지 않는다. `__HOME__` 자리표시로 저장한다」

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- `git grep -n "statusline-skill-hints" -- dotfiles`가 0줄
- `python3 -c "import json;print(len(json.load(open('dotfiles/ccstatusline/settings.json'))['lines']))"`가 3
- `python3 -m unittest discover -s dotfiles/tests -p 'test_sync_yes.py'` 종료 0
- 검증 세션이 권고 칸이 깔린 임시 홈에서 두 번 받아 본다: 둘 다 종료 0, 둘째에 바뀐 것 없음, 깔린 스크립트는 남아 있음

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. ARCHITECTURE의 경계 규칙과 `.claude/rules/`에 대 본다.
3. 결과는 검증 세션이 `phases/seat-tests/index.json`에 적는다: 성공 `completed` + `summary` · 상한을 넘으면 `error` + `error_message` · 막히면 `blocked` + `blocked_reason`.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 세션) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `dotfiles/herdr/seat/seat.py`를 고치지 않는다. `dotfiles/sync.sh`를 실제 홈에 돌리지 않는다. 고쳐야만 되면 멈추고 알린다.
- 사람 이름 · 홈 절대 경로 · 실제 노트나 설정의 글을 레포에 쓰지 않는다.
