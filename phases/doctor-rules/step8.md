# Step 8: fix-after-text-test

올리기 전 글 시험(맞대기 둘 · 따라 하기 열넷)에서 나온 것을 고친다.

## 읽어야 할 파일

- 아래 「작업」에 나온 파일의 그 줄 둘레

## 의도

- 채우는 수용 조건: AC-13 · AC-14 · AC-16. 빠진 뜻을 되살리고, 읽는 세션이 막히거나 갈리던 곳을 정한다
- 머지 가드의 조건과 범위는 바뀌지 않는다. 트랙이 직접 머지하는 조건은 옛 글로 되돌아간다(PR 본문의 판정이 「충족」)
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

아래 글자대로만 바꾼다. 「지금」은 그 파일에 한 번만 나온다. 뜻이 이상하면 고치지 말고 묻는다.

1. `plugins/claude-harness/agents/feature-builder.md`
   - 지금: 「언제 · 몇 번 부르는지에 따라 결과가 달라지면 바깥일이다(현재 시각 · 난수 · 저장 · 외부 호출). 아니면 계산이다.」
   - 새: 「언제 · 몇 번 부르는지에 따라 결과가 달라지거나 함수 밖에 흔적이 남으면 바깥일이다(현재 시각 · 난수 · 저장 · 외부 호출 · 로그 · 전역 값 읽기와 바꾸기). 아니면 계산이다.」

2. `plugins/claude-harness/agents/feature-builder.md`
   - 지금: 「바꿔야 하면 새 값을 만든다. 엔티티처럼 상태를 바꾸는 것이 일인 객체는 `.claude/rules/`를 따른다.」
   - 새: 「안쪽에 든 값도 같다. 바꿔야 하면 새 값을 만든다. 엔티티처럼 상태를 바꾸는 것이 일인 객체는 `.claude/rules/`를 따르고, 규칙에 없으면 기존 코드를 따른다.」

3. `plugins/claude-harness/agents/test-writer.md`
   - 지금: 「케이스를 억지로 짜지 말고 **보고에 적는다**」
   - 새: 「목 없이 쓸 수 있는 케이스는 쓴다. 남은 케이스는 억지로 짜지 말고 **보고의 「인계 대상」에 적는다**」

4. `plugins/claude-harness/docs/merge-conditions.md`
   - 지금: 「여기의 「충족」만으로는 위 여섯을 다 채운 것이 아니다.」
   - 새: 「트랙은 이 판정이 「충족」일 때만 직접 머지한다. 리뷰를 안 돌렸거나 「못 본 것」에 확인 필요가 남았으면 「충족」이 아니다. 여기의 「충족」만으로는 위 여섯을 다 채운 것이 아니다.」

5. `plugins/claude-harness/skills/conductor/references/decisions.md`
   - 지금: 「`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`의 조건을 모두 채우고 그 글의 「체크리스트의 지적」에도 걸리지 않으면 트랙이」
   - 새: 「`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md`의 조건을 모두 채우고, 그 글의 「예외」가 막는 남은 지적이 없고, PR 본문의 판정이 「충족」이면 트랙이」

6. `plugins/claude-harness/skills/conductor/references/decisions.md`
   - 지금: 「리뷰 체크리스트의 결과 표에 🟡 이상(확인 필요 포함)이 남았으면 채팅 답을 먼저 받는다(위 「트랙이 머지」)」
   - 새: 「남은 지적이 있으면 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」대로 채팅 답을 먼저 받는다」

7. `plugins/claude-harness/docs/track-common.md`
   - 지금: 「의 조건을 모두 채우고 그 글의 「체크리스트의 지적」에도 걸리지 않으면 직접 머지하고」
   - 새: 「의 조건을 모두 채우고, 그 글의 「예외」가 막는 남은 지적이 없고, PR 본문의 판정이 「충족」이면 직접 머지하고」

8. `plugins/claude-harness/docs/track-common.md`
   - 지금: 「(`conductor` §1 「트랙이 머지」의 조건을 하나라도 못 채웠을 때)」
   - 새: 「(`conductor` §1 「트랙이 머지」대로 직접 머지하지 못할 때. 조건은 다 채웠고 지적만 남은 때도 든다)」

9. `plugins/claude-harness/docs/track-common.md`
   - 지금: 「리뷰 체크리스트의 결과 표에 🟡 이상(확인 필요 포함)이 남았으면 채팅 답을 먼저 받는다(위 「진행 방식」 머지 줄)」
   - 새: 「남은 지적이 있으면 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」대로 채팅 답을 먼저 받는다」

