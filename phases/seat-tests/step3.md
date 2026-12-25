# Step 3: local-verify-seat-tests

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」의 `scripts/local-verify.sh` · 「상세 설계」의 「머지 전 검사」
- PRD 「결정」의 「머지 전 실행」 줄(사용자가 고른 결정)
- .claude/rules/dotfiles-non-obvious-patterns.md의 「[셸 · 검증]」 줄
- plugins/claude-harness/scripts/base-branch.sh(부르기만 한다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-12. 상태판을 바꾼 PR이 시험 없이 머지되지 않게 하고, 상관없는 PR은 기다리지 않게 한다

## 작업

- 바꿀 파일: `scripts/local-verify.sh`
- 자리: `python3 scripts/hook-scenes.py` 바로 뒤, 공용 스크립트를 `exec`하는 줄 앞
- 차례
  1. `bash plugins/claude-harness/scripts/base-branch.sh "$ROOT"`로 기준 이름을 얻는다. 실패하거나 비면 시험을 돌린다
  2. `origin/<이름>`이 있으면 그것을, 없으면 `<이름>`을 기준으로 쓴다. 둘 다 없으면 시험을 돌린다
  3. `git diff --quiet --no-renames "<기준>...HEAD" -- dotfiles/herdr/seat dotfiles/tests/test_seat.py scripts/local-verify.sh`. 종료 0만 「안 바뀜」이다. 1과 그 밖의 값은 모두 시험을 돌린다
  4. 안 바뀌었으면 `상태판이 안 바뀌어 시험을 건너뜀` 한 줄을 표준 출력에 낸다
  5. 돌릴 때는 `python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py'`다. 실패하면 종료 1이고 공용 스크립트를 부르지 않는다
- `set -euo pipefail` 아래다. 종료 1을 내는 견주기와 실패할 수 있는 기준 찾기가 스크립트를 조용히 끝내지 않게 `if`나 `||`로 받는다
- 머리 주석의 하는 일과 종료 코드 설명을 새 차례에 맞춘다
- `tdd: false` 사유: ADR-072. 이 스크립트의 시험은 상태판 시험의 예외에 들지 않아, 검증 세션이 임시 사본에서 돌려 확인한다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 검증 세션이 원격 없는 임시 사본과 가짜 `gh`로 네 장면을 돌린다: 상태판이 바뀜 + 시험 실패 → 종료 1, 가짜 `gh` 호출 0 · 안 바뀜 → 건너뜀 한 줄, 시험을 부르지 않음 · 기준 없음 + 시험 실패 → 종료 1 · 바뀜 + 시험 통과 → 공용 스크립트까지 간다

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
