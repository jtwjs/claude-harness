# ③ REVIEW

`sdd` ③ REVIEW에 들어갈 때 읽는다. 「규칙 판정」은 계획 승인 앞에서도 읽는다.

## 규칙 판정

받은 규칙을 지켰는지만 새 맥락의 `rule-judge`가 본다. 규칙에 없는 문제는 아래 리뷰가 본다(하네스 레포 ADR-078(규칙 판정을 기록한다)).

1. 이끄는 세션이 부른다. 나눔 모드면 검증 세션이다. phase마다 계획 뒤(승인 앞)에 한 번, 구현 뒤(리뷰 앞)에 한 번 부른다. step마다 부르지 않는다. 고친 뒤 다시 부르지 않는다.
2. 아래 명령을 돌리고, 나온 글을 고치지 않고 그대로 `claude-harness:rule-judge`에 준다. 「부르지 않는다」가 나오면 넘어간다. 종료 2면 부르지 않고, 나온 오류를 보고에 한 줄 쓰고 넘어간다.

   ```bash
   python3 "$(claude-harness root)/skills/sdd/scripts/judge_call.py" 계획 <step 파일…> --files <바꿀 파일…>
   python3 "$(claude-harness root)/skills/sdd/scripts/judge_call.py" 구현 --base origin/<기준 브랜치>
   ```

3. 판정은 작업을 막지 않는다. 어김이 나오면 이끄는 세션이 고치거나, 안 고치는 이유를 적는다.
   - 계획: step을 고치고 끝낸다. 안 고치면 계획 승인의 「스스로 정한 것」에 한 줄 쓴다.
   - 구현: 리뷰 첫 회차의 `reviews`의 `issues`에 같이 적는다. 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd-review/SKILL.md` 「회차 기록」이고 등급은 `확인 필요`다. 그러면 PR 본문 「리뷰 결과」로 옮겨진다.
4. 모름은 이끄는 세션이 보고 넘긴다. 답을 만들려고 다시 부르지 않는다.
5. 기록은 훅이 한다. 손으로 적지 않는다.

## ③ REVIEW

리뷰는 **코드를 쓰지 않은 쪽**이 한다. 나눔 모드는 검증 세션이 `sdd-review`를 돈다. 세션 하나 모드(작은 작업 · 지휘 없이 혼자 도는 작업)는 `sdd-review` 뒤 새 맥락 `code-reviewer`를 1회 부른다 — 같은 세션이 자기 코드를 리뷰하는 것을 막는다.
- `code-reviewer` 결과는 끝 훅이 커밋 상태 `code-review`로 올린다(하네스 레포 ADR-044(리뷰 결과는 끝 훅이 커밋 상태로 남긴다)). 결과 알림을 받기 전에 판정하지 않는다. 판정 재료에 결과 원문 첫 줄을 붙인다.
- 상태는 리뷰한 커밋에만 붙는다. 머지 조건이 걸린 마지막 리뷰는 push 뒤 PR 머리에서 부른다. 리뷰 뒤 커밋을 올리면 고친 곳만 보는 리뷰를 다시 부른다(앞 지적은 장부가 든다).
- 리뷰 체크는 손으로 올리지 않는다. 가드가 막는다.
- 세션 하나 모드는 최종 판정을 여기서 따로 묻지 않는다. 리뷰 결과를 마무리 멈춤(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/ship.md`)에서 보인다. 아래 ④는 예외라 그때 멈춘다.
위반이 나오면 **수정 step을 하나 더 만들어 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/implement.md` 「② IMPLEMENT」 순서로 고치고(작은 수정은 `feature-builder`) `${CLAUDE_PLUGIN_ROOT}/skills/sdd-review/SKILL.md`를 다시 돈다** — REVIEW에서 IMPLEMENT로 돌아가는 유일한 경로.
선택: `/no-comments` — 사람이 부르면 `sdd-review` 전에 diff의 주석을 걷는다(`comment-hunter`가 찾고 메인이 판정). 사람만 부르는 스킬이라 흐름은 이것을 기다리지 않는다.
**루프는 수렴해야 한다** — 수렴 규칙 ①~③(회차 · 범위 · 지적 묶기)은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd-review/SKILL.md` §2 · §4가 정본이다. ④ **3회차가 끝나도 위반이 남으면 수정 step을 더 만들지 않고 🙋 멈춘다** — "접근 방식 자체를 다시 볼까요?"(① 계획으로 / 이번 지적만 한 번 더 / 남은 지적은 후속 이슈로). 에이전트 작성자 × 에이전트 리뷰어는 서로를 끝없이 바쁘게 만든다.
