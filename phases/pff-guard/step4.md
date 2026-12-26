# Step 4: nopython-notice

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- docs/hook-authoring.md(훅을 고치는 step이면 통째로) · SECURITY.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 · 「상황별 동작」
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「불변 규칙」의 R-5 · 「기술 결정」
- plugins/claude-harness/hooks/block-dangerous-bash.sh(머리의 `command -v python3` 갈래)

## 의도

- 채우는 수용 조건: AC-6 — 파이썬이 없어 막기가 꺼진 것을 사용자가 보게 한다

## 작업

- 표준 오류로 내던 글을 표준 출력의 JSON 한 줄로 바꾼다: `{"systemMessage":"⚠️ python3 이 없어 위험한 명령 막기가 꺼져 있다. PR 머지와 운영 DB 도 막지 않는다. python3 을 깔면 돌아온다"}`. 같은 파일 끝의 `systemMessage` 줄과 같은 꼴이다
- `HOOK_RESULT=nopython`과 종료 0은 그대로다. 다른 훅의 파이썬 없음 갈래는 고치지 않는다
- 왜 지나가는지를 그 자리 주석에 한 줄로 적는다: 판정이 파이썬 본체에만 있어서다
- 주석은 코드에 안 보이는 것만 쓴다. 고친 이력은 쓰지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 장면 모음 `scripts/hook-scenes.py`의 id가 `pf4-`로 시작하는 장면이 모두 통과한다. 이미 있던 장면도 통과한다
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
