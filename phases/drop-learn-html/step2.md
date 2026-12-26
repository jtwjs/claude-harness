# Step 2: delete-learn-and-weekly

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「결정」의 「학습용과 주간 복습」 · 「온보딩」 줄 · 「수용 조건」의 학습용을 빼는 줄
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-9 · 「코드 지도」의 PR 3
- `plugins/claude-harness/skills/explain/SKILL.md`
- `plugins/claude-harness/docs/learning-level.md`(PR 리뷰 카드의 재료를 부르는 쪽. 읽기만 한다)

## 의도

- 채우는 수용 조건: AC-3 — 지운 이름이 남지 않는다. 하네스에서 안 쓰는 학습용과 주간 복습을 없앤다. 변경 설명(대화 · 문서로 · 노션으로)과 PR 리뷰 카드의 재료는 그대로 둔다

## 작업

1. 지운다: `plugins/claude-harness/skills/explain/`의 `assets/` · `references/` · `scripts/` 전부(파일 여덟)
2. `explain/SKILL.md`에서 「학습용」 절과 「주간 복습」 절을 통째로 지운다. 남는 줄에서 학습용 · 주간 복습을 가리키는 말을 뺀다
   - `description`: 지금 「… 「노션으로」면 노션 페이지, 「학습용으로」면 개념 · 원리 · 응용 세 층과 퀴즈가 든 HTML을, 「주간 복습으로」면 받은 주제 목록을 갈래별로 훑고 퀴즈를 푸는 HTML을 세컨드브레인 밖 로컬 폴더에 쌓는다.」 → 새 「… 「노션으로」면 노션 페이지로 쓴다.」. 앞뒤 문장은 그대로 둔다
   - `argument-hint`: `<설명할 diff · 브랜치 · PR · 기능 · 설계 문서 · 개념> [문서로 | 노션으로]`
   - 「대상이 비었을 때(대화 · 문서로 · 노션으로 · 학습용으로 모두)」 → 「대상이 비었을 때(대화 · 문서로 · 노션으로 모두)」
   - 「학습용이 아니면 퀴즈 · 확인 질문은 내지 않는다.」 → 「퀴즈 · 확인 질문은 내지 않는다.」
   - 「대화가 기본」 절의 「「학습용으로」면 아래 … 절을 따른다.」 문장을 지운다
3. 「읽기」 · 「엮기」 · 「대화가 기본, 「문서로」면 문서」 · 「PR 리뷰 카드의 재료」 절의 다른 글자는 고치지 않는다
4. `plugins/claude-harness/skills/` 안에서 `explain`의 학습용을 가리키는 말이 남았으면 고친다. `tutorial/SKILL.md` 설명의 「변경 · 개념 하나는 `explain`」은 그대로 맞다
5. `dotfiles/claude/output-styles/finn-brief.md`의 「| 이해용(explain 학습용) | HTML |」을 「| 이해용 | HTML |」로 바꾼다. 사용자가 이 글자를 허락했다(2026-12-26). 이 파일의 다른 줄은 고치지 않는다

`tdd: false` 까닭: 이 레포에는 새 테스트를 쓰지 않는다(하네스 레포 ADR-072).

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git ls-files plugins/claude-harness/skills/explain`이 `SKILL.md` 한 줄이다
- `git grep -nE '주간 복습|「학습용으로」|weekly-template|learn-template|learn_check|learn_shot|learn_path|learn-look|figure-kinds' -- plugins ':!plugins/claude-harness/hooks'`의 출력이 0줄이다
- 「읽기」 · 「엮기」 · 「PR 리뷰 카드의 재료」 절이 앞 커밋과 글자까지 같다. 「엮기」의 퀴즈 줄만 위 새 글자다
- `git diff --numstat`에서 `finn-brief.md`는 더한 줄 1 · 지운 줄 1이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조: `ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」.
3. 결과는 검증 세션이 `phases/drop-learn-html/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(`docs/absorb-log.md` · `docs/plans/` · `phases/*/`)은 고치지 않는다. 옛 이름을 셀 때 이 파일들을 뺀다.
- `~/.claude` 아래와 `~/.local/share/claude-harness` 아래를 읽거나 고치지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `plugins/claude-harness/hooks/**`는 다른 트랙의 파일이라 고치지 않는다.
