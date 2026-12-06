# Step 3: tally-outcome

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md
- scripts/eval-tally.py 전체
- scripts/always-on.py (읽기만 — 늘 드는 비용 값의 출처)

## 의도

- 채우는 수용 조건: AC-11(도구)
- tdd: false 이유: eval 보조 스크립트다. 레포 「필요한 테스트」 (가)~(바)에 들지 않는다. 파일럿 결과로 검증 세션이 손으로 대조한다

## 작업

- `scripts/eval-tally.py`의 기존 출력은 그대로 두고 옵션 `--outcome`을 더한다
- 실행 비용 평균에서 `judgeCostUsd`를 뺀다(ADR-020 「설계 전에 확인한 것」 3행). 기존 출력에도 같다
- `--outcome` 출력: 묶음(구간은 case 이름 `outcome-<skill>-*`의 스킬, 흐름은 `outcome-flow-<단계>`)마다 있음 통과 수/N · 없음 통과 수/N · D · 판정(`>` · `≈` · `<`, 문턱 근처면 `경계`) · 발동 표시(있음 쪽 `tool_used: Skill` 통과 실행 수/실행 수) · 늘 드는 비용(그 스킬 description 글자 수, `scripts/always-on.py` 출력에서). 판정 식은 `RUNS.md` 「덜기 후보 문턱」을 따르고 값을 코드에 복사하지 않는다 — 문턱 비율은 옵션 `--threshold`로 받고 기본값을 두지 않는다
- N은 `tool_used` 아닌 채점기 × 유효 실행이다. 무효 · 오류 실행은 지금처럼 따로 센다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- `python3 -m py_compile scripts/eval-tally.py`
- 검증 세션이 첫 점검 · 끌림 결과 JSON 꼴의 가린 샘플로 `--outcome`을 돌려 손 계산과 대조한다

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 3에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. 바꾸는 곳은 `evals/` · `scripts/eval-*` · `scripts/eval_*` · `docs/outcome-eval-2026-11-26/` · `docs/evl-2026-12-06/`뿐이다
- 발동 점검 case(`evals/*-fire-*` · `evals/*-quiet-*`)는 고치지 않는다(step 15의 `tags` 줄만 예외)
- 채점 기준과 과제는 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②). 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 승인 줄(`docs/outcome-eval-2026-11-26/RUNS.md`)이 없는 돈 드는 `claude plugin eval` · `claude -p`를 돌리지 않는다. 구현 세션은 eval을 아예 돌리지 않는다(돈 안 드는 형식 확인 포함, ADR-037)
- 사람 · 회사 이름, 개인 문서 문구, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 다른 `phases/*/`, 옛 `phases/outcome-eval/` 포함)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
