# Step 2: sdd-text

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- step 1의 `templates/.claude/rules/{system-docs,promotion}.md`
- `plugins/claude-harness/skills/sdd/SKILL.md`와 `references/` 전부, `skills/sdd-plan/SKILL.md`, `skills/pr-write/`

## 의도

- 채우는 수용 조건: AC-4 · AC-7. 세트를 만들고 확인하고 지우는 흐름이 글로 이어져야 한다

## 작업

설계서 「플러그인 파일별로 바꿀 것」 표의 아래 행을 그대로 한다. 경로는 `plugins/claude-harness/` 아래다.

- `skills/sdd/SKILL.md` · `skills/sdd/references/{design,interview,reflect,ship}.md`
- `skills/sdd-plan/SKILL.md`(여덟 곳) · `skills/sdd-review/SKILL.md`(한 줄 더함) · `skills/pr-write/references/body-template.md`
- `skills/design-brief/SKILL.md` · `skills/design-critique/SKILL.md` · `agents/test-writer.md`
- `skills/how/SKILL.md:26`: `docs/*/ARCHITECTURE.md` 대신 `docs/system/`

🔴 `ship.md`: 설계서 「마무리 순서」 1~6과 확인 명령을 넣는다.
- 원격이나 PR이 없거나 확인이 안 되면 지우지 않고 알린다
- `phases/`를 복사하고 지우는 커밋은 지금처럼 PR 전이다. 세트를 지우는 커밋은 PR을 만들고 확인한 뒤다. 두 차례가 섞이지 않게 쓴다. `SKILL.md`의 「한 줄 흐름」과 단계 표도 같은 순서로 맞춘다
- `"hub"`인데 그 컴퓨터에 사용자 설정이 없으면 지우지 않고 알린다
- 업데이트 전에 시작해 `index.json`의 `docs`가 옛 자리인 작업은 그 자리에서 끝내고 지우지 않는다
- 세트를 지운 새 머리 커밋에는 리뷰 · 로컬 검증 체크가 없다. 로컬 검증은 그 커밋에서 다시 돌린다고 쓴다. `code-review` 체크를 보는 레포에서는 새 머리에도 그 체크가 필요하다. 머지 가드를 바꾸거나 우회하는 글은 쓰지 않는다

`design.md`: ADR 제목은 `docs.archive`가 `"hub"`면 `ADR-NNN`, 아니면 주제 이름이다. 「결정할 것」 표와 「남은 ⚠️」 꼴은 구현 시작 관문이 읽으므로 바꾸지 않는다. 설계서 칸 제목 · 순서도 검사가 읽으므로 바꾸지 않는다.
`reflect.md`: 회고 자리와 「지식 정리」만 바꾼다. 회고에 무엇을 쓸지는 바꾸지 않는다.

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `cd plugins/claude-harness && grep -rnE 'feature-(YYYY|date)|docs/(retro|glossary)|docs/\*/ARCH|날짜 폴더|기능 폴더' skills/sdd skills/sdd-plan skills/sdd-review skills/pr-write skills/design-brief skills/design-critique skills/how agents` 출력 0줄
- `ship.md`에 `refs/pull/<번호>/head` · `merge-base --is-ancestor` · `ls-tree`가 있다
- `reflect.md`에 승격 숫자가 0이다(`grep -n '3회'`)

## 검증 절차

1. 검증 세션이 위 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 `bash scripts/syntax-check.sh`와 찾기 명령만 돌린다.
2. `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`의 경계 · 불변 규칙과 대조한다.
3. 결과는 검증 세션만 `index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · 새 테스트 파일 금지.
- 쌓기만 하는 기록(`docs/*-20*/` · `docs/retro/` · `docs/changes/` 지난 판 · `evals/results/` · `evals/baseline.json` · `observations.md`)은 고치지 않는다.
- `~/.claude` 아래와 볼트를 읽지 않는다. 공개 레포라 사람 이름 · 홈 절대 경로 · 이메일 · 회사 식별자를 쓰지 않는다. 사람은 「사용자」로 쓴다.
- 코드와 글에 남은 다른 ADR 번호는 이번에 고치지 않는다. 고치는 문장에 새로 ADR 번호를 달 때는 ADR-076만 쓴다.
- 설계서에 없는 것을 정해야 하면 고르지 않고 검증 세션에 묻고 멈춘다.
