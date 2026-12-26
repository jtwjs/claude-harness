# Step 8: keep-user-veto

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-10
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/skills/conductor/references/misses.md

## 의도

- 채우는 수용 조건: AC-10. 지휘가 정한 것을 사용자가 보고 반려하는 자리가 좁아지지 않게 한다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 자리마다 지금 글자를 새 글자로 바꾼다. 지금 글자가 한 번만 있지 않으면 멈추고 알린다

### 자리 1: `plugins/claude-harness/skills/conductor/references/decisions.md`

지금

```text
| PR 없이 지휘가 정한 것 가운데 나중에 뒤집힐 수 있는 것 |
```

바꾼 뒤

```text
| PR 없이 지휘가 정한 것 가운데 나중에 뒤집힐 수 있는 것. 사용자가 보고 반려할 수 있는 「지휘가 정함」은 모두 여기에 든다 |
```

### 자리 2: `plugins/claude-harness/skills/conductor/references/misses.md`

지금

```text
옛 「마지막」 날의 줄이 「기록」에 없으면 그 날짜로 한 줄 적는다
```

바꾼 뒤

```text
원인마다 옛 「마지막」 날의 그 원인 줄이 「기록」에 없으면 그 날짜로 한 줄 적는다
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 뒤 글자가 자리마다 그대로 있다

## 검증 절차

1. 검증 세션이 새 글자를 견준다
2. 결과를 `phases/conductor-ledger/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 장부 명령을 돌리지 않는다. 글만 고친다
