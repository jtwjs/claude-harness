# Step 1: templates

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- `plugins/claude-harness/templates/` 아래 고칠 파일과, 머리 꼴을 따를 `templates/.claude/rules/testing.md`

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-7. 프로젝트에 깔릴 정본을 먼저 만든다

## 작업

경로는 `plugins/claude-harness/templates/` 아래다.

- 새로: `.claude/rules/system-docs.md`. 설계서 「시스템 문서 작성 규범」의 일곱 규칙과 「맥락」의 네 조건. 일곱 칸은 정한 순서 그대로 쓴다. `paths: ["docs/system/**"]`. 용어집은 6번만 빼고 지킨다는 줄도 넣는다
- 새로: `.claude/rules/promotion.md`. 설계서 「승격 기준」의 다섯 규칙. `paths: [".claude/observations.md"]`
- 옮김: `docs/glossary.md` → `docs/system/glossary.md`(`git mv`). 「처음 쓴 기능」 칸을 뺀다
- `.claude/harness.json`: 설계서 「10. 상세 설계」의 `docs` 칸. JSON이 읽혀야 한다
- `CLAUDE.md.tmpl` 「결정 기록」 절: 시스템 문서 · 설계 세트 · PR 본문 세 줄. ADR 번호 쓰는 법은 `docs.archive`가 `"hub"`인 레포에만 해당한다고 쓴다
- `.github/PULL_REQUEST_TEMPLATE.md`: ADR 링크 칸을 「고른 안 · 이유 · 버린 대안」으로. `## ⚠️ Risk Score: N/100` 머리 줄은 머지 가드가 읽으므로 건드리지 않는다
- `.claude/README.md`: 「3회부터」를 승격 규칙을 가리키게. 새 규칙 둘을 라우팅 표에 더한다
- `.claude/references/implementation-patterns.md`: `BACKLOG.md`와 3회를 적은 두 줄을 승격 규칙을 가리키는 한 줄로
- `.claude/references/track-brief.md`: 설계서 자리 두 곳 · 소유 경로에 `docs/system/` · 마무리 보고에 「설계 세트: PR 번호 · sha · 경로」 줄
- `seat/CLAUDE.md.tmpl`: 「그 레포의 기능 폴더」를 `docs/plans/<기능-날짜>/`로

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- `python3 -m json.tool plugins/claude-harness/templates/.claude/harness.json` 종료 0
- `grep -rnE 'feature-(YYYY|date)|docs/<기능|BACKLOG|기능 폴더|docs/glossary' plugins/claude-harness/templates` 출력 0줄
- `grep -rnE '3회|세 번째|두 번까지' plugins/claude-harness/templates` 결과가 `promotion.md`와 `track-brief.md`의 유료 실측 줄뿐이다
- 커밋 메시지에 새 규칙 파일 둘의 바이트 수(`wc -c`)를 적는다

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
