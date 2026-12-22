# Step 12: approval-slot-name

## 읽어야 할 파일

- CLAUDE.md
- phases/wf-flow/step6.md 「A. 계획 승인 화면」(칸 이름이 바뀐 자리)
- plugins/claude-harness/skills/sdd/references/plan.md §5 5번(지금 칸 이름과 세 묶음)

## 의도

- step 6이 계획 승인의 칸 「스스로 정한 것」을 「결정 세 묶음」으로 바꿨는데, 그 칸 이름을 따로 적은 두 줄이 옛 이름으로 남았다(올리기 전 글 시험에서 계획 글 독자가 짚음). 두 줄을 새 칸 이름에 맞춘다
- 채우는 수용 조건: AC-10(계획 승인 화면의 결정 세 묶음이 글끼리 맞는다)

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 규칙 · 기준 글을 고치는 step이다. 아래 「새 글자」를 그대로 넣는다. 「지금」 글자가 파일에 정확히 1번 없으면 blocked로 멈춘다
- 이 step에서 쓰는 낱말의 뜻: 「결정 세 묶음」은 plan.md §5 5번의 칸이고, 「③」은 그 셋째 묶음(스스로 정하고 알리는 기술 선택)이다

**A. `plugins/claude-harness/skills/sdd/references/review.md` 「규칙 판정」** — 줄 안의 한 구절만 바꾼다

```
지금:   안 고치면 계획 승인의 「스스로 정한 것」에 한 줄 쓴다.
새 글자: 안 고치면 계획 승인의 「규칙 판정의 어김」에 한 줄 쓴다.
```

**B. `plugins/claude-harness/skills/sdd/references/flow.md` 표의 계획 행** — 둘째 칸만 바꾼다

```
지금:   | 계획 | 스스로 정한 것 | 검증 세션 | 계획 승인을 보는 쪽 · PR 본문 「결정 기록」 |
새 글자: | 계획 | 결정 세 묶음 | 검증 세션 | 계획 승인을 보는 쪽 · PR 본문 「결정 기록」 |
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `grep -rn '스스로 정한 것' plugins/claude-harness/skills/sdd` 0줄
- `grep -c '「규칙 판정의 어김」에 한 줄 쓴다' plugins/claude-harness/skills/sdd/references/review.md` 1 · `grep -c '| 계획 | 결정 세 묶음 |' plugins/claude-harness/skills/sdd/references/flow.md` 1
- `git diff --numstat <넘김 기준>..HEAD`가 두 파일 · 파일마다 1 · 1

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- step 2~9의 금지사항과 같다. 위 두 곳 밖의 글자는 바꾸지 않는다.
