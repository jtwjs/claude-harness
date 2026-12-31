# Step 2: upgrade-committed-canvas

## 읽어야 할 파일

- docs/plans/stale-rules-2026-12-31/DESIGN-DOC.md: 「PR 2」의 「3. `harness-init` 업그레이드 표에 더하는 행」만

## 의도

- 캔버스를 이미 커밋한 레포가 그림을 잃지 않고 git에서 빼게 한다.
- `tdd: false`의 까닭: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). 글만 바뀐다.

## 작업

- `plugins/claude-harness/skills/harness-init/SKILL.md`의 업그레이드 표에서 `.gitignore` 행에 글을 더하고, 「커밋한 캔버스」 행을 더한다. 0절 끝에 「커밋한 캔버스 빼기」를 넣는다. 글자는 설계서 3절 그대로다

## Acceptance Criteria

- `git grep -c '커밋한 캔버스' -- plugins/claude-harness/skills/harness-init/SKILL.md`가 3줄 이상이다(지금 0)
- `design-brief.md`와 `design-reference.md`가 부르는 이름 「커밋한 캔버스」가 이 표에 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌리고 출력을 본다.
2. 결과는 검증 세션이 `phases/stale-rules-canvas/index.json`의 이 step에 적는다.

## 금지사항

- 훅 우회(`--no-verify`) · 요청 범위 밖 수정 금지. 할 일 밖의 규칙 글자를 바꿔야 하면 멈추고 보고한다.
- 새 테스트를 쓰지 않는다(ADR-072).
- `docs/plans/`와 `phases/`의 지난 글은 고치지 않는다. 옛 글자를 셀 때도 뺀다.
- `~/.claude` 아래를 읽거나 고치지 않는다. 설치된 플러그인의 스킬 문서를 읽는 것은 된다.
