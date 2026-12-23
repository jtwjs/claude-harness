# Step 6: reviewer-eight

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-4 · AC-24
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「가. 추천과 설계」의 설계 검토자 줄 · 열린 사실 줄
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 · 에이전트 글을 고칠 때의 작성 기준)
- plugins/claude-harness/agents/design-reviewer.md: 「확정 전」 절 전체
- plugins/claude-harness/skills/sdd/references/design.md: 「7. 대안 비교」와 「물러선 곳」을 말하는 줄(step 5가 넣었다)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-24 — 설계 검토자의 「확정 전」이 빠진 물러선 곳 · 정상으로 적은 0 · 열린 사실 줄에 기대는 결정을 질문으로 내게 한다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말 (이 step의 새 글자가 쓰는 낱말의 뜻이다. 새 글자가 이 뜻과 다르게 읽히면 멈추고 알린다)

- 빠진 물러선 곳: 「7. 대안 비교」의 표 하나에서, 「구조에 맞나」 칸의 글이 고른 안보다 낫다고 말하는 안이 있는데 그 표의 「물러선 곳」 줄이 없거나 「없음」이다. 표가 없는 결정은 해당 없다
- 정상으로 적은 0: 수용 조건 한 줄의 Then 칸 전체가 0건 · 빈 값 · 「없음」 · 「모름」처럼 못 한 결과만으로 통과가 되는데, 그것이 정상인 까닭이 그 줄에도 「8. 상황별 동작」에도 없다. Then에 무엇이 있어야 한다는 조건이 같이 있으면 해당 없다
- 열린 줄: 「추정 모음」에서 `- [ ]`로 시작하는 줄

1. `plugins/claude-harness/agents/design-reviewer.md` 「확정 전」 2번의 `2. 아래 여섯을 찾는다.`를 `2. 아래 여덟을 찾는다.`로 바꾼다.

2. 같은 목록의 「숨은 전제」 줄을 바꾼다.

   지금: `- 숨은 전제: 맞다고 치고 쓴 것인데 가정으로 적혀 있지 않다`

   새 글: `- 숨은 전제: 맞다고 치고 쓴 것인데 가정으로 적혀 있지 않다. 「4. 고른 안과 버린 안」의 줄이 「추정 모음」의 열린 줄(`- [ ]`)에 기대는 것도 낸다. 그 줄이 틀리면 고른 안이나 이유가 바뀌는 때다. 질문에 그 열린 줄과 기대는 결정을 같이 적는다`

3. 같은 목록의 끝(「이미 정한 것과 다름」 줄 아래)에 아래 두 줄을 더한다.

   ```markdown
   - 빠진 물러선 곳: 「7. 대안 비교」의 표에서 「구조에 맞나」 칸의 글이 고른 안보다 낫다고 말하는 안이 있는데, 그 표의 「물러선 곳」 줄이 없거나 「없음」이다. 표가 없는 결정은 내지 않는다
   - 정상으로 적은 0: 수용 조건의 Then 칸 전체가 0건 · 빈 값 · 「없음」 · 「모름」처럼 못 한 결과만으로 통과가 되는데, 그것이 정상인 까닭이 그 줄에도 「8. 상황별 동작」에도 없다. Then에 무엇이 있어야 한다는 조건이 같이 있으면 내지 않는다
   ```

4. `grep -rn 'design-reviewer' plugins/ README.md --include='*.md'` 로 「확정 전」이 찾는 것의 수(「여섯」)나 이름을 따로 적은 줄을 찾는다. `plugins/claude-harness/skills/sdd/references/design.md`의 「아래 여섯 중 하나라도 정한 줄이 있으면 부른다」는 부르는 기준의 수라 다른 것이다. 그대로 둔다. 찾는 것의 수나 이름을 적은 줄이 있으면 같은 step에서 여덟에 맞게 고치고 끝 메시지에 `파일:줄`을 적는다. 없으면 「없음」이라고 적는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다(`.claude/harness.json`의 `verify.test`)
- `grep -c '아래 여덟을 찾는다' plugins/claude-harness/agents/design-reviewer.md` 가 1이고 `grep -c '아래 여섯을 찾는다' plugins/claude-harness/agents/design-reviewer.md` 가 0이다
- `grep -c '^   - 빠진 물러선 곳\|^   - 정상으로 적은 0' plugins/claude-harness/agents/design-reviewer.md` 가 2다
- `grep -c '열린 줄' plugins/claude-harness/agents/design-reviewer.md` 가 1 이상이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다. 옆 줄의 글투나 꼴을 다듬지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/**`)을 고치지 않는다
- 새 글자는 「작업」에 적힌 그대로 넣는다. 글자를 바꿔야 풀리는 문제를 보면 고치지 않고 검증 세션에 알린다
- 「판정 낱말」의 낱말을 쓰는 다른 줄이 옛 뜻으로 남은 것을 보면 고치지 않고 끝 메시지에 `파일:줄`로 알린다
- 커밋은 이 step에서 고친 파일만 경로를 적어 담는다. push하지 않는다
