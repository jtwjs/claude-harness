# Step 8: trigger-plugin-dir

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wf-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/wf-2026-12-22/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-5 · 「코드 지도」의 `evals/trigger/run_trigger.py` · `evals/trigger/README.md` 줄
- .claude/rules/non-obvious-patterns.md (이 레포의 함정 목록)

## 의도

- 채우는 수용 조건: AC-9 — 바꾼 플러그인과 기준 커밋 플러그인을 같은 길로 재려고, 발동 재기 스크립트에 플러그인 폴더 옵션을 더한다

## 작업

- tdd: false — 이 레포에는 테스트가 없다(ADR-072)
- 이 step만 스크립트를 고친다(지휘 승인). 개발 쪽 파일이라 플러그인 글은 이 파일을 부르지 않는다
- `evals/trigger/run_trigger.py`:
  - 인자 `--plugin-dir <폴더>`를 더한다(기본 없음). 없으면 지금과 똑같이 돈다
  - 주면 `run_one`의 명령에 `--plugin-dir <폴더>`를 붙이고, `--settings` 값을 `{"disableAllHooks": true, "enabledPlugins": {"claude-harness@jtwjs-plugins": false}}`로 바꾼다(설치본을 끈다)
  - 주면 `main`이 첫 문항을 돌리기 전에 한 번 세션을 열어 stream-json의 `system` `init` 기록의 `plugins` 목록을 읽는다. `name`이 `claude-harness`인 항목이 하나이고 그 `path`가 준 폴더(절대 경로로 맞춘 값)일 때만 이어 간다. 아니면 목록을 stderr에 찍고 종료 2로 멈춘다
  - `--plugin-dir` 값은 결과 JSON 머리에 같이 적는다
- `evals/trigger/README.md` 「실행」 줄 아래에 한 줄: 「바꾼 플러그인을 잴 때는 `--plugin-dir <plugins/claude-harness 절대 경로>`를 붙인다. 설치본을 끄고 그 폴더만 싣는다. 전 · 후를 견줄 때는 둘 다 이 옵션으로 잰다」

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(이 레포 `verify`. 테스트는 없다, ADR-072)
- `python3 -I evals/trigger/run_trigger.py --help | grep -c plugin-dir` 1 이상(argparse가 usage 줄과 옵션 줄 두 곳에 찍어 2다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 문법 검사만 돌려도 된다.
2. 아키텍처 체크리스트 대조 — docs/plans/wf-2026-12-22/ARCHITECTURE.md 「불변 규칙」.
3. 결과는 검증 세션이 `phases/wf-flow/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/` · `docs/plans/wf-2026-12-22/` · `evals/results/` · `docs/absorb-log.md`의 옛 이름)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 훅 · 스크립트(`*.py` · `*.sh`) · 에이전트 글(`plugins/claude-harness/agents/*.md`) · 이 레포 자신의 `CLAUDE.md` · `.claude/rules/`는 고치지 않는다(R-1 · R-2). 예외는 step 8의 `evals/trigger/run_trigger.py` 하나다. 고쳐야 하면 blocked로 멈춘다.
- 커밋에 사람 이름 · 개인 컴퓨터 실제 경로를 쓰지 않는다. 지시문이 고른 두 낱말(step 4가 빼는 낱말과 그 짝)도 쓰지 않는다(R-5).
