# Step 5: explain-new-reminder

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-9 · AC-14
- plugins/claude-harness/skills/conductor/references/ledger.md

## 의도

- 채우는 수용 조건: AC-9 · AC-14. 알림이 말하는 두 낱말을 지휘 글이 설명하게 한다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)

### 자리 1: `plugins/claude-harness/skills/conductor/references/ledger.md`

지금

```text
없으면 PR과 할 일을 확인하지 못한다 |
```

바꾼 뒤

```text
없으면 PR과 할 일을 확인하지 못한다. 명령이 보라고 하는 체크리스트(할 일을 사용자에게 보이는 목록)와 순서 파일(트랙의 차례를 적은 파일)은 지휘 자리 문서가 정한 것이다. 안 쓰는 자리면 넘어간다 |
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 뒤 글자가 그대로 있고, 표의 칸 수가 앞과 같다

## 검증 절차

1. 검증 세션이 새 글자를 견준다
2. 결과를 `phases/conductor-ledger/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 장부 명령을 돌리지 않는다. 글만 고친다
