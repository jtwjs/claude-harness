# Step 6: recorder-failure

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step이면 통째로) · SECURITY.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · 「상황별 동작」
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-3 · R-4 · 「기록 훅의 실패」
- plugins/claude-harness/hooks/lib/hook_fail.py(새로)
- plugins/claude-harness/hooks/lib/hook-log.sh(읽기만 한다)
- plugins/claude-harness/hooks/lib/rule_log.py(`main`과 맨 끝)
- plugins/claude-harness/hooks/lib/review_status.py(`main`과 맨 끝)
- plugins/claude-harness/hooks/hooks.json(읽기만 한다)

## 의도

- 채우는 수용 조건: AC-8 — 기록이 0건일 때 일이 없던 것인지 훅이 고장 난 것인지 가른다

## 작업

- `hook_fail.py`에 `record(hook, kind, raw="")`를 둔다. `bash`로 `hook-log.sh`를 불러 `hook_log <hook> error "" <kind>`를 한 번 돌린다. 시간 상한은 3초이고, 입력은 닫고, 출력은 버리고, 자기 오류는 모두 삼킨다. `raw`(훅 입력 원문)의 앞 4,000자는 환경 변수 `HOOK_INPUT`으로만 넘긴다. 세션 칸을 뽑는 데 쓰인다
- `kind`는 오류 종류 이름(`type(e).__name__`)뿐이다. 오류 글 · 명령 · 경로를 넘기지 않는다
- `review_status.py`: 맨 끝 `except`에서 `record("review-status", …)`를 부른다
- `rule_log.py`: 이름은 `rule-log-<mode>`다. `mode`는 `judge` · `loaded` · `after-compact` · `signal` 넷만이다. `deny`와 모르는 `mode`에는 부르지 않는다
  - 맨 끝 `except`에서 부른다
  - 입력을 JSON으로 못 읽었으면 부르고, 지금처럼 빈 입력으로 이어 간다. 한 번 돈 훅은 한 줄만 남긴다
  - `CannotWrite`면 부른다. `judge`의 `systemMessage`는 그대로 낸다
- 성공한 길에서는 `record`를 부르지 않고 `hook_fail.py`를 불러오지도 않는다(실패한 자리에서 불러온다)
- 표준 출력을 늘리지 않고 종료 코드는 늘 0이다
- 두 파일의 머리 주석 「오류 처리」에 새 동작을 한 줄 적는다
- 주석은 코드에 안 보이는 것만 쓴다. 고친 이력은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 모음 `scripts/hook-scenes.py`의 id가 `pf6-`로 시작하는 장면이 모두 통과한다. 이미 있던 장면도 통과한다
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
