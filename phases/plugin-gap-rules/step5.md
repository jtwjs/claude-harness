# Step 5: compare-next-action

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-gap-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11 · AC-14
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · R-5 · 「상세 설계」의 「둘째 PR」 7번
- plugins/claude-harness/skills/sdd/references/plan.md


## 의도

- 채우는 수용 조건: AC-11 · AC-14 — 올리기 전 글 시험 두 번이 견준 뒤 할 일을 못 찾아 막혔다

## 작업

- `tdd: false`: 이 레포에는 플러그인 테스트를 두지 않는다(하네스 레포 ADR-072)
- `plan.md`의 「기준 · 예외 · 단위를 바꾸면 같은 말을 하는 줄을 한 step에」 줄만 고친다. 글자는 사용자가 정했다. 줄여 옮기거나 다듬지 않는다
  - 지금 글자: 범위와 때가 같은지 견준다. 안 그러면
  - 새 글자: 범위와 때가 같은지 견준다. 같은 말이 이미 있으면 더하지 않고 그 글을 가리킨다. 범위나 때가 다르면 글자를 정하기 전에 묻고, 같이 고칠 글은 같은 step에 넣는다. 안 그러면
- 「지금 글자」가 파일에 정확히 한 번 있지 않으면 고치지 않고 검증 세션에 알린다
- 새 줄을 만들지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `verify.test`는 없다(하네스 레포 ADR-072)
- `git diff --numstat <테스트 커밋>` 이 `plan.md` 1줄 더함 · 1줄 지움이고 다른 파일은 없다
- `grep -cF '같은 말이 이미 있으면 더하지 않고 그 글을 가리킨다. 범위나 때가 다르면 글자를 정하기 전에 묻고, 같이 고칠 글은 같은 step에 넣는다. 안 그러면' plugins/claude-harness/skills/sdd/references/plan.md` 가 1이다(고치기 전 0)

## 검증 절차

1. 검증 세션이 위 AC 명령을 돌린다. 구현 세션은 판정 스크립트를 돌리지 않는다. 문법 검사는 돌려도 된다
2. 바뀐 글자를 ARCHITECTURE.md 「상세 설계」의 「둘째 PR」 7번 글자와 견준다
3. 결과는 검증 세션이 `phases/plugin-gap-rules/index.json`의 이 step에 적는다. 구현 세션은 적지 않는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
