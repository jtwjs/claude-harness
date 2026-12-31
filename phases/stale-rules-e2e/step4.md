# Step 4: bump-version

## 읽어야 할 파일

- .claude/harness.json

## 의도

- 플러그인이 바뀐 PR이 버전을 같이 올린다. 안 올리면 설치한 곳이 새 글을 받지 못한다.
- `tdd: false`의 까닭: 이 레포는 step을 모두 `tdd: false`로 돈다(ADR-072). 버전 글자만 바뀐다.

## 작업

- `.claude-plugin/marketplace.json` · `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude/harness.json`의 1.30.0을 1.31.0으로 바꾼다(번호는 지휘가 줬다)

## Acceptance Criteria

- 세 파일에 `1.31.0`이 한 줄씩 있고 `1.30.0`은 0줄이다
- `bash scripts/syntax-check.sh` 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다. 구현 세션은 테스트(`pnpm test` · `pnpm test:e2e` · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 서식 검사는 돌려도 된다. kit은 Node 24로 돌린다: `PATH="$HOME/.nvm/versions/node/v24.22.3/bin:$PATH"`
2. 결과는 검증 세션이 `phases/stale-rules-e2e/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 검증 세션에 알린다.
- 구현 세션은 테스트 파일(`*.test.*` · `*.spec.*`)을 고치지 않는다.
- `docs/plans/`와 `phases/`의 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
