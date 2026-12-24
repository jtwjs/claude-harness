# Step 9: review-round-1-fixes

새 세션 리뷰 1회차(코드 첫 리뷰 · 검증 · 글 리뷰)의 🟡 넷을 고치는 수정 step이다. `tdd: false`(사유: ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/lib/review_status.py: 장부를 읽는 줄(`book = load(path)`)부터 `save(path, book)`까지
- plugins/claude-harness/hooks/lib/review_trace.py: `settled()`
- plugins/claude-harness/skills/sdd/references/review.md: 「회차 기록」
- plugins/claude-harness/skills/conductor/references/session-end.md: 「작업의 끝」 1번의 「공개 레포의 작업이면 …」 줄
- plugins/claude-harness/skills/pr-write/references/body-template.md: 「리뷰 결과」 주석의 마지막 줄
- docs/hook-authoring.md
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 코드 🟡(첫 리뷰 · 검증이 둘 다 재현): 끝 훅이 장부를 읽은 뒤 쓰기 전에 `review_trace.columns`가 최대 0.3초를 기다린다. 장부는 모든 워크트리가 함께 쓰는 파일이고 잠금이 없어서, 그 사이 다른 워크트리의 리뷰가 적은 줄과 남은 지적이 덮여 사라진다. 재는 일을 장부 읽기 앞으로 옮긴다
- 글 🟡 셋
  - 체크리스트가 찾은 보안 지적의 번호가 회차마다 1부터라 다른 지적이 같은 번호를 갖는다. 원문 파일은 같은 번호의 마지막 묶음만 읽어서 앞 지적의 원문이 빠진다
  - `phases/`를 지운 뒤의 리뷰에서 나온 안 고친 보안 지적은 원문을 둘 곳과 세는 법이 없다
  - PR 본문 틀이 아직 내용을 지휘나 사용자에게 보고하라고 한다. 원문은 원문 파일에 둔다

## 작업

다른 줄은 고치지 않는다. 강조를 더하지 않는다.

1. `plugins/claude-harness/hooks/lib/review_status.py`: `review_trace.columns(data, body)`를 부르는 `try` 묶음을 `book = load(path)`보다 앞으로 옮긴다. 결과는 지역 변수에 받아 두고, 지금 `extra.update(...)`를 하던 자리에서 그 변수로 `extra.update`만 한다. 실패하면 빈 사전이다. 리뷰 줄의 칸 차례와 값은 바뀌지 않는다. 다른 줄의 차례는 바꾸지 않는다. 옮긴 자리에 까닭을 한 줄 주석으로 적는다(장부를 읽고 쓰는 사이에 기다리지 않는다)

2. `plugins/claude-harness/skills/sdd/references/review.md` 「회차 기록」

   - 가린 줄 넷 가운데 첫째 줄에서 아래 글자를 바꾼다
     - 지금: `` 체크리스트가 찾아 번호가 없으면 `보안 지적 체크-<그 회차에서의 차례>`다. ``
     - 새 글자: `` 체크리스트가 찾아 번호가 없으면 `보안 지적 체크-<회차>-<그 회차에서의 차례>`다(예: 2회차의 첫 지적은 `보안 지적 체크-2-1`). ``
   - 「`phases/`를 지운 뒤의 리뷰는 …」 줄의 끝에 아래 문장을 잇는다
     - 이을 글자: `` 공개 레포의 안 고친 보안 지적은 이때도 내용을 쓰지 않는다. 원문은 위와 같이 원문 파일에 적고, PR 본문의 안 고친 보안 지적 개수에 더한다. ``

3. `plugins/claude-harness/skills/conductor/references/session-end.md` 「공개 레포의 작업이면 …」 줄에서 아래 글자를 바꾼다

   - 지금: `` 번호는 `text`에서 `보안 지적 `을 뗀 글자다. 번호마다 ``
   - 새 글자: `` 번호는 `text`에서 `보안 지적 `을 뗀 글자다. 원문 파일에 회차 기록의 어느 줄에도 없는 번호의 묶음이 있으면 그 번호도 모은다. `phases/`를 지운 뒤의 리뷰에서 가린 지적이다. 번호마다 ``

4. `plugins/claude-harness/skills/pr-write/references/body-template.md` 「리뷰 결과」 주석의 마지막 줄에서 아래 글자를 바꾼다

   - 지금: `내용은 지휘(혼자면 사용자)에게 보고한다`
   - 새 글자: `` 내용은 원문 파일에 둔다(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」) ``

## 수용 조건

- `git diff --numstat <넘긴 sha>..HEAD`가 위 파일 넷만 낸다. 글 파일 셋은 `review.md` 더한 줄 2 · 지운 줄 2, `session-end.md` 1 · 1, `body-template.md` 1 · 1이다
- `grep -rn '지휘(혼자면 사용자)에게 보고' plugins/` 0줄. `grep -c '체크-<회차>-' review.md` 1
- 검증 세션이 판정 둘과 장면 검사(`python3 scripts/hook-scenes.py`)를 돌려 장면 481개 · 어긋남 0을 본다
- 검증 세션이 두 워크트리에서 끝 훅을 겹치게 띄워, 마지막 글이 늦은 때 다른 브랜치의 남은 지적을 잃는 횟수가 0인지 본다

## 금지사항

- `review_trace.py`와 장면(`scripts/hook-scenes.py`)을 고치지 않는다
- 장부에 잠금을 넣지 않는다. 잠금 없이 덮어쓰는 `save`는 원래 있던 문제이고 이번 범위 밖이다
- 글 넷에 새 줄을 더하지 않는다
