# Step 6: segment-graders

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md
- docs/evl-2026-12-06/CRITERIA.md (사용자 확정본)
- evals/probe-judge-bias/graders/ (llm 채점기 꼴 선례)

## 의도

- 채우는 수용 조건: AC-8
- tdd: false 이유: eval 재료다

## 작업

- 확정 기준 1줄 = `llm` 채점기 1개. 기준 문장에 지문의 사실을 넣고, 끝에 「표 · 제목 · 굵은 글씨 같은 겉모양은 판정에 넣지 않는다」를 붙인다(ADR-020 ②)
- 새 `evals/check_outcome.py`: 태그 `outcome` case의 `llm` 채점기 문장에 첫 점검 regex 채점기 문구(발동 case `graders/*.md` 중 `type: regex`의 본문 줄)가 있으면 실패, case마다 `llm` 채점기가 3~4개가 아니면 실패. 종료 0 / 1

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- `python3 evals/check_outcome.py` 종료 0
- 검증 세션이 형식 확인으로 `OK` 확인

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 6에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. 바꾸는 곳은 `evals/` · `scripts/eval-*` · `scripts/eval_*` · `docs/outcome-eval-2026-11-26/` · `docs/evl-2026-12-06/`뿐이다
- 발동 점검 case(`evals/*-fire-*` · `evals/*-quiet-*`)는 고치지 않는다(step 15의 `tags` 줄만 예외)
- 채점 기준과 과제는 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②). 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 승인 줄(`docs/outcome-eval-2026-11-26/RUNS.md`)이 없는 돈 드는 `claude plugin eval` · `claude -p`를 돌리지 않는다. 구현 세션은 eval을 아예 돌리지 않는다(돈 안 드는 형식 확인 포함, ADR-037)
- 사람 · 회사 이름, 개인 문서 문구, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 다른 `phases/*/`, 옛 `phases/outcome-eval/` 포함)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
