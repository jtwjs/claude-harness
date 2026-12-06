# Step 4: segment-cases

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md
- evals/sdd-fire-vague/prompt.md · evals/how-fire-placement/ · evals/why-fire-claim/ · evals/conductor-fire-contract/ (꼴 선례만, 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-7
- tdd: false 이유: eval 재료다

## 작업

- 구간 case 8개 `evals/outcome-<skill>-<task>/`: `sdd` · `conductor` 2개씩(태그 `outcome` `outcome-core`), `why` · `how` 2개씩(태그 `outcome` `outcome-extra`). `sdd` 하나는 막연한 요청의 첫 판단(혼자 도는 세션 기준), `conductor` 하나는 계약 변경을 후속 일로 쪼개기
- 지문 · 필요하면 `scaffold.sh`(step 2에서 「됨」인 준비물만) · 발동 표시 채점기(`tool_used: Skill`)만 만든다. `llm` 채점기는 step 6에서 넣는다
- 가상의 작은 프로젝트로 만든다. 풀 정보는 지문과 scaffold 안에 둔다(두 쪽이 같은 것을 본다)
- case마다 `READER.md`: 받는 사람 한 명과 「받는 사람이 답만 보고 알아야 · 할 수 있어야 하는 것」(ADR-020 ②)

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- `ls -d evals/outcome-*` 8개
- 검증 세션이 형식 확인 · 허가 확인(사본 대상, `--max-cost-usd 0`)으로 태그 `outcome`의 모든 case가 `OK`인지 본다

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 4에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. 바꾸는 곳은 `evals/` · `scripts/eval-*` · `scripts/eval_*` · `docs/outcome-eval-2026-11-26/` · `docs/evl-2026-12-06/`뿐이다
- 발동 점검 case(`evals/*-fire-*` · `evals/*-quiet-*`)는 고치지 않는다(step 15의 `tags` 줄만 예외)
- 채점 기준과 과제는 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②). 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 승인 줄(`docs/outcome-eval-2026-11-26/RUNS.md`)이 없는 돈 드는 `claude plugin eval` · `claude -p`를 돌리지 않는다. 구현 세션은 eval을 아예 돌리지 않는다(돈 안 드는 형식 확인 포함, ADR-037)
- 사람 · 회사 이름, 개인 문서 문구, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 다른 `phases/*/`, 옛 `phases/outcome-eval/` 포함)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
