# Step 5: finding-place

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step이면 통째로) · SECURITY.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-7 · 「상황별 동작」
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-2 · 「지적의 자리」
- plugins/claude-harness/hooks/lib/review_status.py(`AT` · `found_at` · `found_column` · `main` · 머리 주석의 at 설명)
- plugins/claude-harness/hooks/lib/rule_log.py(`Repo.relative`)

## 의도

- 채우는 수용 조건: AC-7 — 전체 경로로 쓴 지적에도 자리가 남게 한다

## 작업

- `review_status.py`에 `repo_relative(root, path)`를 둔다. 하는 일은 지금 `Repo.relative`와 같다: `normpath`와 `realpath` 둘 다로 보고, 레포 밖이거나 절대 경로가 아니거나 `root`가 없으면 `None`이다. `Repo.relative`는 이 함수를 부른다. `review_status.py`가 `rule_log.py`를 불러오지 않는다
- `AT`가 `/`로 시작하는 경로도 받는다. `~`로 시작하는 경로는 지금처럼 안 받는다
- `found_column`이 레포 맨 위 폴더를 받아, 자리가 절대 경로면 레포 기준으로 바꾼다. 레포 밖이거나 맨 위 폴더를 못 찾으면 `at`을 뺀다. 절대 경로가 장부에 남으면 안 된다
- 머리 주석의 「`/` · `~` 로 시작하는 경로면 at 을 뺀다」를 새 동작으로 고친다
- 가린 샘플(지적 줄): `- [aaaaaaa-1] 🟡 규칙 없음 /home/sample/repo/src/a.py:12 — 설명` · `- [aaaaaaa-2] 🟡 `/home/sample/repo/src/b.py:3-9` — 설명`
- 주석은 코드에 안 보이는 것만 쓴다. 고친 이력은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 모음 `scripts/hook-scenes.py`의 id가 `pf5-`로 시작하는 장면이 모두 통과한다. 이미 있던 장면도 통과한다
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다)). 장면은 검증 세션이 넘기기 전에 커밋한다

## 검증 절차

1. 검증 세션이 위 명령과 장면을 돌린다. 구현 세션은 장면 모음을 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다
2. 아키텍처의 불변 규칙과 견준다
3. 결과는 검증 세션이 `phases/pff-guard/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py`와 테스트 파일 수정 금지. 장면이 틀렸다고 보면 고치지 않고 까닭을 보내고 멈춘다
- 쌓기만 하는 기록(`docs/plans/` · `phases/`의 지난 것 · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/CLAUDE.md.tmpl` · `templates/.claude/rules/**`)은 고치지 않는다
- 이 레포는 공개돼 있다. 커밋과 주석에 사람 이름 · 실제 홈 경로 · 막는 훅이 못 보는 꼴의 내용을 쓰지 않는다
