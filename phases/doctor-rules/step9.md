# Step 9: fix-after-second-text-test

글 시험 둘째 회에서 다시 나온 빈칸 가운데 지휘가 고치기로 한 여섯 자리를 고친다(2026-12-25). 나머지는 PR 본문에 다음 후보로 적는다.

## 읽어야 할 파일

- 아래 「작업」에 나온 파일의 그 줄 둘레
- plugins/claude-harness/docs/merge-conditions.md 「예외」(1 · 2번이 이 글과 같은 말인지 댄다)

## 의도

- 채우는 수용 조건: AC-14 · AC-16
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

아래 글자대로만 바꾼다. 뜻이 이상하면 고치지 말고 묻는다.

1. `plugins/claude-harness/skills/conductor/references/seat.md`
   - 지금: 「리뷰 체크리스트의 결과 표에 🟡 이상(확인 필요 포함)이 남았으면 채팅 답을 먼저 받는다)」
   - 새: 「남은 지적이 있으면 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」대로 채팅 답을 먼저 받는다)」

2. `plugins/claude-harness/skills/conductor/references/decisions.md`
   - 지금: 「리뷰 체크리스트나 새 세션 리뷰에 지적이 남았으면 머지 명령을 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」를 따른다.」
   - 새: 「리뷰 체크리스트나 새 세션 리뷰에 지적이 남았으면 머지 명령을 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」를 따른다. 채팅 답을 먼저 받는 까닭은, 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다. 그때는 채팅 답이 사용자의 결정이다.」

3. `plugins/claude-harness/skills/conductor/references/session-end.md`
   - 지금: 「세션이 닫혔거나, 그 세션이」
   - 새: 「세션이 닫혔거나, 메시지가 보류되거나 거절됐거나, 그 세션이」

4. `plugins/claude-harness/skills/conductor/references/session-end.md`
   - 지금: 「`queue`가 이미 있는 키라고 하면 그 내용이 대기 줄에 있는지 보고 닫는다」
   - 새: 「번호가 잘려 안 보이면 `state --json`의 「다음 약속」에서 읽는다. `queue`가 이미 있는 키라고 하면 약속 줄의 내용이 그 대기 줄에 있을 때만 닫는다. 없으면 약속을 열어 두고, 빠진 내용을 사용자에게 올리는 보고에 적는다」

5. `plugins/claude-harness/skills/sdd/references/review-criteria.md`
   - 지금: 「조건 · 기한 · 예외가 달라진 것도 다른 일이다.」
   - 새: 「조건 · 기한 · 예외가 달라 지금 시키는 일이 달라지면 지적한다. 글자가 달라도 지금 시키는 일이 같으면 지적하지 않는다.」

6. `plugins/claude-harness/skills/sdd/SKILL.md`
   - 지금: 「고치기 · 커밋 · push는 사용자가 시켰을 때만 한다.」
   - 새: 「고치기 · 커밋 · push는 사용자가 시켰을 때만 한다. 커밋하지 않은 변경이 있으면 리뷰 스크립트가 멈추니, 커밋해도 되는지 먼저 묻는다.」

7. `plugins/claude-harness/skills/sdd/SKILL.md`
   - 지금: 「「해당 없음: 설계 문서 없음」으로 적고,」
   - 새: 「「해당 없음: 설계 문서 없음」으로 적고 리뷰어에게 넘기는 `CHECKED`에서는 빼고,」

8. `plugins/claude-harness/skills/sdd/references/review.md`
   - 지금: 「종료 2면 부르지 않고 나온 오류를 「리뷰 결과」에 적는다.」
   - 새: 「종료 2면 부르지 않고 나온 오류를 「리뷰 결과」에 적는다. 가린 지적의 id가 오류에 있으면 `보안 지적 <번호>`로 바꿔 적는다.」

8번은 「다시 판정」 3번의 줄이다. 글자는 레포에 한 번만 나온다.

## 수용 조건 확인

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 어긋남 0(검증 세션이 돌린다)

## 금지사항

- 위에 없는 줄을 고치지 않는다. 규칙 파일과 `phases/`를 건드리지 않는다
