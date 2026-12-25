# Step 1: move-score

`P/`는 `plugins/claude-harness/`다.

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md(훅을 고치기 전에 읽는다)
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「결정」의 「점수 스킬」 · 「수용 조건」의 AC-11 · AC-12
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「경계 · 의존 방향」의 세션 시작 채점 훅 줄
- P/skills/harness-score/ 아래 전부(HTML 견본은 크기만 본다) · P/hooks/weekly-readiness-check.sh · P/skills/harness-init/references/renames.tsv
- scripts/hook-scenes.py: `setup_ready`와 그것을 쓰는 장면

## 의도

- 채우는 수용 조건: AC-11 · AC-12. 점검하는 곳을 하나로 모은다
- `tdd: false`: 이 레포에는 새 테스트를 쓰지 않는다(ADR-072)

## 작업

- `git mv`로 `P/skills/harness-score/scripts/score.py` → `P/skills/harness-doctor/scripts/score.py`, `P/skills/harness-score/references/scoring-rubric.md` → `P/skills/harness-doctor/references/scoring-rubric.md`. 채점하는 법은 바꾸지 않는다
- `score.py`에 `--json -`를 더한다. JSON만 표준 출력에 내고 파일을 쓰지 않는다. `--json <경로>`와 `--quiet`의 동작은 그대로다
- 옮긴 두 파일 안에서 없어지는 파일(견본 HTML · 옛 스킬 글)이나 옛 이름을 부르는 줄을 고친다
- `P/skills/harness-score/`의 나머지(`SKILL.md` · `assets/template.html`)를 지운다
- `weekly-readiness-check.sh`: `SCORER` 경로를 옮긴 자리로 바꾼다. 떨어짐 알림의 끝을 「검사 결과와 먼저 고칠 것이 필요하면 /harness-doctor 를 직접 실행하라고 안내한다.」로 바꾼다. 알림의 앞부분과 다른 동작은 그대로다. 큰따옴표를 쓰지 않는다
- `renames.tsv`: `ai-readiness-cartography` 줄의 「지금」을 `harness-doctor`로 바꾼다. `harness-score` 줄을 더한다: 지금 `` `harness-doctor`(점수는 점검 결과의 한 칸) ``, 언제 `2026-12-25 (하네스 레포 ADR-122)`. 칸은 탭으로 나눈다
- `hook-scenes.py`: 점수가 떨어진 리포트 둘에서 알림이 `/harness-doctor`를 가리키고 옛 이름이 없는지 보는 장면을 더한다. 이미 그 알림을 보는 장면이 있으면 그 장면의 기대값에 더한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 어긋남 0
- `git grep -n 'harness-score' -- . ':!docs/plans' ':!phases'`에 `renames.tsv`의 줄만 나온다
- 이 레포에서 옮긴 채점 스크립트를 돌린 총점과 일곱 칸 점수가 `--json -`과 `--json <임시 파일>`에서 같다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 임시 레포에서 훅의 동기 채점(`CLAUDE_READINESS_SYNC=1`)이 JSON만 남기는지 본다
2. 결과는 검증 세션이 `phases/doctor-script/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 금지
- 쌓기만 하는 기록(`docs/absorb-log.md` · `docs/plans/` · `phases/`)은 이름을 바꿀 때도 고치지 않는다
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `P/templates/**`의 규칙)과 `.claude/harness.json`을 고치지 않는다
- `~/.claude` 아래(대화 기록 · 설정)를 읽지 않는다. 스킬이 시키는 플러그인 글은 예외다
