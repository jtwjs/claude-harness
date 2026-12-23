# Step 9: review-round1-fixes

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/review.md: 「대조할 축」 표의 「되돌린 동작의 글」 행과, 「원래 있던 문제」를 말하는 줄(`지적한 줄이 이번 diff`로 시작하는 문장이 든 줄)
- plugins/claude-harness/agents/root-cause-debugger.md: 4단계 1번

## 의도

- 글 리뷰 1회차의 🟡 둘을 고친다. 414f7c2-1: 새 축이 찾는 줄을 같은 글의 다른 줄이 「원래 있던 문제」로 넘겨 고치지 않게 한다. 414f7c2-2: git 기록 줄을 합치면서 「최근 커밋을 본다」가 빠져, 깨진 줄을 아직 모를 때 쓸 말이 없다
- 채우는 수용 조건: AC-13 · AC-15
- tdd: false — 이 레포에는 테스트가 없다(하네스 레포 ADR-072)

## 작업

판정 낱말

- 이 축이 찾은 줄: 「되돌린 동작의 글」 축이 낸, 없어진 것을 아직 있는 것처럼 말하는 줄. 이번 diff 밖에 있고 이 작업 전 커밋의 것이 보통이다
- 지켰나(414f7c2-1): 그 줄이 「원래 있던 문제」 목록으로만 가지 않고 🟡로 남아 고치는 길로 간다는 말이 그 행에 있다
- 지켰나(414f7c2-2): 깨진 줄이나 파일을 아직 모를 때 최근 커밋을 훑으라는 말이 1번에 있다

1. `plugins/claude-harness/skills/sdd/references/review.md` 「되돌린 동작의 글」 행에서 `남았으면 🟡이고 `CHECKED`에는 `위반`으로 싣는다.` 문장 바로 뒤에 아래 문장을 넣는다. 그 행의 다른 글자는 바꾸지 않는다.

   새 글: `` 이 축이 찾은 줄은 이번 diff 밖이거나 이 작업 전 커밋의 것이어도 「원래 있던 문제」로 넘기지 않는다. 이 PR이 되돌려서 틀리게 된 줄이다. ``

2. `plugins/claude-harness/agents/root-cause-debugger.md` 4단계 1번에서 `먼저 `git diff HEAD`로 커밋하지 않은 변경을 본다.` 문장 바로 뒤에 아래 문장을 넣는다.

   새 글: `` 깨진 줄이나 파일을 아직 모르면 `git log --oneline -20`으로 최근 커밋을 훑어 의심할 곳을 좁힌다. ``

3. 다른 줄은 바꾸지 않는다. 「원래 있던 문제」를 말하는 줄은 고치지 않는다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 가 실패 0으로 끝난다
- `grep -c '「원래 있던 문제」로 넘기지 않는다' plugins/claude-harness/skills/sdd/references/review.md` 가 1이다
- `grep -c '최근 커밋을 훑어' plugins/claude-harness/agents/root-cause-debugger.md` 가 1이다
- `git diff --numstat HEAD~1` 이 두 파일 모두 1 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 결과는 검증 세션이 `phases/p6-design-recommend/index.json`의 이 step에 적는다.

## 금지사항

- 「작업」에 적지 않은 줄을 고치지 않는다
- 규칙 파일을 고치지 않는다
- 새 글자가 옆 줄과 부딪히게 읽히면 고치지 않고 시작 전에 알린다
- 커밋은 고친 파일만 경로를 적어 담는다. 두 파일을 한 커밋에 담는다. push하지 않는다
