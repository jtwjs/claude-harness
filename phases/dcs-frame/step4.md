# Step 4: promotion-and-conductor

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- step 1의 `promotion.md`, step 2의 `ship.md`
- `plugins/claude-harness/skills/harness-gaps/SKILL.md` · `docs/principles/build-the-lever.md` · `skills/conductor/`

## 의도

- 채우는 수용 조건: AC-6 · AC-7. 문턱이 한 곳에만 있어야 한다

## 작업

경로는 `plugins/claude-harness/` 아래다.

- `skills/harness-gaps/SKILL.md`: 3 · 8 · 10 · 12 · 50 · 52 · 64 · 72 · 89 · 107 · 113 · 119 · 121행의 문턱 숫자와 `BACKLOG.md`를 뺀다. 문턱은 `.claude/rules/promotion.md`, 없으면 `${CLAUDE_PLUGIN_ROOT}/templates/.claude/rules/promotion.md`를 읽는다고 쓴다. 둘째 레포에서 나온 것은 있는 「전역 후보」 길(§7)로 보낸다. 세는 법과 종착지 표의 다른 행은 그대로 둔다. 표 예시의 횟수 칸은 문턱이 아니라 그대로 둔다
- `docs/principles/build-the-lever.md` 20~21행: 문턱 두 줄을 승격 규칙을 가리키는 한 줄로
- `skills/conductor/references/decisions.md`: 12 · 33행의 설계서 자리, 58행 경로 예시, 82행 번호 명령(설계서 「10. 상세 설계」의 세 곳), 번호를 안 쓰는 레포, 「ADR로 옮긴다」 뒤에 세트의 PR 번호 · 커밋 · 경로를 허브에 전하는 단계. 쌓는 꼴은 허브 쪽이 정한다고만 쓴다
- `skills/conductor/SKILL.md` 17~19행 · `references/doorbell.md`(마무리 보고 줄) · `references/session-end.md`(PR 링크를 남기고, 점검 명령이 ADR 번호나 PR 링크를 찾게)
- 다른 기준의 숫자 3(유료 실측 3회 · 리뷰 3회차 · 수정 3번 실패)은 고치지 않는다
- 허브의 실제 경로 · 볼트 폴더 이름을 적지 않는다

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `grep -nE '[0-9]회|[0-9]번부터|두 번까지|BACKLOG' plugins/claude-harness/skills/harness-gaps/SKILL.md plugins/claude-harness/docs/principles/build-the-lever.md` 출력이 문턱이 아닌 줄뿐이다(주 1회 등). 남은 줄을 커밋 메시지에 적는다
- `git grep -nE 'feature-(YYYY|date)|docs/<기능|docs/\*/ADR|기능 폴더에' -- plugins/claude-harness` 출력 0줄
- `session-end.md`의 점검 명령이 ADR 번호만 있는 글 · PR 링크만 있는 글에는 참, 둘 다 없는 글에는 거짓을 낸다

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
