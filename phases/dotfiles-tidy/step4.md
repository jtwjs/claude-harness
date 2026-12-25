# Step 4: remove-daily-hub

`tdd: false` 사유: ADR-072. 지우기만 한다.

## 읽어야 할 파일

- CLAUDE.md · dotfiles/CLAUDE.md · dotfiles/sync.sh의 `EXTRA_FILES`가 나오는 줄 · dotfiles/README.md

## 의도

- 접은 하루 마감 페이지를 치운다(사용자, 2026-12-26).

## 작업

1. `git rm -r scripts/daily-hub dotfiles/claude/bin/daily-hub dotfiles/claude/daily-hub.json`
2. `dotfiles/sync.sh`: `EXTRA_FILES`에서 `bin/daily-hub`와 `daily-hub.json`을 빼고 주석을 남은 것에 맞춘다(`# settings.json 이 부르는 훅`). `chmod +x "$C/bin/daily-hub"` 줄을 지운다. 이미 깔린 파일을 지우는 코드는 넣지 않는다.
3. `dotfiles/sync.sh`의 스킬 알림 글 「내용이 달라 그대로 둡니다」를 「내용이 다르거나 못 읽어 그대로 둡니다」로 고친다. 못 읽은 사본에도 나오는 글이라 까닭을 맞춘다(step 2 판정에서 찾음).
4. `dotfiles/README.md`: 표의 `daily-hub` 행을 지운다. 빠른 시작 앞 문장의 「상태줄 3줄째와 `daily-hub`는」을 「상태줄 3줄째는」으로 고친다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -nE "daily-hub|daily_hub|하루 마감" -- . ':!phases'` 0줄

## 검증 절차

1. 구현 세션은 `bash scripts/syntax-check.sh`만 돌린다. `dotfiles/tests/`와 판정 스크립트는 검증 세션이 돌린다.
2. 결과는 검증 세션이 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`dotfiles/tests/**`) 수정 금지. 테스트가 틀렸다고 보면 이유를 보내고 멈춘다.
- `dotfiles/sync.sh`를 실제 홈에서 돌리지 않는다. `~/.claude` · `~/.agents` · `~/.config` 아래를 고치지 않는다.
- 새 테스트를 쓰지 않는다(ADR-072). 버전 파일 셋은 고치지 않는다(검증 세션이 PR 직전에 한다).
- 공개 레포다. 사람 이름 · 홈 절대 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 쌓기만 하는 기록(`dotfiles/docs/retro/` · `dotfiles/docs/observations.md` · 지난 ADR)은 고치지 않는다.