10. `plugins/claude-harness/docs/track-common.md`
   - 지금: 「돌리지 않았으면 「안 돌림」)을 한 줄로 따로 적는다.」
   - 새: 「돌리지 않았으면 「안 돌림」)을 한 줄로 따로 적는다. 리뷰 체크를 끈 레포면 새 세션 리뷰에 남은 최고 등급도 같이 적는다.」

11. `plugins/claude-harness/skills/conductor/SKILL.md`
   - 지금: 「자동 머지 조건을 채운 PR은 트랙이 머지하고,」
   - 새: 「자동 머지 조건을 채우고 예외에 걸리지 않은 PR은 트랙이 머지하고,」

12. `plugins/claude-harness/skills/conductor/SKILL.md`
   - 지금: 「카드의 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`에 있다.」
   - 새: 「카드의 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`에 있다. 지적이 남아 채팅 답을 먼저 받을 때는 PR 본문의 안 고친 지적 줄도 붙인다. 머지하라는 답이 아니면 머지 명령을 부르지 않고 그 답을 트랙에 넘긴다.」

13. `plugins/claude-harness/skills/pr-write/SKILL.md`
   - 지금: 「의 조건을 모두 채우고 그 글의 「체크리스트의 지적」에도 걸리지 않을 때만 직접 머지한다」
   - 새: 「의 조건을 모두 채우고, 그 글의 「예외」가 막는 남은 지적이 없고, 위 판정이 「충족」일 때만 직접 머지한다」

14. `plugins/claude-harness/skills/sdd/SKILL.md`
   - 지금: 「Readiness 채점에 ❌가 없거나 남긴 까닭이 적혀 있다 |」
   - 새: 「Readiness 채점에 ❌가 없거나 남긴 까닭이 적혀 있다. 크기가 「작다」면 수용 조건을 적어 보인 것으로 끝난다 |」

15. `plugins/claude-harness/skills/sdd/SKILL.md`
   - 지금: 「설계 완료 기준에서 Readiness 채점 결과를 보고하고 멈춘다.」
   - 새: 「설계 완료 기준에서 Readiness 채점 결과(크기가 「작다」면 수용 조건)를 보고하고 멈춘다.」

16. `plugins/claude-harness/skills/sdd/SKILL.md`
   - 지금: 「리뷰만 시켰으면 지적을 보고하고 멈춘다. 고치는 것은 사용자가 시켰을 때만 한다.」
   - 새: 「리뷰만 시켰으면 지적을 보고하고 멈춘다. 고치기 · 커밋 · push는 사용자가 시켰을 때만 한다. push하지 않으면 `review.md` 「push를 마무리 멈춤 뒤에 하는 때」처럼 한 번만 부른다. 안 고친 이유에는 「리뷰만 시킴」을 쓰고, 보고하면 리뷰가 끝난 것이다. PR 본문에 적으라는 결과도 보고에 적고, 올리기 전 글 시험은 하지 않는다.」

17. `plugins/claude-harness/skills/sdd/references/review.md`
   - 지금: 「규칙마다 한 줄이고 `text`에 규칙 id를 쓴다. 「다시 판정」이 이 id를 읽는다.」
   - 새: 「규칙마다 한 줄이고 `text`에 규칙 id를 쓴다. 「다시 판정」이 이 id를 읽는다. 공개 레포의 보안 규칙이면 고쳤든 안 고쳤든 id 대신 「회차 기록」의 가린 줄로 쓴다.」

18. `plugins/claude-harness/skills/sdd/references/review.md`
   - 지금: 「없는 칸은 「없음」으로 쓴다. 있는 묶음은 고치지 않는다.」
   - 새: 「없는 칸은 「없음」으로 쓴다. 규칙 판정에서 나온 지적이면 `- 지적:`에 「규칙 판정」과 규칙 id도 적는다. 있는 묶음은 고치지 않는다.」

19. `plugins/claude-harness/skills/sdd/references/review.md`
   - 지금: 「가린 지적을 고치는 step 파일과 커밋 메시지에는 `보안 지적 <번호>`와 고칠 파일만 쓴다.」
   - 새: 「가린 지적을 고치는 step 파일 · 커밋 메시지 · 테스트 이름 · `index.json`의 `summary`와 `error_message`에는 `보안 지적 <번호>`와 고칠 파일만 쓴다.」

20. `plugins/claude-harness/skills/sdd/references/review.md`
   - 지금: 「가린 지적이면 규칙과 자리를 쓰지 않고 `다시 판정: 보안 지적 <번호> 어김`과」
   - 새: 「공개 레포의 보안 규칙이면 앞에서 안 가렸어도 지금 가린다. 규칙과 자리를 쓰지 않고 `다시 판정: 보안 지적 <번호> 어김`과」

