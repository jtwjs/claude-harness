# Step 4: removable-ignored-files

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/reload-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-17 · AC-18 · AC-19 · AC-27
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-8 · 「코드 지도」의 `tracks_status.py` · `docs/worktrees.md` · 「상세 설계」의 「지울 줄의 무시 파일 (`tracks_status.py`)」
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「ADR 문턱을 넘지 않은 기술 결정」의 「지울 줄의 무시 파일 표시」 · 「무시 파일을 어디까지 견주나」 줄
- plugins/claude-harness/skills/conductor/scripts/tracks_status.py 의 `removable` · `collect` · `print_table`
- plugins/claude-harness/docs/worktrees.md 「9. 치우는 법」

## 의도

- 채우는 수용 조건: AC-17 · AC-18 · AC-19 · AC-27 — 지울 워크트리 줄에 그 워크트리에만 있는 무시 파일의 이름을 붙인다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 확인은 검증 세션이 먼저 커밋한 장면(`scripts/hook-scenes.py`)의 실행 출력으로 한다.

## 작업

- `tracks_status.py`에 `only_here(wt, parent)`를 더한다. 계약과 줄의 꼴은 ARCHITECTURE 「지울 줄의 무시 파일」 그대로다. 지울 줄(`removable`이 부모를 낸 줄)에서만 부른다
- git 출력은 `-z`로 받아 `\0`으로 나눈다. 따옴표 붙은 경로를 풀지 않는다
- 이름은 워크트리 최상위 기준 상대 경로다. 파일을 먼저, 그다음 폴더를 낸다. 다섯을 넘으면 `그 밖에 <M>개`를 잇는다. 개수 `<N>`은 낸 항목 수다(폴더 한 줄은 하나로 센다)
- 파일을 열지 않고, 값을 내지 않는다(R-8). git이 실패하면 `?`를 낸다
- `print_table`의 지울 목록 머리 줄 끝에 ` 무시 파일은 이름만 견준다`를 잇는다. 파일 머리 주석의 「지울 worktree」 줄에도 한 구절 잇는다
- `plugins/claude-harness/docs/worktrees.md` 9절의 「지울 줄의 환경 파일이 「다름」이면 지우기 전에 그 값을 옮길지 본다.」 줄을 이렇게 바꾼다: 「지울 줄의 환경 파일이 「다름」이거나 여기에만 있는 무시 파일이 있으면, 지우기 전에 옮길지 본다. 무시 파일은 이름만 견준다.」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0 — 검증 세션이 돌린다. 검증 세션이 더한 `trs-` 장면이 통과한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/reload-2026-12-24/ARCHITECTURE.md`의 「경계·의존 방향」과 「불변 규칙」.
3. 결과는 검증 세션이 `phases/reload/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지. 이 레포에서 테스트 파일에 해당하는 것은 `scripts/hook-scenes.py`다. 구현 세션은 이 파일을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다. 이 레포는 공개돼 있다.
