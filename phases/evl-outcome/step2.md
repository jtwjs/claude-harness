# Step 2: env-probe-run

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」
- docs/evl-2026-12-06/PRD.md 「수용 조건」 · 「범위」
- docs/evl-2026-12-06/ARCHITECTURE.md 「불변 규칙」 · 「코드 지도」
- docs/outcome-eval-2026-11-26/ADR.md ADR-020 전체(특히 ② 채점 기준 규칙 · ①-b 준비물 · 「갱신 2026-12-06」)
- docs/outcome-eval-2026-11-26/RUNS.md 「본 실행 · 파일럿 명령 틀」 · 「허가 옵션」 · 「잰 본문 기록」 · 「상한에 넘기는 값」 · 「덜기 후보 문턱」
- evals/README.md
- .claude/rules/non-obvious-patterns.md

## 의도

- 채우는 수용 조건: AC-9 · AC-10
- kind: measure · tdd: false. 검증 세션이 돈다. 바꾸는 파일은 기록(`RUNS.md` · 이 phase의 `index.json` · 지정한 docs)뿐이다

## 작업

- 작업 모델 · 채점 모델 `claude-haiku-5-5`, `--tag probe-env --ablation with-without --runs 1 -j 2`, 상한 $0.5(ADR-020 「본 실행 전의 유료 실행」 환경 행). 실행하는 쪽에서 `CLAUDE_CODE_EFFORT_LEVEL=high`를 내보낸 채 돌린다
- 결과를 `RUNS.md`에 승인 줄 · 실제 비용 · `commit=` · 경로 해시와 함께 적고, 됨 / 안 됨(git · 가짜 gh가 먼저 잡힘 · 단계 문서 읽기 · effort 전달 · 과정 채점기)을 표로 남긴다. 안 된 것은 「안 잼」 표에 이유와 함께 더한다
- effort 결과는 「전달됨 / 안 됨」만 적는다. 고정은 파일럿 뒤 지휘에 묻는다(ADR-020 갱신 「생각 강도」)

## Acceptance Criteria

- 승인 줄 · 실제 비용 · `commit=` · 경로 해시가 `RUNS.md`에 있다
- 실행이 끝났거나, 멈췄으면 멈춘 이유와 그때까지 결과가 지휘에 보고됐다

## 검증 절차

- 검증 세션이 실행하고 명령(백틱) · 결과를 `summary`에 적는다
- 결과는 검증 세션이 `phases/evl-outcome/index.json` step 2에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- 승인 줄이 없으면 돌리지 않는다. 승인 요청에는 상한(USD) · 예상 시간 · 무엇을 재는지 한 줄을 붙여 지휘에 보낸다. 지휘의 시작 신호 뒤에 돌린다
- `-j 2` 이하. 사용 한도 오류(`hit your 5-hour limit`)가 1회 나면 멈추고 그때까지 결과로 지휘에 보고한다
- 실행 직전 「잰 본문 기록」을 돌리고, 커밋 안 한 변경이 있으면 돌리지 않는다
- eval 결과 JSON · 임시 폴더 경로를 커밋하지 않는다. 결과는 `RUNS.md` 승인 줄과 요약 표로만 남긴다
- `~/.claude` 아래를 읽지 않는다
