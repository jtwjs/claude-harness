# Step 5: rule-files

`P/`는 `plugins/claude-harness/`다.

맡는 쪽: 검증 세션. 규칙 파일은 사용자가 직접 허락한 세션만 고친다(`rule-user-only`). 허락은 검증 세션이 받았다(사용자 · 2026-12-25). 「4. CLAUDE.md」의 첫 줄만 글자가 틀려 다시 묻는 중이고, 답을 받기 전에는 그 줄을 고치지 않는다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13
- 고칠 파일 여섯: CLAUDE.md · .claude/rules/non-obvious-patterns.md · .claude/rules/dotfiles-testing.md · .claude/rules/dotfiles-non-obvious-patterns.md · P/templates/.claude/rules/rule-writing.md · P/templates/.claude/rules/non-obvious-patterns.md

## 의도

- 채우는 수용 조건: AC-13 가운데 규칙 파일에 들어가는 줄. 규칙이 실물과 어긋난 자리를 맞추고, 사용자가 없애기로 한 크기 상한을 규칙에서도 뺀다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

아래 글자를 그대로 쓴다. 적지 않은 문장과 머리의 `checked` 날짜는 그대로 둔다.

### 1. `P/templates/.claude/rules/rule-writing.md`

- 냄새 목록 줄. 지금: 「`[id]` 꼴 · 이유 문장 · `enforced:` 옮기기 · 4KB를 걸지 않는다.」 → 새: 「`[id]` 꼴 · 이유 문장 · `enforced:` 옮기기를 걸지 않는다.」
- `checked` 칸. 지금: 「이 파일의 규칙이 맞는지 마지막으로 본 날」 → 새: 「이 파일의 규칙이 맞는지 마지막으로 본 날. 기술을 말하는 줄을 모두 다시 봤을 때만 바꾼다. 한 줄만 고쳤으면 그대로 둔다」
- 파일 끝의 「## 크기」 절을 제목과 앞 빈 줄까지 지운다

### 2. `P/templates/.claude/rules/non-obvious-patterns.md` 「시드」 끝에 더한다

```markdown
- **[찾기]** 찾기 결과로 「없다」 · 「0건」이라고 적을 때는 찾은 글자와 찾은 범위를 같이 적는다. 출력을 잘라 보고 「없다」고 적으면, 잘린 뒤에 있던 것을 없는 것으로 알고 다음 일을 정한다. (2026-12-25)
```

### 3. `.claude/rules/non-obvious-patterns.md`

- 「머지 조건을 바꾸면」 줄을 통째로 바꾼다

  ```markdown
  - **머지 조건을 바꾸면 코드와 `plugins/claude-harness/docs/merge-conditions.md`를 같은 PR에서 고친다.** 판정 정본은 `plugins/claude-harness/hooks/lib/pr_merge_ok.py`이고, 조건을 풀어 적는 글은 그 한 장뿐이다. 다른 글에는 조건을 다시 풀어 적지 않고 그 글을 가리킨다. PR 본문에 적는 셋(`pr-write` 4.6단계)만 예외라, 그 셋이 바뀌면 거기도 고친다. 고친 뒤 `python3 scripts/hook-scenes.py`로 코드와 글이 맞는지 본다. 예외를 한 글에 더할 때는 그 예외가 푸는 문장을 글자로 찾아, 같은 말을 하는 줄마다 예외를 잇거나 두는 까닭을 PR에 적는다. 글자가 다른 줄은 찾기에 안 나오니 「못 찾음: 찾은 글자」로 적는다. (#199 뒤에도 조건을 따로 적은 글들이 「세 조건」이었다, dfx doc 점검 2026-12-06 · PR #326 · #328)
  ```

- 「`paths:`로 실리는 규칙 · 장부 틀의 크기는」 줄
  - 지금: 「빈 틀은 ≈4KB 안이었는데, 기존 레포에 채운 백엔드 장부는 장마다 그 두세 배였다.」 → 새: 「빈 틀은 ≈4KB가 안 됐는데, 기존 레포에 채운 백엔드 장부는 장마다 ≈4KB의 두세 배였다.」
  - 지금: 「파일 수 · 상한을 정하기 전에」 → 새: 「파일을 몇 장으로 나눌지 정하기 전에」
