# Step 4: remind-checklist-and-order

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-14
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「장부와 보고」
- plugins/claude-harness/skills/conductor/scripts/track_ledger.py

## 의도

- 채우는 수용 조건: AC-14. 트랙을 열고 끝낼 때 늘 부르는 명령이 체크리스트와 순서 파일을 알린다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 자리마다 지금 글자를 새 글자로 바꾼다. 다른 글자는 고치지 않는다. 지금 글자가 그 파일에 한 번만 있는지 먼저 본다. 아니면 멈추고 알린다
- 파일 이름 · 명령 인자 · 종료 코드 · 장부 줄의 꼴은 바꾸지 않는다. 체크리스트와 순서 파일을 읽는 코드는 넣지 않는다

### 자리 1: `plugins/claude-harness/skills/conductor/scripts/track_ledger.py`

지금

```text
out.append((None, "올림 대기 · 이어진 트랙에 알림 · 트랙 칸 닫기"))
```

바꾼 뒤

```text
out.append((None, "올림 대기 · 이어진 트랙에 알림 · 트랙 칸 닫기 · 순서 파일"))
```

### 자리 2: `plugins/claude-harness/skills/conductor/scripts/track_ledger.py`

지금

```text
        print("레포를 안 적어 PR은 모름으로 보인다 (--link owner/repo)")
    return 0
```

바꾼 뒤

```text
        print("레포를 안 적어 PR은 모름으로 보인다 (--link owner/repo)")
    if a.kind == "트랙":
        print("체크리스트 · 순서 파일에 올렸는지 볼 것")
    return 0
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
- 장부 명령을 돌려 봐야 하면 설정을 `CLAUDE_CONDUCTOR_CONFIG`로 따로 준다. 안 주면 실제 장부에 쓴다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
