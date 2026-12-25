# Step 7: real-environment

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-12 · AC-13
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「배포와 롤백」 · 「테스트 전략」

## 의도

- 채우는 수용 조건: AC-12 · AC-13. 다 합친 판이 실제 도구에서도 도는지 리뷰 앞에서 본다

## 작업

- 맡는 쪽: 검증 세션. 아래 명령과 출력을 summary에 남긴다. 실제 홈과 켜진 상태판은 건드리지 않는다
- 권고 칸이 깔린 임시 홈에서 이 판을 두 번 받는다. 이어서 되돌린 판을 받아 멈추는 때와 `--first`로 풀리는 것을 본다
- 임시 사본에서 step 3의 네 장면을 커밋된 최종판으로 한 번 더 돌린다
- `python3 dotfiles/herdr/seat/seat.py --help` 종료 0, `git diff --stat origin/main -- dotfiles/herdr/seat` 0줄
- `python3 -m unittest discover -s dotfiles/tests -p 'test_*.py'` 전체를 한 번 돌린다
- 머지 뒤 상태판과 상태줄이 그대로 뜨는지는 사람이 본다(AC-13의 사람이 볼 것). 여기서는 「머지 전이라 못 봄」으로 적는다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 위 명령의 종료 코드와 결과 줄이 summary에 있다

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
