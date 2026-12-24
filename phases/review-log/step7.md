# Step 7: hidden-findings-file

가린 보안 지적의 원문을 두는 자리가 바뀌어 글 셋을 고치는 수정 step이다. `tdd: false`(사유: ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/review-log-2026-12-25/ARCHITECTURE.md: 「코드 지도」의 `review.md` · `session-end.md` 행과 「상세 설계」의 「회차 기록」
- docs/plans/review-log-2026-12-25/ADR.md: ADR-121의 「공개 레포의 회차 기록」
- plugins/claude-harness/skills/sdd/references/review.md: 「회차 기록」과 「검증이 반박한 🔴」
- plugins/claude-harness/skills/conductor/references/doorbell.md: 메시지 표
- plugins/claude-harness/skills/conductor/references/session-end.md: 「작업의 끝」
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 채우는 수용 조건: AC-10. 원문은 git 공용 폴더의 커밋되지 않는 파일에 있고, 커밋되는 글(회차 기록 · 커밋 메시지 · PR)에는 없다
- 바뀐 결정(사용자 · AI 추천 수용, 2026-12-25): 원문을 지휘에 메시지로 보내지 않는다. 메시지가 사라지면 원문도 잃는다. 작업 세션이 파일에 적고, 작업이 끝날 때 지휘가 옮긴다
- 「원문 파일」은 git 공용 폴더 아래 `claude-harness/hidden-findings/<브랜치 이름의 / 를 - 로 바꾼 것>.md`다. 브랜치마다 하나라 다른 워크트리와 브랜치의 것을 덮어쓰지 않는다

## 작업

아래 글자를 줄째로 바꾸거나 넣거나 지운다. 다른 줄은 고치지 않는다. 강조를 더하지 않는다. 들여쓰기는 지금 줄과 같게 둔다.

- `plugins/claude-harness/skills/sdd/references/review.md` 「회차 기록」의 가린 줄 넷 가운데 셋째 줄(「가릴 때 번호와 원문 …」)을 바꾼다

  ```
    - 가릴 때 번호와 원문(지적 글 · 안 고친 이유 · 사용자의 답)을 이 컴퓨터의 원문 파일에 적는다. 원문 파일은 git 공용 폴더(`git rev-parse --git-common-dir`) 아래 `claude-harness/hidden-findings/<지금 브랜치 이름의 / 를 - 로 바꾼 것>.md`이고 커밋되지 않는다. 폴더가 없으면 만든다. 지적마다 `## <번호>` 제목과 `- 지적:` · `- 안 고친 이유:` · `- 사용자의 답:` 세 줄을 파일 끝에 덧붙인다. 없는 칸은 「없음」으로 쓴다. 있는 묶음은 고치지 않는다. 이유나 답이 뒤에 생기면 같은 번호의 묶음을 새로 덧붙이고, 읽을 때는 같은 번호의 마지막 묶음을 쓴다. 다른 브랜치의 파일은 건드리지 않는다. 원문은 이 레포의 글 · 커밋 · 이슈 · PR에 쓰지 않고, 지휘에 메시지로도 보내지 않는다. 리뷰 보고 파일은 다음 리뷰가 덮어쓰니 원문을 둔 자리로 보지 않는다. 지휘가 있으면 작업이 끝날 때 지휘가 이 파일을 읽어 옮긴다(`${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/session-end.md` 「작업의 끝」). 지휘가 없으면 파일에만 남는다.
  ```

- 같은 파일 「검증이 반박한 🔴」 아래 첫 목록 줄을 바꾼다

  ```
  - 빼라고 하면 그 답을 회차 기록에 적어 커밋하고 push한다. 공개 레포의 보안 지적이면 「회차 기록」의 가린 줄대로 `"사용자가 빼기로 함"`만 적고, 답의 글은 원문 파일에 그 번호의 묶음으로 덧붙인다. 다음 첫 리뷰의 `DECIDED`에 그 답을 실으면 첫 리뷰가 그 지적을 닫는다. 가린 줄이면 `DECIDED`에 싣는 답의 글은 회차 기록이 아니라 원문 파일에서 가져온다.
  ```

- `plugins/claude-harness/skills/conductor/references/doorbell.md` 메시지 표에서 「공개 레포의 회차 기록에서 보안 지적을 가렸다」 행을 지운다

- `plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 1번의 하위 줄 가운데 「`done`을 부르기 전에, 끝 보고의 「실은 사실」을 장부에 적는다 …」 줄 바로 위에 새 하위 줄 하나를 넣는다

  ```
     - 공개 레포의 작업이면 `done`을 부르기 전에 가린 보안 지적의 원문을 옮긴다. 원문 파일은 그 레포의 git 공용 폴더(`git -C <작업 폴더> rev-parse --git-common-dir`) 아래 `claude-harness/hidden-findings/<브랜치 이름의 / 를 - 로 바꾼 것>.md`다(쓰는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」). 회차 기록은 `phases/`를 지운 커밋의 바로 앞 커밋에서 읽는다: `git -C <작업 폴더> log --diff-filter=D --format=%H -1 -- 'phases/*/index.json'`로 지운 커밋을 찾고 `git -C <작업 폴더> show <그 커밋>^:phases/<작업>/index.json`으로 연다. `text`가 `보안 지적 `으로 시작하고 `fixed`가 `true`가 아닌 줄의 번호마다, 원문 파일에서 같은 번호의 마지막 묶음을 지휘 자리 아래의 공개되지 않는 파일로 옮긴다. 어느 파일인지는 지휘 자리 문서가 정하고, 없으면 지휘가 정한다. 레포 글 · 이슈 · PR에는 그 경로를 적지 않는다. 옮긴 뒤 그 번호들과 옮긴 번호를 맞춰 본다. 번호가 하나라도 비거나 회차 기록을 못 읽으면 3에서 그 작업 폴더를 지우지 않고 사용자에게 알린다. 그런 줄이 없으면 넘어간다. 지휘 자리가 없거나 공개 레포 안이면 옮기지 않고 원문 파일을 그대로 둔다
  ```

## 수용 조건

- `git diff --numstat <넘긴 sha>..HEAD`가 위 파일 셋만 낸다: `review.md` 더한 줄 2 · 지운 줄 2, `doorbell.md` 더한 줄 0 · 지운 줄 1, `session-end.md` 더한 줄 1 · 지운 줄 0
- `grep -rn '보안 지적을 가렸다' plugins/` 0줄. `grep -c 'hidden-findings' review.md` 1 · `session-end.md` 1
- `grep -rn '지휘에 보낸다\|지휘에 메시지로 보낸다' plugins/claude-harness/skills/sdd/references/review.md` 0줄
- `bash scripts/syntax-check.sh` 통과(검증 세션이 돌린다)
- 검증 세션이 `test-reader`로 두 글을 따라 해 본다

## 금지사항

- 훅과 장면을 고치지 않는다. 원문 파일을 쓰는 스크립트를 만들지 않는다
- 공개 글에 이 컴퓨터의 실제 경로를 적지 않는다. git 공용 폴더 기준으로만 쓴다
- `session-end.md`의 「위 셋」 · 「셋을 본다」 같은 개수 글을 바꾸지 않는다(새 줄은 1번 아래에 둔다)
