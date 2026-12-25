# Step 6: doc-paths-and-observations

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13 · AC-17
- P/hooks/lib/review_kind.py의 `kind` · `glob_match`(읽기만 한다)
- .claude/observations.md 「닫힌 것」

## 의도

- 채우는 수용 조건: AC-17 · AC-13의 「버림」. 절차 글이 바뀌면 글 리뷰가 불리게 하고, 안 넣은 후보가 다시 올라오지 않게 한다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

1. `.claude/harness.json`의 `review.docPaths`에 아래를 더한다. 이 일은 검증 세션이 넘기기 전에 커밋한다. 구현 세션은 이 파일을 고치지 않는다
   - `plugins/claude-harness/docs/worktrees.md`
   - `plugins/claude-harness/docs/track-common.md`
   - `plugins/claude-harness/docs/merge-conditions.md`
   - `plugins/claude-harness/skills/conductor/references/dispatch.md`
   - `plugins/claude-harness/skills/sdd/references/plan.md`
   - `plugins/claude-harness/skills/sdd/references/implement.md`
   - `plugins/claude-harness/skills/sdd/references/ship.md`
   - `plugins/claude-harness/templates/.claude/references/tracks.md`
2. `.claude/observations.md` 「닫힌 것」 표 끝에 셋을 더한다

   ```markdown
   | 시험 실행으로 돌린 주간 스크립트가 모델을 부르지 않게 멈춘다(PR #335) | - | 버림: 시험 실행은 모델이 낸 후보를 미리 보는 기능이다 | 규칙으로 두지 않음 |
   | 앞 PR이 머지된 뒤 기준 브랜치를 받으면 받기 전과 견준다(PR #302) | - | 버림: 한 번 겪었다. 다시 나면 넣는다 | 규칙으로 두지 않음 |
   | 불필요한 다시 그리기를 프론트 장부의 성능 묶음에 더한다 | - | 버림: 리뷰 기준이 느린 까닭을 재서 말하라고 이미 시킨다 | 규칙으로 두지 않음 |
   ```

3. 같은 표의 「찾기 결과로 「없다」를 판단할 때는 출력을 자르지 않는다(PR #319)」 줄. 지금: 「버림: 언제 걸리는지가 흐려 지켰는지 가를 수 없다. 다시 나면 그때 묻는다 | 규칙으로 두지 않음」 → 새: 「규칙으로 올림: 다시 났다(PR #350). 찾은 글자와 범위를 적게 하면 지켰는지 갈린다(사용자가 고름, 2026-12-25) | 템플릿 `non-obvious-patterns.md`의 「찾기」 줄」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- 더한 경로 여덟이 모두 있는 파일이다
- 여덟 파일을 하나씩만 바꾼 것으로 `review_kind.needs`를 부르면 모두 글로 분류되고 `doc-review`가 필요하다고 나온다. 고치기 전 설정으로는 여덟 모두 기록으로 나온다
- 「닫힌 것」에 버린 셋이 까닭과 함께 있다

## 검증 절차

1. 검증 세션이 위를 돌리고, 결과를 `phases/doctor-rules/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 목록에 더한 글 가운데 `worktrees.md` · `dispatch.md`는 다른 트랙이 고치는 중이다. 글 자체는 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
