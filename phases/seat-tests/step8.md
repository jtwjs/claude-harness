# Step 8: review-fixes

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/dotfiles-tidy-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-5
- dotfiles/herdr/seat/HERDR-CHECK.md 5행 · scripts/local-verify.sh의 시험을 부르는 줄

## 의도

- 채우는 수용 조건: AC-12. 새 세션 리뷰 1회차의 지적을 고친다

## 작업

- `dotfiles/herdr/seat/HERDR-CHECK.md` 5행을 줄째로 바꾼다. 다른 줄은 그대로다
  - 지금: 「herdr를 업데이트할 때 한 번 돈다. 자동 테스트가 없어서(ADR-072), herdr 기능에 기대는 동작만 여기서 손으로 본다.」
  - 새 글: 「herdr를 업데이트할 때 한 번 돈다. 자동 테스트(`dotfiles/tests/test_seat.py`)는 가짜 herdr로 돌아서, 진짜 herdr 기능에 기대는 동작은 여기서 손으로 본다.」
- `scripts/local-verify.sh`: 상태판 시험을 부르는 줄을 `env -u SEAT_UNDER_TEST python3 -m unittest …`로 바꾼다. 셸에 그 변수가 남아 있으면 레포의 `seat.py`가 아닌 파일을 시험하고 통과할 수 있다. 까닭을 짧은 주석 한 줄로 적는다
- `tdd: false` 사유: ADR-072. 글과 검사 스크립트다

## Acceptance Criteria

- `verify.typecheck`와 `verify.build`는 이 레포에 없다
- `verify.test`(`bash scripts/syntax-check.sh`) 통과. 검증 세션이 판정한다
- 바뀐 파일은 위 둘뿐이다. `dotfiles/herdr/seat/seat.py`는 그대로다
- 검증 세션이 step 3의 네 장면을 다시 돌리고, `SEAT_UNDER_TEST`를 멀쩡한 사본으로 둔 채 레포의 상태판이 고장 난 장면이 종료 1인지 본다

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. ARCHITECTURE의 경계 규칙과 `.claude/rules/`에 대 본다.
3. 결과는 검증 세션이 `phases/seat-tests/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 세션) 금지.
- 사람 이름 · 홈 절대 경로 · 실제 노트나 설정의 글을 레포에 쓰지 않는다.
