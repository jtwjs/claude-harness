# Step 2: real-env-learn-html

## 읽어야 할 파일

- CLAUDE.md, docs/kan-2026-12-16/{PRD,ARCHITECTURE,ADR}.md
- step 1이 고친 `plugins/claude-harness/skills/explain/SKILL.md` 「학습용」 절 · `assets/learn-template.html`

## 의도

- 채우는 수용 조건: AC-5 · AC-6 — 고친 규칙으로 만든 실제 학습 HTML 한 장에서 큰 그림 · 개념 층 12살 단락이 비유로 열리고 실제 이름으로 넘어가는지, 같은 층 비유 그림과 장면이 맞는지 화면으로 본다(끝 기준 3)

## 작업

- 검증 세션이 맡는다(구현 세션 아님). 바꿀 레포 파일이 없다
- 지어낸 일반 주제 하나를 고른다(사람 이름 · 개인 경로 · 회사 이름 없음, 예: 브라우저 HTTP 캐시의 `Cache-Control: max-age`). 큰 그림 · 개념 층에 비유 그림(`data-why="asked"`)을 하나씩 둔다(사용자 쪽 요청 기본과 같게)
- 이 worktree의 고친 `SKILL.md`대로 학습 HTML 한 장을 만든다. 저장 경로는 `python3 plugins/claude-harness/skills/explain/scripts/learn_path.py new <slug>`가 낸 경로에만 쓴다
- `python3 plugins/claude-harness/skills/explain/scripts/learn_check.py <HTML>` → 종료 0까지(고침 1번)
- `python3 plugins/claude-harness/skills/explain/scripts/learn_shot.py <HTML>` → 출력 그림을 읽는다. 종료 3이면 Aside로 HTML을 열어 큰 그림 · 쉬운 말 장과 개념 층 들어가기 장을 찍는다(`aside guide` 먼저)
- summary에 남길 것: 실행한 명령 · 종료 코드 · 큰 그림 · 개념 층 12살 단락 첫 문장이 일상 장면인지(2/2) · 원리 · 응용 12살 단락에 비유가 없는지 · 각 층 글 비유와 비유 그림 장면이 같은지 · 비유가 큰 그림 핵심 목록과 반대되는지 · 두 장의 `chars`(400자) 통과 여부

## Acceptance Criteria

- `learn_check.py` 종료 0 · `learn_shot.py` 종료 0 또는 3(3이면 Aside 화면으로 대신)
- tdd: false — 이유: 측정 전용 실제 환경 step이다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 화면을 본다.
2. 결과는 `phases/kan/index.json` step 2 `summary`에 적는다. HTML 파일 자체는 레포에 넣지 않는다(저장 폴더에만 둔다).

## 금지사항

- 저장 폴더의 14일 안 된 파일을 지우지 않는다. 레포 파일을 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- Chrome 확장 · 헤드리스 Chrome을 쓰지 않는다. 화면은 `learn_shot.py`(Aside) 또는 Aside로만 본다.