- 「PR 본문 틀의 줄을 지우거나 바꾸면」 줄
  - 지금: 「머지 가드의 세는 함수(`plugins/claude-harness/hooks/lib/pr_merge_ok.py`)에 넣어 본다.**」 → 새: 「머지 가드의 세는 함수(`plugins/claude-harness/hooks/lib/pr_merge_ok.py`)와 머지 뒤 점검의 세는 함수(`plugins/claude-harness/skills/conductor/scripts/merge_checks.py`의 `_rules`)에 넣어 본다.**」
  - 지금: 「사람이 볼 것이 있는 PR이 그냥 머지된다. (PR #288)」 → 새: 「사람이 볼 것이 있는 PR이 그냥 머지된다. 틀의 안내 글이 규칙 후보로 읽히면, 없는 후보가 할 일로 뜬다. (PR #288 · #350)」
- 「`verify` 칸을 읽는 법을 바꾸면 다섯 곳을」 줄을 통째로 바꾼다

  ```markdown
  - **`verify` 칸을 읽는 법을 바꾸면 그 칸을 읽는 코드를 모두 같이 본다.** `git grep -nE "(get\(|\[|section\(ctx, )[\"']verify[\"']" -- 'plugins/**/*.py'`로 찾는다. `review.verify`를 읽는 줄은 다른 칸이라 뺀다. test가 없는 꼴과 앱별로 섞인 꼴을 다르게 읽으면, 한쪽은 실패이고 다른 쪽은 통과가 된다. (PR #191)
  ```

### 4. `CLAUDE.md` 「검증」

- 지금: 「이 레포에는 테스트가 없다(ADR-072, 사용자 2026-12-19). 훅 · 규칙 재설계 때 필요한 테스트를 상의해 다시 만든다. 그때까지 새 테스트를 쓰지 않고,」 → 새: 「플러그인에는 테스트가 없다(ADR-072, 사용자 2026-12-19). 테스트는 `dotfiles/tests/`와 `kits/`에 있다. `dotfiles/tests/`를 돌리는 법은 `dotfiles/CLAUDE.md`에 있고, `kits/`의 테스트는 kit CI가 돌린다. 훅 · 규칙 재설계 때 필요한 테스트를 상의해 다시 만든다. 그때까지 이 레포에 새 테스트를 쓰지 않고,」
- 지금: 「이 스크립트는 PR 전 평소 검증을 돌리고, 통과하면」 → 새: 「이 스크립트는 훅 장면 모음(`scripts/hook-scenes.py`)과 PR 전 평소 검증을 차례로 돌리고, 둘 다 통과하면」

### 5. `.claude/rules/dotfiles-testing.md` §0의 ⚠️ 줄을 통째로 바꾼다

```markdown
> 이 레포의 `.claude/harness.json`에는 `tdd` 칸이 없어서 `tdd-guard` 훅이 아무 파일도 막지 않는다. 무엇을 테스트하는지는 이 절로만 정한다. 새 테스트를 쓸지는 루트 `CLAUDE.md` 「검증」이 앞선다.
```

### 6. `.claude/rules/dotfiles-non-obvious-patterns.md` 「규칙」

- 지금: 「여러 파일을 고쳐야 하면 여기 한 줄로 임시로 막고 장치 이슈를 연다.」 → 새: 「여러 파일을 고쳐야 하면 규칙 후보로 적고 장치 이슈를 연다.」
- 지금: 「조건이 모호하면(판단이 필요하면) 여기 한 줄을 쓰고,」 → 새: 「조건이 모호하면(판단이 필요하면) 규칙 후보로 적고,」
- 그 줄 뒤에 더한다

  ```markdown
  - 규칙 후보는 여기 바로 쓰지 않는다. PR 본문의 회고에 `규칙 후보: <문장> · 이유: <한 문장>`으로 적는다. 사용자가 승인한 것만 여기로 옮긴다.
  ```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 어긋남 0
- `git diff --name-only origin/main -- CLAUDE.md '.claude/rules' 'plugins/claude-harness/templates/.claude/rules' 'plugins/claude-harness/templates/stacks/*/rules'`가 위 여섯 파일뿐이다
- 바뀐 줄이 사용자가 허락한 앞뒤 글자와 같다
- 채우지 않은 PR 틀을 `merge_checks.py`의 `_rules`에 넣은 결과를 검증 세션이 `summary`에 적는다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 줄을 허락받은 글자와 하나씩 견준다
2. 결과는 검증 세션이 `phases/doctor-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 허락받은 글자와 다르게 쓰지 않는다. 글자가 안 맞으면 멈추고 검증 세션에 알린다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
