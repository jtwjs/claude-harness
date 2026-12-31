# Step 3: pipe-exit-code

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「5. `shell-pipe-exit-code`」만

## 의도

- zsh에서 `${PIPESTATUS[0]}`를 보고 실패를 통과로 읽는 일을 막는다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md`와 `.claude/rules/dotfiles-non-obvious-patterns.md`의 그 줄을 설계서 표의 새 글로 바꾼다. 두 파일이 같은 글자여야 한다

## Acceptance Criteria

- `git grep -c 'pipestatus\[1\]' -- .claude/rules plugins/claude-harness/templates`에 두 파일이 나온다(지금 0)
- `zsh -c 'false | true; echo "[${pipestatus[1]}]"'`가 `[1]`, `bash -c 'false | true; echo "[${PIPESTATUS[0]}]"'`가 `[1]`

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-text/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
