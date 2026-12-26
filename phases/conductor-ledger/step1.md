# Step 1: shrink-ledger-docs

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「장부와 보고」
- plugins/claude-harness/skills/conductor/references/misses.md
- plugins/claude-harness/skills/conductor/references/ledger.md
- plugins/claude-harness/skills/conductor/SKILL.md

## 의도

- 채우는 수용 조건: AC-11. 장부와 실수 기록의 글에서 안 쓰는 절차와 합계를 뺀다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 자리마다 지금 글자를 새 글자로 바꾼다. 다른 글자는 고치지 않는다. 지금 글자가 그 파일에 한 번만 있는지 먼저 본다. 아니면 멈추고 알린다

### 자리 1: `plugins/claude-harness/skills/conductor/references/misses.md`

지운다. 아래 첫 줄부터 마지막 줄까지 모두 30줄이다. 앞뒤 빈 줄은 하나만 남긴다.

첫 줄

```text
## 옛 꼴에서 옮기기
```

마지막 줄

```text
되돌릴 때는 지금 파일을 다른 이름으로 남긴 뒤 사본을 `misses.md`로 되돌린다. 옮긴 뒤에 적은 기록은 사본에 없으니 옮겨 적는다. 플러그인을 이 꼴을 모르는 앞 판으로 되돌리면 원장도 같이 되돌린다. 앞 판은 새 꼴을 못 읽어 「놓친 것 모름」을 보인다. 거꾸로 원장만 옛 꼴로 되돌리면 새 판이 「모름 (원장이 옛 꼴)」을 보인다.
```

### 자리 2: `plugins/claude-harness/skills/conductor/references/misses.md`

지금

```text
「옛 꼴에서 옮기기」를 한다
```

바꾼 뒤

```text
표 머리를 여섯 열로 고치고, 옛 횟수 · 마지막 · 상태 값은 지운다. 모르는 칸은 짐작해 채우지 않고 비운다
```

### 자리 3: `plugins/claude-harness/skills/conductor/references/ledger.md`

지운다. 아래 첫 줄부터 마지막 줄까지 모두 20줄이다. 앞뒤 빈 줄은 하나만 남긴다.

첫 줄

```text
## 실은 사실 세기
```

마지막 줄

```text
- 「씀」이 적다고 그 사실이 필요 없었다고 말하지 않는다. 이 값은 쓰임만 보인다
```

### 자리 4: `plugins/claude-harness/skills/conductor/references/ledger.md`

지운다.

```text
| 끝 보고에서 실은 사실의 쓰임을 받았다(「작업의 끝」 1번) | `add 판정 "실은 사실: 1 씀 · 2 안 씀" --track <트랙>`. 실은 사실이 없던 트랙은 `"실은 사실: 없음"`. 보고에 쓰임이 없으면 적지 않는다 |
```

### 자리 5: `plugins/claude-harness/skills/conductor/references/ledger.md`

지금

```text
판정에는 그 어디에도 안 남는 결정만 적는다. 실은 사실의 쓰임과, 문서가 앞 판정을 뒤집은 것은 아래 표대로, 낸 ADR 번호는
```

바꾼 뒤

```text
판정에는 나중에 뒤집힐 수 있고 그 어디에도 안 남는 결정만 적는다. 문서가 앞 판정을 뒤집은 것은 아래 표대로, 낸 ADR 번호는
```

### 자리 6: `plugins/claude-harness/skills/conductor/SKILL.md`

지운다. 자리 1에서 지운 절을 가리키는 글자다.

```text
 · 실수 원장을 새 꼴로 옮긴다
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
