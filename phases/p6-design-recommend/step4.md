# Step 4: debugger-since-and-review

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/p6-structure-rules-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-15 · AC-22 · AC-23
- docs/plans/p6-structure-rules-2026-12-23/ARCHITECTURE.md: 「상세 설계」의 「라. 알아차리기」의 원인 찾기 줄 · 「ADR 문턱을 못 넘은 기술 결정」의 들여온 변경의 리뷰 행
- plugins/claude-harness/docs/principles/write-for-agents.md (스킬 · 에이전트 글을 고칠 때의 작성 기준)
- plugins/claude-harness/agents/root-cause-debugger.md: 파일 전체
- plugins/claude-harness/skills/sdd/SKILL.md: 「재개」 절
- plugins/claude-harness/hooks/lib/review_status.py: 머리 주석과 `LEDGERS` · `settle` (장부의 꼴을 확인할 때만. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-15 · AC-22 · AC-23 — 원인 찾기 출력에 「언제부터」의 답과 git 명령, 들여온 변경의 리뷰 한 줄을 넣는다
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말 (이 step의 새 글자가 쓰는 낱말의 뜻이다. 새 글자가 이 뜻과 다르게 읽히면 멈추고 알린다)

- 리뷰 장부: git 공용 폴더(`git rev-parse --path-format=absolute --git-common-dir`의 출력) 아래 `claude-review.json`(코드 리뷰)과 `claude-doc-review.json`(글 리뷰). 브랜치 이름마다 `reviews` 목록이 있고, 줄마다 `sha`(본 커밋)와 `new`(그 회에 새로 찾은 지적 번호 목록)가 있다
- 그 PR의 커밋을 본 줄: `sha`가 그 PR의 커밋 목록에 든 장부 줄. 브랜치 이름은 보지 않는다
- 지적 없음: 그런 줄이 하나 이상 있고 모든 줄의 `new`가 빈 목록이다. 줄이 0개면 「지적 없음」이 아니라 「모름」이다

1. `plugins/claude-harness/agents/root-cause-debugger.md` 4단계의 1번 줄에서 아래 문장 하나를 바꾼다. 그 줄의 다른 문장은 그대로 둔다.

   지금: `` `git diff`·최근 커밋·의존성·환경 차이를 본다. ``

   새 글: `` 먼저 `git diff HEAD`로 커밋하지 않은 변경을 본다. 처음부터 그랬는지, 언제 바뀌었는지를 git 기록으로 답한다: 깨진 줄의 글자로 `git log -S'<글자>' -- <파일>`, 파일이 옮겨졌으면 `git log --follow -- <파일>`. 작업 폴더를 바꾸는 명령(`git bisect` · `git checkout`)은 쓰지 않는다. 의존성·환경 차이도 본다. ``

2. 같은 파일 「컨텍스트 복구」 목록의 3번 줄(`` 3. `git log` · `git diff` — 증상이 언제부터인지 ``)을 지운다. 같은 일을 1번 단계가 말한다.

3. 같은 파일 「출력 형식」 2번 「근본 원인」 항목의 `미확정이면 … 다음 검증 단계를 적는다` 줄 바로 아래에, 그 줄과 같은 들여쓰기(공백 셋)로 아래 글을 더한다.

   ```markdown
      - **언제부터**: 「처음부터」(그 코드가 처음 들어온 커밋부터 그랬다)나 「<커밋>에서 바뀜」이나 「커밋하지 않은 변경에서 바뀜」 가운데 하나와, 그것을 본 git 명령을 적는다. 답하지 못하면 「모름: <이유>」다. 원인이 가설뿐이어도 쓴다
      - **들여온 변경의 리뷰**: 버그를 들여온 변경이 리뷰에서 지적을 받았는지 한 줄로 적는다. 원인이 가설뿐이거나 들여온 커밋을 못 찾았거나 아직 커밋하지 않은 변경이면 「모름: <이유>」다
        1. 들여온 커밋의 PR을 찾는다: `gh api repos/<owner>/<repo>/commits/<커밋>/pulls --jq '.[0].number'`. PR이 없거나 `gh`가 안 되면 「모름: <이유>」다
        2. 그 PR의 커밋들을 받는다: `gh pr view <번호> --json commits --jq '.commits[].oid'`
        3. 리뷰 장부 두 파일을 읽는다. 자리는 `git rev-parse --path-format=absolute --git-common-dir`의 출력 아래 `claude-review.json`(코드 리뷰) · `claude-doc-review.json`(글 리뷰)이다. 브랜치 이름마다 `reviews` 목록이 있고, 줄마다 `sha`(본 커밋)와 `new`(그 회에 새로 찾은 지적 번호)가 있다. 브랜치 이름으로 찾지 않는다. `sha`가 2의 커밋에 든 줄을 두 파일에서 모두 모은다
        4. 모은 줄이 없으면 「모름: 장부에 이 PR의 커밋을 본 줄이 없다」다. 「지적 없음」으로 쓰지 않는다. 장부는 리뷰를 돌린 컴퓨터의 레포에만 있다. 모은 줄의 `new`가 모두 비었으면 「지적 없음」, 하나라도 있으면 「지적 있었음」이다. 그 지적이 이 버그를 말했는지는 가르지 않는다
        5. 꼴: `들여온 변경의 리뷰: <지적 없음 · 지적 있었음 · 모름: 이유> (커밋 <sha> · PR #<번호> · 리뷰 줄 <개수>)`
   ```

4. `plugins/claude-harness/skills/sdd/SKILL.md` 「재개」 절에서 `원인이 확정되면 그 원인 한 줄이 ④ REFLECT 회고의 「막힌 지점」 첫 줄이 된다.` 문장 바로 뒤에 아래 문장을 붙인다.

   새 글: `` 출력의 「들여온 변경의 리뷰」 줄도 그 원인 줄 바로 아래에 그대로 옮긴다. ``

5. `grep -rn 'root-cause-debugger' plugins/ README.md --include='*.md'` 로 이 에이전트의 출력을 읽거나 옮기는 다른 글을 찾는다. 출력 항목의 이름이나 수를 따로 적은 줄이 있으면 고치지 않고 끝 메시지에 `파일:줄`로 알린다. 없으면 「없음」이라고 적는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다(`.claude/harness.json`의 `verify.test`)
- `grep -c '들여온 변경의 리뷰' plugins/claude-harness/agents/root-cause-debugger.md` 가 2 이상이다
- `grep -c 'claude-doc-review.json' plugins/claude-harness/agents/root-cause-debugger.md` 가 1이다
- `grep -c '증상이 언제부터인지' plugins/claude-harness/agents/root-cause-debugger.md` 가 0이다
- `grep -c '들여온 변경의 리뷰' plugins/claude-harness/skills/sdd/SKILL.md` 가 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다. 옆 줄의 글투나 꼴을 다듬지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/**`)을 고치지 않는다
- 새 글자는 「작업」에 적힌 그대로 넣는다. 글자를 바꿔야 풀리는 문제를 보면 고치지 않고 검증 세션에 알린다
- 「판정 낱말」의 낱말을 쓰는 다른 줄이 옛 뜻으로 남은 것을 보면 고치지 않고 끝 메시지에 `파일:줄`로 알린다
- 커밋은 이 step에서 고친 파일만 경로를 적어 담는다. push하지 않는다
