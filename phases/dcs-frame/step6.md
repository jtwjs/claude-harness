# Step 6: this-repo

## 읽어야 할 파일

- `CLAUDE.md` · `docs/plans/dcs-2026-12-19/DESIGN-DOC.md`(정본) · `docs/plans/dcs-2026-12-19/ARCHITECTURE.md`
- step 1~5의 커밋
- `README.md` · `CLAUDE.md` · `.claude/rules/non-obvious-patterns.md` · `dotfiles/{CLAUDE.md,README.md}` · `docs/*.md` · `docs/changes/0.89.0.md`(꼴)

## 의도

- 채우는 수용 조건: AC-7 · AC-9. 이 레포에 설치법과 고치는 법만 남긴다

## 작업

설계서 「이 레포에서 하는 일」 3 · 4 · 5를 한다. 날짜 폴더 · `docs/retro/` · `docs/changes/` · `docs/glossary.md`는 이 PR에서 지우지 않는다.

- 지운다: `docs/BACKLOG.md` · `docs/metric-candidates.md`
- `README.md`: 7행 배지 링크와 172행 변경 이력을 머지된 PR 목록으로, 82행 3회를 승격 규칙으로, 136행대 폴더 표를 새 자리로. 다른 줄은 줄이지 않는다
- `CLAUDE.md`: 「시스템 문서와 용어집은 두지 않는다」 · 「설계 세트는 PR에 남기고 지휘에 보고한다」 두 줄만 더한다
- `.claude/harness.json`: `"docs": {"archive": "hub"}`
- `.claude/rules/non-obvious-patterns.md` 4행대: 지울 회고 링크를 빼고 규칙 글은 그대로 둔다
- `docs/design-notes.md`: 「6. 3회 규칙」 · 「9. 변경 이력」 절과 51행의 `BACKLOG.md`를 뺀다. 다른 절 번호는 바꾸지 않는다(스킬이 §3을 부른다)
- `docs/hook-authoring.md:3`: 지울 대조 표 링크를 뺀다
- `docs/absorb-log.md`: 머리에 「옛 근거 폴더는 git 이력에 있다」와 지우기 전 main 커밋 `0e4faa26`을 한 줄로. 표 행은 기록이라 고치지 않는다
- `dotfiles/CLAUDE.md:27` · `dotfiles/README.md:149` · `dotfiles/docs/implementation-patterns.md:158-159`: 옛 자리와 `BACKLOG.md`를 새 자리 · 승격 규칙으로
- 용어집: `docs/glossary.md`의 용어마다 뜻이 플러그인 글에 있는지 본다. 없는 뜻은 그 말을 쓰는 스킬 글에 한 줄로 더하고, 더한 용어 목록을 끝 메시지에 적는다
- 버전 0.90.0: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json`(플러그인 줄) · `.claude/harness.json`
- 변경 기록: `docs/plans/dcs-2026-12-19/CHANGES.md`에 `docs/changes/0.89.0.md` 꼴로 쓴다. `docs/changes/`에는 새 파일을 만들지 않는다. 미확인 줄 「에이전트가 글대로 하는지는 미확인: 5단계 뒤 전체 확인」과 업그레이드 영향을 넣는다
- `scripts/release.sh`는 `docs/design-notes.md` §3 표를 부른다. 그 절은 그대로 둔다
- `dotfiles/docs/observations.md`의 옛 이름은 기록이라 고치지 않고 남은 줄 목록에 적는다

## Acceptance Criteria

- `tdd: false` 사유: 이 레포는 테스트를 두지 않는다(ADR-072)
- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 세 파일의 버전이 모두 0.90.0이다
- `git grep -nE 'BACKLOG|metric-candidates|docs/(retro|changes|glossary)' -- . ':!docs/*-20*' ':!docs/plans' ':!docs/retro' ':!docs/changes' ':!docs/absorb-log.md' ':!phases'` 결과가 기록 파일(`observations.md` · `evals/`)뿐이다. 남은 줄을 끝 메시지에 적는다
- `git diff --numstat`에 `docs/*-20*/` · `docs/retro/` · `docs/changes/`가 없다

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
