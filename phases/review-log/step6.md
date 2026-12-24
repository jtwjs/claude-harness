# Step 6: omitted-line-wording

올리기 전 글 시험(새 맥락 `test-reader`)이 짚은 빈칸을 메우는 수정 step이다. `tdd: false`(사유: ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/agents/code-reviewer.md: 「출력 형식」 9번의 「뺀 지적 줄」 줄만
- plugins/claude-harness/agents/design-reviewer.md: 「글 리뷰」 출력의 「뺀 지적 줄」 줄만
- plugins/claude-harness/skills/sdd/references/review.md: 「회차 기록」의 가린 줄 넷
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 채우는 수용 조건: AC-6(뺀 지적 줄을 리뷰어가 같은 꼴로 쓴다) · AC-10(안 고친 보안 지적의 개수)
- 시험에서 같은 대상의 뺀 지적 줄이 셋으로 갈렸다. 갈린 까닭은 넷이다: 무엇을 세는지 · 수의 단위 · 까닭이 둘 맞을 때 · 결과 줄을 안 쓰고 멈출 때
- 훅이 읽는 꼴(`REVIEW-OMITTED <종류>:<까닭>=<수>,…`)과 종류 · 까닭 낱말은 바꾸지 않는다. 코드와 장면은 고치지 않는다

## 작업

아래 줄 셋을 줄째로 바꾼다. 다른 줄은 고치지 않는다. 강조를 더하지 않는다. 새 줄을 더하지 않는다. 들여쓰기는 지금 줄과 같게 둔다.

- `plugins/claude-harness/agents/code-reviewer.md`의 「뺀 지적 줄」 줄

  ```
     - **뺀 지적 줄**: 결과 줄을 쓸 때마다 그 바로 윗줄에 `REVIEW-OMITTED <종류>:<까닭>=<수>,…` 한 줄을 쓴다(예: `REVIEW-OMITTED correctness:unchanged=2,smell:decided=1`). 결과 줄을 쓰지 않고 멈출 때는 이 줄도 쓰지 않는다. 흠이라고 판단했지만 이 글의 규칙에 따라 보고에 내지 않은 지적만 센다. 살펴보고 흠이 아니라고 본 것과 확인하지 못해 접은 의심은 세지 않는다. `pass`인 축은 다시 보지 않으므로, 그 축의 것은 다른 것을 보다 눈에 띈 것만 센다. 번호 없는 🟢로라도 낸 것은 세지 않는다. 수는 지적의 수이고, 보고에 냈다면 한 항목이 됐을 것을 1로 센다. 그런 지적이 없으면 `REVIEW-OMITTED -`를 쓴다. 지적의 내용과 대괄호 번호는 쓰지 않는다. 종류는 `security` · `correctness` · `structure` · `test` · `smell` 가운데 하나다(기준 「정확성과 보안」의 보안은 `security`, 그 절의 나머지는 `correctness`, 「구조와 성능」은 `structure`, 「테스트의 뜻」은 `test`, 냄새는 `smell`). 어느 것에도 맞지 않으면 가장 가까운 것을 쓴다. 까닭은 일곱 가운데 하나이고, 둘 이상 맞으면 여기 적힌 차례에서 먼저 나오는 것을 쓴다: `DECIDED`나 `ADR`에서 사용자가 정한 것을 다시 따지는 지적이면 `decided`, 2회차부터 안 바뀐 코드의 지적이면 `unchanged`, `CHECKED`가 `pass`인 축이면 `checked`, `rule-judge`가 보는 글 규칙이면 `judge`, `FILES` 밖이면 `out-of-scope`, 🟢로도 낼 만하지 않으면 `minor`, 그 밖이면 `other`. 끝 훅은 이 줄을 리뷰 기록에만 옮긴다. 남은 지적과 체크는 이 줄로 바뀌지 않는다. 이 줄을 채우려고 내지 않을 지적을 더 찾지 않는다
  ```

- `plugins/claude-harness/agents/design-reviewer.md`의 「뺀 지적 줄」 줄

  ```
     - **뺀 지적 줄**: 결과 줄을 쓸 때마다 그 바로 윗줄에 `REVIEW-OMITTED <종류>:<까닭>=<수>,…` 한 줄을 쓴다(예: `REVIEW-OMITTED doc:unchanged=2`). 결과 줄을 쓰지 않고 멈출 때는 이 줄도 쓰지 않는다. 흠이라고 판단했지만 이 글의 규칙에 따라 내지 않은 지적만 센다. 살펴보고 흠이 아니라고 본 것과 두 번 찾아 확인하지 못해 접은 의심은 세지 않는다. 낸 지적의 근거로 쓴 다른 파일의 흠도 세지 않는다. 수는 지적의 수이고, 발견 사항에 냈다면 한 항목이 됐을 것을 1로 센다. 그런 지적이 없으면 `REVIEW-OMITTED -`를 쓴다. 지적의 내용과 대괄호 번호는 쓰지 않는다. 종류는 `doc`이고, 보안에 걸린 것만 `security`다. 까닭은 코드 리뷰와 같은 일곱 낱말 가운데 하나이고, 둘 이상 맞으면 여기 적힌 차례에서 먼저 나오는 것을 쓴다: `DECIDED`나 `ADR`에서 사용자가 정한 것을 다시 따지는 지적이면 `decided`, 2회차부터 안 바뀐 글의 지적이면 `unchanged`, `CHECKED`가 통과로 낸 것이면 `checked`, 다른 판정(코드 리뷰 · `rule-judge`)이 보는 것이면 `judge`, `FILES`에 없는 파일의 것이면 `out-of-scope`, 낼 만하지 않으면 `minor`, 그 밖이면 `other`. 끝 훅은 이 줄을 리뷰 기록에만 옮긴다. 남은 지적과 체크는 이 줄로 바뀌지 않는다. 이 줄을 채우려고 내지 않을 지적을 더 찾지 않는다
  ```

- `plugins/claude-harness/skills/sdd/references/review.md` 「회차 기록」의 가린 줄 넷 가운데 마지막 줄

  ```
    - 가린 줄을 고치면 `fixed`만 `true`로 바꾸고 `text`는 그대로 둔다. 줄은 지적마다 하나다. `fixed`가 `true`가 아닌 가린 줄의 수가 PR 본문에 쓰는 안 고친 보안 지적의 개수다. `"사용자가 빼기로 함"`인 줄도 센다.
  ```

## 수용 조건

- `git diff --numstat <넘긴 sha>..HEAD`가 위 파일 셋만 내고, 파일마다 더한 줄 1 · 지운 줄 1이다
- `grep -c REVIEW-OMITTED`가 `code-reviewer.md` 1 · `design-reviewer.md` 2 그대로다
- `bash scripts/syntax-check.sh` 통과(검증 세션이 돌린다)
- 검증 세션이 `test-reader`를 한 번 다시 불러 앞 회의 빈칸 넷이 다시 나오지 않는지 본다

## 금지사항

- 훅(`review_status.py` · `review_trace.py`)과 장면(`scripts/hook-scenes.py`)을 고치지 않는다
- 종류 · 까닭 낱말을 더하거나 이름을 바꾸지 않는다
- `doorbell.md`는 이 step에서 고치지 않는다(지휘의 답을 기다리는 중이다)