21. `plugins/claude-harness/skills/sdd/references/review.md`
   - 지금: 「통과: 사용자가 원문을 보고 정했다`만 쓴다.」
   - 새: 「통과: 사용자가 원문을 보고 정했다`만 쓴다. 이번에 나온 어김을 원문 파일에 같은 번호의 새 묶음으로 덧붙이고, 안 고친 보안 지적 개수에 더한다.」

22. `plugins/claude-harness/skills/sdd/references/review-criteria.md`
   - 지금: 「결정이 옳은지는 따지지 않는다」
   - 새: 「조건 · 기한 · 예외가 달라진 것도 다른 일이다. 결정이 옳은지는 따지지 않는다. 가리킨 결정의 원문을 레포에서 못 찾으면 지적하지 않고 보고의 「안 읽은 것」에 적는다. `DECIDED`가 근거면 `파일:줄` 대신 그 글을 옮긴다」

23. `plugins/claude-harness/agents/design-reviewer.md`
   - 지금: 「`FILES` · `ADR` 가운데 읽지 않은 파일과 까닭.」
   - 새: 「`FILES` · `ADR` 가운데 읽지 않은 파일과 까닭. 원문을 못 찾은 결정 번호도 적는다.」

24. `plugins/claude-harness/skills/sdd/references/design.md`
   - 지금: 「본 것은 「맥락」에 `파일:줄`이나 돌린 명령으로 적는다. 그 근거를 적을 수 없는 사실은 「확인하면 아는 사실」의 열린 줄로 옮긴다」
   - 새: 「본 것은 「맥락」에 `파일:줄` · 돌린 명령 · 공식 문서 주소로 적는다. 「없다」는 찾은 글자와 자리로 적는다. 지시문의 사실 번호로 적은 것과 사용자 결정은 빼고 본다. 실물이 설계서와 다르면 그 칸을 고치고, 고른 안이 바뀌면 「9. 열린 질문」으로 올린다. 근거를 적을 수 없는 사실은 「확인하면 아는 사실」의 열린 줄로 옮기고, 그 줄에도 위 줄(열린 줄에 기대는 결정)을 적용한다」

25. `plugins/claude-harness/skills/sdd/references/plan.md`
   - 지금: 「바꿀 줄은 지금 글자와 새 글자를 나란히 둔다.」
   - 새: 「바꿀 줄은 지금 글자와 새 글자를 나란히 둔다. 더하는 줄은 넣을 자리와 새 글자를 적는다. 정한 문장의 원문을 찾지 못하면 지어 쓰지 않고 묻는다.」

26. `plugins/claude-harness/skills/sdd/references/plan.md`
   - 지금: 「같은 말을 하는 줄을 grep으로 먼저 다 찾아 같은 step에 넣는다.」
   - 새: 「같은 말을 하는 줄을 레포 전체에서 grep으로 먼저 다 찾아(쌓기만 하는 기록은 뺀다) 같은 step에 넣는다. 층이 달라도 나누지 않는다. 찾은 글자를 step에 적는다.」

27. `plugins/claude-harness/skills/sdd/references/plan.md`
   - 지금: 「실제 자료는 읽기만 하고 레포 글과 PR에 옮기지 않는다.」
   - 새: 「실제 자료는 읽기만 하고 레포 글과 PR에 옮기지 않는다. `summary`에는 그 자료로 돌린 명령과 개수 · 통과 여부만 적는다.」

28. `plugins/claude-harness/skills/conductor/references/session-end.md`
   - 지금: 「그 세션이 쉬는데도 답이 없으면」
   - 새: 「그 세션이 되물은 메시지를 받은 뒤 다시 쉬는데도 답이 없으면」

29. `plugins/claude-harness/skills/conductor/references/session-end.md`
   - 지금: 「대기 줄로 옮긴 약속 줄은 `close <번호> "대기 줄 <키>"`로 닫는다」
   - 새: 「대기 줄로 옮긴 약속 줄은 `close <번호> "대기 줄 <키>"`로 닫는다. 번호는 `done`이 낸 「안 닫은 약속」 줄에서 읽는다. `queue`가 이미 있는 키라고 하면 그 내용이 대기 줄에 있는지 보고 닫는다」

## 수용 조건 확인

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 어긋남 0(검증 세션이 돌린다)
- 새 글자 29개가 저마다 그 파일에 있다

## 금지사항

- 위에 없는 줄을 고치지 않는다. 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · 틀의 규칙)과 `phases/`를 건드리지 않는다
