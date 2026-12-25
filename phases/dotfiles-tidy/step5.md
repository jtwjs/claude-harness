# Step 5: remove-seat-dead-code

`tdd: false` 사유: ADR-072. 부르는 곳이 없는 코드만 지운다. 상태판의 시험은 다음 PR이 한다.

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md
- dotfiles/herdr/seat/seat.py에서 `render` · `_phase` · `_COLS` · `_BLOCKED_MARK` · `fmt_tokens`가 나오는 곳(파일을 통째로 읽지 않는다)

## 의도

- 안 불리는 코드를 지운다. 켜져 있는 상태판의 동작은 그대로다.

## 작업

1. `dotfiles/herdr/seat/seat.py`에서 함수 `render`와 메서드 `BoardLoop._phase`(`@staticmethod` 줄 포함)를 지운다.
2. 그래서 쓰는 곳이 없어지는 `_COLS`(위 주석 줄 포함) · `_BLOCKED_MARK` · `fmt_tokens`도 지운다. 지우기 전에 이름마다 grep으로 다른 쓰임이 0인지 본다. 쓰임이 있으면 남기고 알린다.
3. `_ROLE_LABEL` · `_pad` · `fmt_elapsed`는 다른 곳이 쓰니 남긴다. 다른 줄은 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 dotfiles/herdr/seat/seat.py --help` 종료 0
- `git grep -nwE "render|_phase|_COLS|_BLOCKED_MARK|fmt_tokens" -- dotfiles/herdr` 0줄

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지. 테스트가 틀렸다고 보면 이유를 보내고 멈춘다.
- `dotfiles/sync.sh`를 실제 홈에서 돌리지 않는다. `~/.claude` · `~/.agents` · `~/.config` 아래를 고치지 않는다.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 쌓기만 하는 기록(`dotfiles/docs/retro/` · `dotfiles/docs/observations.md` · 지난 ADR)은 고치지 않는다.
