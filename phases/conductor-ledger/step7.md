# Step 7: fix-after-trial

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-9 · AC-10 · AC-17
- plugins/claude-harness/skills/conductor/references/misses.md
- plugins/claude-harness/skills/conductor/references/doorbell.md
- plugins/claude-harness/skills/conductor/SKILL.md
- plugins/claude-harness/skills/conductor/references/session-end.md
- plugins/claude-harness/docs/track-common.md

## 의도

- 채우는 수용 조건: AC-9 · AC-10 · AC-17. 맞대기와 글 시험에서 나온 빠진 말과 어긋난 말을 고친다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 자리마다 지금 글자를 새 글자로 바꾼다. 지금 글자가 그 파일에 한 번만 있는지 먼저 본다. 아니면 멈추고 알린다

### 자리 1: `plugins/claude-harness/skills/conductor/references/misses.md`

지금

```text
표 머리를 여섯 열로 고치고, 옛 횟수 · 마지막 · 상태 값은 지운다. 모르는 칸은 짐작해 채우지 않고 비운다
```

바꾼 뒤

```text
먼저 파일의 사본을 다른 이름으로 둔다. 옛 「마지막」 날의 줄이 「기록」에 없으면 그 날짜로 한 줄 적는다. 그다음 표 머리를 여섯 열로 고치고, 옛 횟수 · 마지막 · 상태 값은 지운다. 모르는 칸은 짐작해 채우지 않고 비운다
```

### 자리 2: `plugins/claude-harness/skills/conductor/references/doorbell.md`

지금

```text
지휘는 설계서나 PR에 안 남는 것이면 정해진 것을
```

바꾼 뒤

```text
지휘는 설계서나 PR에 안 남고 나중에 뒤집힐 수 있는 것이면 정해진 것을
```

### 자리 3: `plugins/claude-harness/skills/conductor/SKILL.md`

지금

```text
일의 차례와 지휘가 정한 것은 장부(`ledger.md`)에
```

바꾼 뒤

```text
일의 차례와, PR 없이 지휘가 정한 것 가운데 나중에 뒤집힐 수 있는 것은 장부(`ledger.md`)에
```

### 자리 4: `plugins/claude-harness/skills/conductor/references/session-end.md`

지금

```text
번호마다 원문 파일의 마지막 묶음을
```

바꾼 뒤

```text
번호마다 원문 파일에서 같은 번호의 마지막 묶음을
```

### 자리 5: `plugins/claude-harness/skills/conductor/references/session-end.md`

지금

```text
   - 끝 보고의 「실은 사실」에 「틀림」이 있으면
```

바꾼 뒤

```text
   - 끝 보고의 「실은 사실」에서 「안 씀」은 할 일이 없다. 「틀림」이 있으면
```

### 자리 6: `plugins/claude-harness/docs/track-common.md`

지금

```text
  - 안 씀: 기댄 결정이 없다. 틀림: 사실이 실제와 달랐다. 썼는데 틀렸으면 틀림이다. 틀림의 근거는 아래 「올릴 것」의 「반대 근거」에 적는다
```

바꾼 뒤

```text
  - 안 씀: 기댄 결정이 없다. 까닭에는 왜 기댈 일이 없었는지 적는다. 틀림: 사실이 실제와 달랐다. 썼는데 틀렸으면 틀림이다. 무엇이 왜 틀렸는지와 근거는 아래 「올릴 것」의 「반대 근거」에 적는다
  - 작업 전체를 두고 적는다. 끝 보고를 여러 번 보냈으면 마지막 것을 쓴다
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 뒤 글자가 자리마다 그대로 있다
- 판정에 적는 것을 말하는 글이 모두 「나중에 뒤집힐 수 있는」 조건을 단다

## 검증 절차

1. 검증 세션이 새 글자를 견준다
2. 결과를 `phases/conductor-ledger/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 장부 명령을 돌리지 않는다. 글만 고친다
