# Step 5: bump-version

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-log-2027-01-02/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「코드 지도」의 버전 파일 셋
- .claude/rules/non-obvious-patterns.md: local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다

## 의도

- 깔린 곳이 이 변경을 받게 한다. 번호는 지휘가 `next-version.py minor`로 냈다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

- 검증 세션이 한다. 구현 세션에 넘기지 않는다
- `1.35.0`을 `1.36.0`으로 바꾼다: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json`(`plugins`의 것만. 위의 `0.1.0`은 그대로) · `.claude/harness.json`(`harness.version`)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`. typecheck와 build는 이 레포에 없다)
- `git diff --numstat HEAD~1`이 세 파일을 한 줄씩 낸다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 `hook-scenes.py`와 판정 스크립트를 돌리지 않는다
2. `docs/plans/plugin-log-2027-01-02/ARCHITECTURE.md` 「불변 규칙」과 바뀐 줄을 견준다
3. 결과는 검증 세션이 `phases/plugin-log/index.json`의 이 step에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `scripts/hook-scenes.py`는 검증 세션만 고친다
- `dotfiles/**`와 `track_ledger.py`를 고치지 않는다
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외이고, 거기서도 고치지 않는다
- 적힌 새 글자를 다듬지 않는다. 「지금」의 글자가 그 파일에 정확히 한 번 나오지 않으면 멈추고 알린다
