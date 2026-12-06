# Step 3: rescore-script

## 읽어야 할 파일

- CLAUDE.md 「검증」 · 「구조」, `.claude/rules/non-obvious-patterns.md`
- docs/slim-2026-12-06/PRD.md 「결정」 `outcome-rescore-method` · ARCHITECTURE.md 「데이터 흐름」
- docs/slim-2026-12-06/DESIGN-DOC.md 「10. 상세 설계」의 「다시 채점 스크립트」 (이 step의 정본)
- evals/rescore-2026-12-06/criteria.json (검증 세션이 넘김 커밋에 넣는다 — 고치지 않는다)
- evals/results/2026-12-06-outcome-core.json (읽기만 — 고치지 않는다)
- evals/outcome-sdd-vague/prompt.md (머리 칸 `---` 두 줄 사이를 빼고 본문만 쓰는 꼴)
- scripts/eval-tally.py (같은 레포의 eval 결과 읽는 파이썬 꼴)

## 의도

- 채우는 수용 조건: AC-11의 도구 — 확정 기준으로 원자료 24답을 에이전트 없이 다시 채점한다
- tdd: false — 한 번 쓰는 측정 도구라 「필요한 테스트」 (가)~(바)에 들지 않는다. 검증 세션이 step 4에서 답 1개(`--limit 1`)로 먼저 돌려 꼴과 비용을 본다

## 작업

- 새 파일 `evals/rescore-2026-12-06/rescore.py`. 파이썬 표준 라이브러리만 쓴다
- 인자: `--results <원자료 json>` · `--criteria <criteria.json>` · `--out <결과 json>` · `--limit N`(앞에서 N답만, 기본 전부) · `--max-cost USD`(기본 0.25) · `--votes N`(기본 3) · `--model`(기본 `claude-haiku-5-5`)
- 가린 샘플(원자료 꼴, 값은 가짜):

  ```json
  {"cases": [{"name": "outcome-sdd-vague", "arms": {"with": [{"run": 1, "final": "<답 글>", "graders": []}], "without": [{"run": 1, "final": "<답 글>"}]}}]}
  ```

  `criteria.json` 꼴: `{"outcome-sdd-vague": {"criteria": ["<기준 1>", "<기준 2>"], "waste": "<군더더기 세는 규칙>"}}`
- 답 순서: 원자료 `cases` 순서 → `with` · `without` → 회차. criteria.json에 없는 case는 건너뛰고 표준 오류에 한 줄
- 채점 호출 1번: `subprocess.run(["claude", "-p", "--safe-mode", "--tools", "", "--model", <model>, "--output-format", "json"], input=<채점 입력>, cwd=<tempfile.mkdtemp() 폴더>, capture_output=True, text=True, timeout=180)`. JSON의 `result` · `total_cost_usd`를 읽는다. 0 아닌 종료 · JSON 아님 · 시간 초과면 그 표는 버리고 비용 0으로 센다
- 채점 입력(이 순서): 채점 지시 → `## 과제 지문`(`evals/<case>/prompt.md` 본문) → `## 기준`(`1. …` 번호 목록) → `## 군더더기 질문`(규칙) → `## 답`(`final`)
- 채점 지시 뜻: 너는 채점하는 사람이다 · 과제 지문을 받은 도구가 쓴 답을 기준마다 따로 판정한다 · 기준 문장이 정한 대로만 판정한다 · 군더더기 질문은 규칙대로 세어 정수 하나 · 출력은 `c1: PASS` 또는 `c1: FAIL` 꼴 줄을 기준 수만큼, 마지막 줄 `waste: <정수>`, 다른 말은 쓰지 않는다
- 표 읽기: `^c(\d+):\s*(PASS|FAIL)` 줄과 `^waste:\s*(\d+)` 줄. 기준 수만큼 다 읽히고 waste가 있어야 그 표를 쓴다. 아니면 버린다
- 답 하나의 판정: 기준마다 쓴 표 가운데 과반(PASS가 많으면 true, FAIL이 많으면 false). 쓴 표가 둘 미만이거나 같으면 null(판정 못 함). waste는 쓴 표 값의 가운데 값(짝수면 작은 쪽), 쓴 표가 없으면 null
- 비용 멈춤: 다음 호출 전에 「합 + 지금까지 호출 평균(첫 호출 전에는 0.002)」이 `--max-cost`를 넘으면 더 부르지 않고, 그때까지 결과를 쓰고 종료 3
- 결과 json: `{"model", "votes", "maxCost", "costUsd", "stoppedByCost", "answers": [{"case", "arm", "run", "votes": [{"c": [true, false, …] 또는 null, "waste": 정수 또는 null, "costUsd", "head": "<result 앞 200자>"}], "verdict": [true/false/null …], "waste": 정수 또는 null}]}`. 답 원문(`final`)은 싣지 않는다
- 표준 출력: case마다 기준 줄 `c<n>  있음 <PASS 수>/<판정 수>  없음 <PASS 수>/<판정 수>`, 군더더기 줄 `waste  있음 평균 <x.xx>  없음 평균 <x.xx>`, 마지막 줄 `합계 비용 $<x.xxxx>`
- 종료 코드: 0 다 끝남 · 3 비용으로 멈춤 · 2 인자 · 파일 오류

## Acceptance Criteria

- `bash hooks/test.sh --since <넘김 sha>` 통과 — 검증 세션이 판정한다(`evals/**`는 문서 묶음이 돈다)
- `python3 -m py_compile evals/rescore-2026-12-06/rescore.py` 통과(구현 세션도 돌려도 된다)
- 검증 세션이 step 4에서 `--limit 1`로 꼴을 본다(이 step에서는 유료 호출을 하지 않는다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `py_compile`은 돌려도 된다.
2. 결과는 검증 세션이 판정 스크립트 뒤 `phases/slim/index.json`의 step 3에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다.
- 🔴 이 step에서 `claude -p`를 실제로 부르지 않는다(유료 실행은 검증 세션 몫, 상한 있음). `evals/results/2026-12-06-outcome-core.json` · `criteria.json`을 고치지 않는다
