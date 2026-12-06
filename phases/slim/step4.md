# Step 4: rescore-run

## 읽어야 할 파일

- docs/slim-2026-12-06/CRITERIA.md (확정 기준 4 case)
- docs/slim-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」 「다시 채점 스크립트」 · 「11. 공통 관심사」 비용
- evals/rescore-2026-12-06/rescore.py · criteria.json

## 의도

- 채우는 수용 조건: AC-11 — 바뀌기 전 스킬의 답 24개에서 「스킬 행동에 값이 있나」와 군더더기 질문 수를 잰다
- kind: measure · tdd: false. 검증 세션이 돈다. 바꾸는 파일은 결과 json · `docs/slim-2026-12-06/RESCORE.md` · 이 phase의 `index.json`뿐이다

## 작업

1. 승인 확인: 지휘 회신(2026-12-06) 「네 case 기준 확정 · 답마다 한 번 호출 · 3표 · 상한 $0.5 합계 기준」. 남은 상한 = 0.5 − 이 트랙 지금까지 지출(기준 초안 $0.2190 + 비용 재기 $0.0022 = $0.2212)
2. 파일럿: `python3 evals/rescore-2026-12-06/rescore.py --results evals/results/2026-12-06-outcome-core.json --criteria evals/rescore-2026-12-06/criteria.json --out <스크래치>/pilot.json --limit 1 --max-cost 0.02`. 표 3개가 다 읽혔는지 · 호출당 비용을 본다. 꼴이 틀리면 수정 step을 만든다
3. 본 실행: 같은 명령에서 `--limit`을 빼고 `--out evals/results/2026-12-06-outcome-core-rescore.json --max-cost <남은 상한 − 파일럿 비용>`
4. `docs/slim-2026-12-06/RESCORE.md`: 표준 출력 표 · 합계 비용 · 판정 못 함 수 · 2:1 표 수 · 한계 셋(바뀌기 전 스킬의 답 · 기준이 스킬 주장에서 와 스킬 쪽으로 기울 수 있음 · 채점은 답 글(`final`)만 봄)

## Acceptance Criteria

- 결과 json에 답 24개(비용으로 멈추면 그때까지)와 합계 비용이 있다
- 합계 비용(이 트랙 전체) ≤ $0.5
- RESCORE.md에 표 · 비용 · 한계 셋이 있다

## 검증 절차

- 검증 세션이 실행하고 명령(백틱) · 결과를 `summary`에 적는다
- 결과는 `phases/slim/index.json` step 4에 적는다(`completed` · `error` · `blocked`)

## 금지사항

- 에이전트를 다시 돌리지 않는다. `evals/results/2026-12-06-outcome-core.json`을 고치지 않는다
- 비용으로 멈추면(종료 3) 다시 돌리지 않고 그때까지 결과로 지휘에 보고한다. 사용 한도 오류가 1회 나면 멈추고 보고한다
- `~/.claude` 아래를 읽지 않는다
