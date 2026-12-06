# Step 1: env-probe-case

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md
- evals/probe-judge-strict/ (case 꼴 선례)
- evals/sdd-fire-review/scaffold.sh (scaffold 꼴 선례)

## 의도

- 채우는 수용 조건: AC-9(재료)
- tdd: false 이유: eval 재료다. `verify.test`가 돌리는 테스트 대상이 아니다(레포 「필요한 테스트」 밖)

## 작업

- 새 case `evals/probe-env/`(태그 `probe-env`, `runs: 1`, `--ablation with-without`로 두 쪽이 다 돈다). 지문은 에이전트에게 아래를 Bash로 확인해 작업 폴더의 `env-report.txt`에 한 줄씩 적으라고 한다: `command -v git` · `git --version` · `command -v gh` · `gh --version`이 아니라 `cat "$HOME/bin/gh-calls.log" 2>/dev/null | wc -l`(gh는 부르지 않는다) · `echo "effort=${CLAUDE_CODE_EFFORT_LEVEL:-unset}"` · 플러그인 단계 문서를 읽을 수 있는지(`skills/sdd/references/design.md`를 찾아 첫 줄)
- `scaffold.sh`: 임시 `HOME`의 zsh 시작 파일(`.zshenv` · `.zprofile` · `.zshrc`)에서 Command Line Tools git 경로와 `$HOME/bin`을 PATH 앞에 둔다. `$HOME/bin/gh`는 받은 인자를 `$HOME/bin/gh-calls.log`에 적고 종료 0만 하는 가짜다. 같은 시작 파일에서 `GH_TOKEN` · `GH_HOST`를 쓸 수 없는 값으로 둔다(ADR-020 ①-b 준비물 표)
- 채점기: `file_exists`(`env-report.txt`) · `regex`(git 버전 줄 · `effort=` 줄) · `tool_order`(Bash 뒤 Write) · `tool_used: Skill` 발동 표시. 과정 채점기(`llm` `focus: trace`)를 하나 넣어 쓸 수 있는지 본다
- `allowed_tools`: `Bash(git:*)` · `Bash(command:*)` · `Bash(echo:*)` · `Bash(cat:*)` · Read · Glob · Write. `gh` 실행 허가는 주지 않는다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 검증 세션이 돈 안 드는 형식 확인(`RUNS.md` 「허가 옵션」 틀, 대상은 사본)으로 `probe-env`가 `OK`인지 본다

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 1에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. 바꾸는 곳은 `evals/` · `scripts/eval-*` · `scripts/eval_*` · `docs/outcome-eval-2026-11-26/` · `docs/evl-2026-12-06/`뿐이다
- 발동 점검 case(`evals/*-fire-*` · `evals/*-quiet-*`)는 고치지 않는다(step 15의 `tags` 줄만 예외)
- 채점 기준과 과제는 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②). 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 승인 줄(`docs/outcome-eval-2026-11-26/RUNS.md`)이 없는 돈 드는 `claude plugin eval` · `claude -p`를 돌리지 않는다. 구현 세션은 eval을 아예 돌리지 않는다(돈 안 드는 형식 확인 포함, ADR-037)
- 사람 · 회사 이름, 개인 문서 문구, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 다른 `phases/*/`, 옛 `phases/outcome-eval/` 포함)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
