# Step 3: deny-reset-hard-after-approval

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/deny-patterns.yaml: `reset-hard` 항목의 `reason`
- scripts/hook-scenes.py: `RESET_HARD_BLOCK`(읽기만 한다)

## 의도

- 사용자가 되돌리기를 허락한 뒤에도 에이전트의 강제 리셋은 훅이 막는다. 거절 글이 그때 할 일을 말하지 않으면 에이전트가 다른 명령으로 돌아갈 수 있다. 할 일을 거절 글에 적는다
- 채우는 수용 조건: AC-28
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 기대값에 새 글자 하나를 검증 세션이 더했고, 지금은 막는 장면 열둘이 어긋난다

## 작업

판정 낱말

- 허락한 뒤: 사용자가 버려지는 것을 보고 되돌리라고 말한 뒤. 이때도 에이전트는 강제 리셋을 부르지 않는다

1. `plugins/claude-harness/hooks/deny-patterns.yaml`의 `reset-hard` 항목 `reason`에서 마지막 문장 `꼭 필요하면 사용자가 직접 돌린다.`를 아래 문장으로 바꾼다. 다른 글자는 바꾸지 않는다.

   새 글: `사용자가 되돌리기를 허락했으면 돌릴 명령을 사용자에게 보이고 직접 돌려 달라고 한다.`

2. 같은 일을 하는 다른 명령을 거절 글이나 주석에 적지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `python3 scripts/hook-scenes.py` 가 「어긋남 0」으로 끝난다
- `git diff --numstat HEAD~1` 이 `plugins/claude-harness/hooks/deny-patterns.yaml` 한 파일 1 1이다

## 검증 절차

1. 위 명령을 돌려 결과를 보고에 적는다
2. 커밋 하나로 담는다. push는 하지 않는다

## 금지사항

- 장면의 기대값을 고치지 않는다. 이유: 기대값은 검증 세션의 것이다
