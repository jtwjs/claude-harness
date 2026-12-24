# Step 8: hidden-findings-wording

step 7의 글 시험(새 맥락 `test-reader`)이 짚은 막힘 셋과 빈칸을 메우는 수정 step이다. `tdd: false`(사유: ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/review.md: 「회차 기록」의 가린 줄 넷
- plugins/claude-harness/skills/conductor/references/session-end.md: 「작업의 끝」 1번과 3번
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 채우는 수용 조건: AC-10
- 시험이 짚은 것
  - 검증이 반박한 보안 지적은 지휘를 거쳐 사용자에게 물어야 하는데, 「지휘에 메시지로도 보내지 않는다」와 부딪친다. 결정의 뜻은 원문의 정본을 메시지에 두지 않는 것이다. 물으려고 보이는 것은 막지 않는다
  - 답이 뒤에 생겨 묶음을 새로 덧붙일 때 앞 묶음의 칸을 다시 적는지가 없다. 안 적으면 마지막 묶음에서 지적 글이 사라진다
  - 지휘가 회차 기록을 찾는 명령이 `HEAD`에서 찾는다. 작업 폴더가 다음 작업의 브랜치이면 다른 작업의 커밋을 낸다
  - PR이 여럿인 작업은 원문 파일과 지운 커밋이 브랜치마다 따로인데 글이 하나만 말한다
  - 「옮긴다」가 원본을 지우는지, 일부만 맞을 때 무엇을 하는지, `<작업>` 이름을 어디서 얻는지가 없다

## 작업

아래 줄 둘을 줄째로 바꾼다. 다른 줄은 고치지 않는다. 강조를 더하지 않는다. 새 줄을 더하지 않는다. 들여쓰기는 지금 줄과 같게 둔다.

- `plugins/claude-harness/skills/sdd/references/review.md` 「회차 기록」의 「가릴 때 번호와 원문 …」 줄

  ```
    - 가릴 때 번호와 원문(지적 글 · 안 고친 이유 · 사용자의 답)을 이 컴퓨터의 원문 파일에 적는다. 원문 파일은 git 공용 폴더(`git rev-parse --git-common-dir`, 출력이 상대 경로면 명령을 돌린 폴더 기준이다) 아래 `claude-harness/hidden-findings/<지금 브랜치 이름의 / 를 - 로 바꾼 것>.md`이고 커밋되지 않는다. 폴더가 없으면 만든다. 지적마다 `## <번호>` 제목과 `- 지적:` · `- 안 고친 이유:` · `- 사용자의 답:` 세 줄을 파일 끝에 덧붙인다. 번호는 가린 줄의 `text`에서 `보안 지적 `을 뗀 글자다. 없는 칸은 「없음」으로 쓴다. 있는 묶음은 고치지 않는다. 이유나 답이 뒤에 생기면 같은 번호의 묶음을 새로 덧붙이고, 새 묶음에는 앞 묶음의 칸도 그대로 옮겨 적는다. 읽을 때는 같은 번호의 마지막 묶음을 쓴다. 다른 브랜치의 파일은 건드리지 않는다. 원문의 정본은 이 파일이다. 원문은 이 레포의 글 · 커밋 · 이슈 · PR에 쓰지 않는다. 사용자에게 물으려고 지휘를 거쳐 원문을 보이는 것은 된다. 리뷰 보고 파일은 다음 리뷰가 덮어쓰니 원문을 둔 자리로 보지 않는다. 지휘가 있으면 작업이 끝날 때 지휘가 이 파일을 읽어 옮긴다(`${CLAUDE_PLUGIN_ROOT}/skills/conductor/references/session-end.md` 「작업의 끝」). 지휘가 없으면 파일에만 남는다.
  ```

- `plugins/claude-harness/skills/conductor/references/session-end.md` 「작업의 끝」 1번 아래 「공개 레포의 작업이면 …」 줄

  ```
     - 공개 레포의 작업이면 `done`을 부르기 전에 가린 보안 지적의 원문을 옮긴다. 이 작업의 PR마다 따로 한다. 원문 파일은 그 레포의 git 공용 폴더(`git -C <작업 폴더> rev-parse --git-common-dir`) 아래 `claude-harness/hidden-findings/<그 PR의 브랜치 이름의 / 를 - 로 바꾼 것>.md`다(쓰는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」). 회차 기록은 그 PR에서 `phases/`를 지운 커밋의 바로 앞 커밋에서 읽는다. 작업 폴더의 지금 브랜치가 다음 작업일 수 있으니 PR의 머리에서 찾는다: `git -C <작업 폴더> fetch -q origin refs/pull/<N>/head` 뒤 `git -C <작업 폴더> log --diff-filter=D --format=%H --name-only -1 origin/<기준 브랜치>..FETCH_HEAD -- 'phases/*/index.json'`이 지운 커밋과 지운 파일의 경로를 내고, `git -C <작업 폴더> show <그 커밋>^:<그 경로>`로 연다. `reviews`의 모든 회차에서 `text`가 `보안 지적 `으로 시작하고 `fixed`가 `true`가 아닌 줄을 모은다. 번호는 `text`에서 `보안 지적 `을 뗀 글자다. 번호마다 원문 파일에서 같은 번호의 마지막 묶음을 지휘 자리 아래의 공개되지 않는 파일에 베껴 적는다. 원문 파일은 고치거나 지우지 않는다. 어느 파일인지는 지휘 자리 문서가 정하고, 없으면 지휘가 정한다. 레포 글 · 이슈 · PR에는 원문과 그 경로를 적지 않는다. 베낀 뒤 모은 번호와 베낀 번호를 맞춰 본다. 묶음이 없는 번호가 있거나 회차 기록을 못 읽으면, 있는 묶음은 베끼고 `done`은 그대로 부르되 3에서 그 작업의 작업 폴더와 브랜치를 지우지 않고 빈 번호를 사용자에게 알린다. 지운 커밋이 안 나오고 원문 파일도 없으면 넘어간다. 지휘 자리가 없거나 공개 레포 안이면 베끼지 않고 원문 파일을 그대로 둔다
  ```

## 수용 조건

- `git diff --numstat <넘긴 sha>..HEAD`가 위 파일 둘만 내고, 파일마다 더한 줄 1 · 지운 줄 1이다
- `grep -c 'hidden-findings'`가 `review.md` 1 · `session-end.md` 1 그대로다
- `grep -c '메시지로도 보내지 않는다' review.md` 0
- `bash scripts/syntax-check.sh` 통과(검증 세션이 돌린다)
- 검증 세션이 `test-reader`를 한 번 다시 불러 앞 회의 막힘 셋이 다시 나오지 않는지 본다

## 금지사항

- 훅과 장면을 고치지 않는다. 스크립트를 만들지 않는다
- 공개 글에 이 컴퓨터의 실제 경로를 적지 않는다
- `session-end.md` 3번의 글을 고치지 않는다
