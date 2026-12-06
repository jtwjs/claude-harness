# Step 18: env-probe-rerun (step 17 뒤 · step 3 전에 돈다)

## 읽어야 할 파일

- docs/outcome-eval-2026-11-26/RUNS.md 「환경 확인 결과」 · 「잰 본문 기록」 · 「허가 옵션」
- phases/evl-outcome/step2.md (같은 실행 틀)

## 의도

- 채우는 수용 조건: AC-9 · AC-10
- kind: measure · tdd: false. 검증 세션이 돈다

## 작업

- step 2와 같은 틀로 `--tag probe-env`(case 2개) · 작업 · 채점 `claude-haiku-5-5` · `--runs 1 -j 2` · 상한 $0.5 · `CLAUDE_CODE_EFFORT_LEVEL=high`
- 두 쪽 실행 기록(trace)을 열어 넷(Bash 허가 · git · effort 전달 · 스킬을 거친 단계 문서 읽기)을 됨 / 안 됨 / 모름으로 `RUNS.md` 「환경 확인 결과」 표 아래에 2회차로 적는다
- 단계 문서 읽기가 「안 됨」이면 흐름 단계 case(step 9~13)를 이 도구로 잴 수 있는지 지휘에 묻는다. 그 답 전에는 step 9 이후로 가지 않는다

## Acceptance Criteria

- 승인 줄 · 실제 비용 · `commit=` · 경로 해시가 `RUNS.md`에 있다
- 실행이 끝났거나, 멈췄으면 멈춘 이유와 그때까지 결과가 지휘에 보고됐다

## 금지사항

- 승인 줄이 없으면 돌리지 않는다. `-j 2` 이하. 사용 한도 오류가 1회 나면 멈추고 보고한다
- 실행 직전 「잰 본문 기록」을 돌리고, 커밋 안 한 변경이 있으면 돌리지 않는다
- eval 결과 JSON · 임시 폴더 경로를 커밋하지 않는다
- `~/.claude` 아래를 읽지 않는다
