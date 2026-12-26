# Step 3: env-ignore

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step이면 통째로) · SECURITY.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · 「상황별 동작」
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「코드 지도」
- plugins/claude-harness/templates/.gitignore.append
- kits/kotlin-spring/.gitignore(43줄)
- kits/fullstack/apps/api/.gitignore(43줄)

## 의도

- 채우는 수용 조건: AC-5 — `.env.local` 같은 비밀값 파일이 커밋되지 않게 한다

## 작업

- 틀의 `.env` 줄을 `.env*`와 `!.env.example` 두 줄로 바꾼다(이 차례). 그 줄을 설명하는 주석이 있으면 뜻을 맞춘다
- 키트 두 파일은 43줄의 `.env`만 `.env*`로 바꾼다. 바로 아래 `!.env.example`은 그대로 둔다. 키트의 다른 줄과 다른 파일은 고치지 않는다
- 주석은 코드에 안 보이는 것만 쓴다. 고친 이력은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 없음(검증 세션이 임시 레포에서 `git check-ignore`로 본다)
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
