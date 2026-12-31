# Step 6: bump-version

## 읽어야 할 파일

- CLAUDE.md

## 의도

- 깔린 곳이 새 판을 받는다. #442에서 버전 파일을 빠뜨려 PR을 하나 더 냈다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- 1.28.0을 1.29.0(지휘가 준 번호)으로 바꾼다: `.claude-plugin/marketplace.json` · `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude/harness.json`의 `harness.version`
- `kits/README.md`의 kit 태그는 바꾸지 않는다. 이 PR은 `kits/`를 바꾸지 않는다

## Acceptance Criteria

- `git grep -nF '1.28.0' -- . ':!docs/plans' ':!phases' ':!*lock*'`가 0줄(지금 3줄)
- 위 세 파일에 `1.29.0`이 하나씩 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-text/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 이름을 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
