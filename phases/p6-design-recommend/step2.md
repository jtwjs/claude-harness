# Step 2: plan-old-and-open-facts

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-25
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「가. 추천과 설계」의 계획 글 줄 · 열린 사실 줄
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 · 에이전트 글을 고칠 때의 작성 기준)
- plugins/claude-harness/skills/sdd/references/plan.md: 「0. 대상 기능 확인」 · 「3. Step 분해 원칙」 · 「5. 마무리」

## 의도

- 채우는 수용 조건: AC-5 · AC-25 — 계획이 옛것을 지우는 step을 넣고, 시작할 때 남은 열린 사실 줄을 내보이게 한다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말 (이 step의 새 글자가 쓰는 낱말의 뜻이다. 새 글자가 이 뜻과 다르게 읽히면 멈추고 알린다)

- 옆에 둔다: 같은 일을 하는 새것을 만들었는데 그 phase의 마지막 step 뒤에도 옛것이 레포에 남는다. 호출하는 곳이나 가리키는 글이 없어도 남아 있으면 센다. 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 세지 않는다
- 열린 사실 줄: PRD 「가정」에서 `- [ ]`로 시작하는 줄. 설계서 「추정 모음」의 「확인하면 아는 사실」에서 못 닫아 복사된 줄이다. `- [ ]` 없이 `→`가 든 줄(만들어 봐야 아는 것)은 아니다
- 닫는 때가 지났다: 그 줄에 적힌 「닫는 때」가 계획 앞이거나 오늘보다 앞이다

1. `plugins/claude-harness/skills/sdd/references/plan.md` 「0. 대상 기능 확인」에서 `- `task` slug는 세션이 정한다`로 시작하는 줄 바로 위에 아래 한 줄을 더한다.

   ```markdown
   - 관문이 종료 0이면 PRD 「가정」에서 `- [ ]`로 시작하는 줄(설계서 「확인하면 아는 사실」에서 못 닫아 열어 둔 줄)을 step을 쓰기 전에 모두 내보인다. 없으면 「열린 사실 줄 없음」 한 줄이다. 줄에 적힌 닫는 때가 계획 앞이거나 이미 지났으면 지금 확인해 설계서에서 닫고, 다시 복사하고(`docs_copy.py`) 세 장을 견준 뒤 지문(`--stamp`)을 적고 나서 계획을 쓴다. 확인할 길이 없으면 §5 승인의 결정 세 묶음 ①에 `확인 못 함: <줄> · <까닭>`으로 올린다. 닫는 때가 아직 안 온 줄은 내보이기만 한다
   ```

2. 같은 파일 「3. Step 분해 원칙」에서 `- **넓은 리팩터(이름 · 타입을 레포 전체에서 바꾸기)는 확장 → 옮기기 → 수축**`으로 시작하는 줄 바로 아래에 아래 한 줄을 더한다.

   ```markdown
   - **옛것을 지우는 step**: 같은 일을 하는 새것을 옛것 옆에 두는 설계면, 옛것을 지우는 step을 같은 phase에 넣는다. 「옆에 둔다」는 이 phase의 마지막 step 뒤에도 옛것이 레포에 남는 것이다. 호출하는 곳이나 가리키는 글이 없어도 남아 있으면 센다. 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR)은 세지 않는다. 같은 phase에 못 넣으면 §5 승인의 결정 세 묶음 ③에 `옛것 남김: <무엇> · <이유>` 한 줄을 올린다. 다른 PR에서 지우기로 했으면 이유에 그 PR을 적는다. 위 넓은 리팩터의 수축 step이 있으면 이 줄은 채워진 것이다
   ```

3. 다른 줄은 바꾸지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다(`.claude/harness.json`의 `verify.test`)
- `grep -c '옛것 남김: ' plugins/claude-harness/skills/sdd/references/plan.md` 가 1이다
- `grep -c '열린 사실 줄 없음' plugins/claude-harness/skills/sdd/references/plan.md` 가 1이다
- `git diff --numstat HEAD~1 -- plugins/claude-harness/skills/sdd/references/plan.md` 의 첫 열이 2, 둘째 열이 0이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다. 옆 줄의 글투나 꼴을 다듬지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/**`)을 고치지 않는다
- 새 글자는 「작업」에 적힌 그대로 넣는다. 글자를 바꿔야 풀리는 문제를 보면 고치지 않고 검증 세션에 알린다
- 「판정 낱말」의 낱말을 쓰는 다른 줄이 옛 뜻으로 남은 것을 보면 고치지 않고 끝 메시지에 `파일:줄`로 알린다
- 커밋은 이 step에서 고친 파일만 경로를 적어 담는다. push하지 않는다
