# Step 15: record-results

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md
- evals/baseline.json
- evals/README.md 발동 점검 명령
- 취향 스킬 case 8개 `prompt.md`(`evals/{commit,pr-write,slack-writing,notion-writing}-{fire,quiet}-*/prompt.md`)

## 의도

- 채우는 수용 조건: AC-11 · AC-12
- tdd: false 이유: 기록 · 설정 글만 바뀐다

## 범위 축소 (2026-12-06, 사용자(AI 추천 수용), 지휘 전달)

- 잰 것은 ㉮ 구간(sdd · conductor) 본 실행뿐이다. 흐름 · why · how는 「뺌」이다(`RUNS.md` 「안 잼」 · ADR-020 갱신 절 「범위 축소」). 결과표는 두 묶음 행만 두고, 뺀 것은 표 아래 한 줄로 「안 잼」을 가리킨다
- 원자료: `evals/results/2026-12-06-outcome-core.json`. 표 값은 `python3 -I scripts/eval-tally.py --outcome --threshold 0.2 evals/results/2026-12-06-outcome-core.json` 출력이다(검증 세션이 넘김 메시지에 붙인다. 구현 세션은 이 스크립트를 돌려도 된다. eval이 아니다)
- `outcome` 칸 값: `model` claude-opus-5-5 · `claude_code` 2.1.337 · `judge_model` claude-haiku-5-5 · `date` 2026-12-06 · `commit` 00a8256 · `paths`는 `RUNS.md` ㉮ 본 실행 줄의 경로 해시 · `source` `docs/evl-2026-12-06/RESULTS.md`
- ADR-020 결과 줄의 비용 합계: 이 트랙 유료 실행 합계 $8.92(`RUNS.md` 2026-12-06 줄의 실제 비용 합)

## 작업

- 새 `docs/evl-2026-12-06/RESULTS.md`: 결과표(스킬 · 흐름 단계마다 있음 · 없음 통과 수 · 판정 · 경계 · 발동 표시 · 늘 드는 비용) · 사람이 고를 칸(유지 / 덜기 후보 / 모름, 비워 둠) · 「이 채점이 못 보는 것」(ADR-020 「대가」 + 세션 사이 넘김)
- `evals/baseline.json`의 `outcome` 칸을 채운다: `model` · `claude_code` · `judge_model` · `date`(`YYYY-MM-DD`, 하네스 레포 ADR-045 D4가 이 형식으로 최근 칸을 고른다) · `commit` · `paths`(경로: 해시, `RUNS.md` 「잰 본문 기록」 값) · `source`. `fire` 칸은 고치지 않는다
- ADR-020 갱신 절에 결과 한 줄과 실제 비용 합계
- 옛 step 17 몫: 취향 스킬 case 8개의 `tags` 줄을 `taste-fire` · `taste-quiet`로 바꾼다(과제 · 채점기는 안 고친다, ADR-020 ⑤-1b). `evals/README.md` 발동 점검 명령에 `--model claude-opus-5-5`를 넣고, 취향 스킬 발동 확인 명령 한 줄을 더한다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- `python3 -c 'import json;json.load(open("evals/baseline.json"))'`
- `python3 plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py <outcome 칸의 작업 모델>` 종료 0(날짜 형식 · 최근 칸 계약 확인)

## 검증 절차

- 검증 세션이 위 AC를 확인한다. 구현 세션은 테스트 · eval을 돌리지 않는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 15에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- 스킬 · 에이전트 · 훅 · `plugins/claude-harness/**`를 고치지 않는다. 바꾸는 곳은 `evals/` · `scripts/eval-*` · `scripts/eval_*` · `docs/outcome-eval-2026-11-26/` · `docs/evl-2026-12-06/`뿐이다
- 발동 점검 case(`evals/*-fire-*` · `evals/*-quiet-*`)는 고치지 않는다(step 15의 `tags` 줄만 예외)
- 채점 기준과 과제는 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②). 지문에 스킬 이름 · 스킬 산출물 이름을 쓰지 않는다
- 승인 줄(`docs/outcome-eval-2026-11-26/RUNS.md`)이 없는 돈 드는 `claude plugin eval` · `claude -p`를 돌리지 않는다. 구현 세션은 eval을 아예 돌리지 않는다(돈 안 드는 형식 확인 포함, ADR-037)
- 사람 · 회사 이름, 개인 문서 문구, 개인 경로, eval 임시 폴더 경로를 레포 파일에 쓰지 않는다(공개 레포)
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 다른 `phases/*/`, 옛 `phases/outcome-eval/` 포함)은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
