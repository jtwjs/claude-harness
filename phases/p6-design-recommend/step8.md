# Step 8: plan-open-facts-wrong

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/plan.md: 「0. 대상 기능 확인」
- plugins/claude-harness/skills/sdd/references/design.md: 「설계서와 세 장」을 말하는 줄(절 이름이 있는지만 본다)

## 의도

- 채우는 수용 조건: AC-25 — 올리기 전 글 시험이 step 2의 새 줄에서 막힌 두 곳을 메운다. 확인한 사실이 틀려 결정이 바뀔 때의 길이 없었고, 다시 복사하는 명령의 꼴이 그 줄만으로는 안 나왔다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말

- 틀렸다: 확인한 결과가 그 열린 줄이 맞다고 친 것과 달라서, 설계서 「4. 고른 안과 버린 안」의 고른 안이나 이유가 바뀌어야 한다. 결정이 그대로면 틀린 것이 아니라 닫을 수 있는 것이다
- 닫는 때를 가를 수 없다: 닫는 때가 날짜가 아니라 일(예: 「어느 묶음의 계획 앞」)로 적혀 있어 지났는지 알 수 없다

1. `plugins/claude-harness/skills/sdd/references/plan.md` 「0. 대상 기능 확인」에서 `- 관문이 종료 0이면 PRD 「가정」에서`로 시작하는 줄을 아래 줄로 통째로 바꾼다.

   ```markdown
   - 관문이 종료 0이면 PRD 「가정」에서 `- [ ]`로 시작하는 줄(설계서 「확인하면 아는 사실」에서 못 닫아 열어 둔 줄)을 step을 쓰기 전에 모두 내보인다. 없으면 「열린 사실 줄 없음」 한 줄이다. 줄에 적힌 닫는 때가 계획 앞이거나 이미 지났으면 지금 확인한다. 닫는 때가 날짜가 아니라서 지났는지 가를 수 없어도 지금 확인한다. 확인한 것이 설계서의 결정과 맞으면 설계서에서 그 줄을 닫고, 복사 · 견주기 · 지문을 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/design.md` 「설계서와 세 장」대로 다시 한 뒤 계획을 쓴다. 확인해 보니 틀려서 「4. 고른 안과 버린 안」의 고른 안이나 이유가 바뀌어야 하면 계획을 쓰지 않는다. 틀린 줄과 걸리는 결정을 지휘(혼자면 사용자)에게 알리고 그 결정을 다시 받는다. 확인할 길이 없으면 §5 승인의 결정 세 묶음 ①에 `확인 못 함: <줄> · <까닭>`으로 올린다. 닫는 때가 날짜로 적혀 있고 아직 안 온 줄은 내보이기만 한다
   ```

2. 다른 줄은 바꾸지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '계획을 쓰지 않는다' plugins/claude-harness/skills/sdd/references/plan.md` 가 1 이상이고 `grep -c '열린 사실 줄 없음' plugins/claude-harness/skills/sdd/references/plan.md` 가 1이다
- `grep -c 'docs_copy.py --stamp\|다시 복사하고(`docs_copy.py`)' plugins/claude-harness/skills/sdd/references/plan.md` 로 센 수가 이 step 앞보다 1 적다(그 줄의 명령 글자가 가리키는 말로 바뀌었다)
- `git diff --numstat HEAD~1 -- plugins/claude-harness/skills/sdd/references/plan.md` 가 1 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다
- 규칙 파일을 고치지 않는다
- 새 글자가 옆 줄과 부딪히게 읽히면 고치지 않고 시작 전에 알린다
- 커밋은 고친 파일만 경로를 적어 담는다. push하지 않는다
