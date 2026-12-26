# Step 3: move-hidden-findings-and-seat-line

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「장부와 보고」
- plugins/claude-harness/skills/sdd/references/review.md
- plugins/claude-harness/skills/conductor/references/seat.md
- plugins/claude-harness/skills/conductor/references/session-end.md
- plugins/claude-harness/skills/sdd/references/design.md

## 의도

- 채우는 수용 조건: AC-10. 원문 파일의 새 자리를 정본 글에 적고, 시작 알림에서 빠질 줄을 글에서도 뺀다. 원문 파일의 자리를 말하는 다른 글(`session-end.md`)은 step 2에서 바뀐다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 자리마다 지금 글자를 새 글자로 바꾼다. 다른 글자는 고치지 않는다. 지금 글자가 그 파일에 한 번만 있는지 먼저 본다. 아니면 멈추고 알린다
- `review.md`에 옛 자리도 읽으라는 말은 넣지 않는다(지휘, 2026-12-26)

### 자리 1: `plugins/claude-harness/skills/sdd/references/review.md`

지금

```text
원문 파일은 git 공용 폴더(`git rev-parse --git-common-dir`, 출력이 상대 경로면 명령을 돌린 폴더 기준이다) 아래 `claude-harness/hidden-findings/<지금 브랜치 이름의 / 를 - 로 바꾼 것>.md`이고 커밋되지 않는다.
```

바꾼 뒤

```text
원문 파일은 레포 밖의 `~/.local/share/claude-harness/hidden-findings/<레포>/<지금 브랜치 이름의 / 를 - 로 바꾼 것>.md`다. `<레포>`는 원래 레포 폴더의 이름이다: `basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"`. 워크트리에서도 같은 값이 나온다.
```

### 자리 2: `plugins/claude-harness/skills/conductor/references/seat.md`

지금

```text
레포마다 트랙 한 줄과 열린 지휘 이슈를 넣는다
```

바꾼 뒤

```text
레포마다 트랙 한 줄을 넣는다
```

### 자리 3: `plugins/claude-harness/skills/conductor/references/session-end.md`

지금

```text
묶음이 없는 번호가 있거나 회차 기록을 못 읽으면, `done`은 그대로 부르되
```

바꾼 뒤

```text
묶음이 없는 번호가 있거나 회차 기록을 못 읽으면, 있는 묶음은 베끼고 `done`은 그대로 부르되
```

### 자리 4: `plugins/claude-harness/skills/sdd/references/design.md`

지운다. 앞 빈칸까지 지운다.

```text
 지휘는 이 번호로 사실이 결정에 쓰였는지 대조한다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 뒤 글자가 자리마다 그대로 있고, 지금 글자는 남지 않는다
- `git diff --name-only`에 위 파일만 나온다

## 검증 절차

1. 검증 세션이 새 글자를 견주고 위 명령을 돌린다
2. 결과를 `phases/conductor-ledger/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/`)은 고치지 않는다
- 장부 명령을 돌리지 않는다. 글만 고친다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
