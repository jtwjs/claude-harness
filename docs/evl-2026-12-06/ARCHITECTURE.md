# ARCHITECTURE: 덜기 점검 다시 보기

## 개요

- 두 갈래다. 알림(#61)은 플러그인 쪽 `harness-doctor`에 판정 스크립트 하나를 더한다. 결과 채점(#63)은 개발 쪽 `evals/` · `scripts/eval-*` · `docs/`만 바꾼다 (← 3. 전체 구조)
- 둘을 잇는 것은 `evals/baseline.json` 하나다(계약 경로, ADR-020 ⑤-2) (← 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  subgraph 플러그인["플러그인 (설치본에 들어감)"]
    DOC["harness-doctor SKILL.md<br/>§11 알림 줄 (바뀜)"]
    SCR["harness-doctor/scripts/eval_baseline.py (새로)"]
  end
  subgraph 개발["개발 쪽 (하네스 레포에만)"]
    BL[("evals/baseline.json (새로, 계약)")]
    CASES["evals/outcome-* · evals/probe-env (새로)"]
    TALLY["scripts/eval-tally.py (바뀜)"]
    RUNS["docs/outcome-eval-2026-11-26/RUNS.md (바뀜)"]
  end
  DOC --> SCR
  SCR -. 데이터 파일로 읽기만, 없으면 해당 없음 .-> BL
  CASES --> TALLY --> RUNS
  RUNS --> BL
```

| 층 | 책임 | 출처 |
|---|---|---|
| `harness-doctor` SKILL.md | 판정 스크립트를 세션 모델 ID와 함께 한 번 부르고 결과를 싣는다. 하네스 레포가 아니면 스크립트가 「해당 없음」을 낸다. 고치지 않는다 | (← 4. 고른 안과 버린 안) |
| `eval_baseline.py` | 레포의 기준점 파일을 읽어 모델 ID를 글자로 비교하고 한 줄 + 종료 코드를 낸다. 읽기만 한다 | (← 4. 고른 안과 버린 안) |
| `evals/baseline.json` | 점검 종류(`fire` · `outcome`)마다 기준점 값 | (← 맥락) |
| `evals/outcome-*` | 결과 채점 case(지문 · scaffold · 채점기 · `READER.md`) | (← 6. 목표와 비목표) |
| `scripts/eval-tally.py` | eval JSON을 스킬(흐름 단계)마다 통과 수 · 후보 표시 · 늘 드는 비용으로 센다. 채점비를 실행 비용에서 뺀다 | (← 4. 고른 안과 버린 안) |

## 데이터 흐름

```mermaid
flowchart LR
  M[세션 모델 ID] --> S[eval_baseline.py]
  F[(evals/baseline.json)] --> S
  S -->|종료 0 같음 · 해당 없음| O[조용]
  S -->|종료 1 다름| W[한 줄 알림]
  S -->|종료 2 깨짐| X[확인 못 함]
  E[eval 결과 JSON] --> T[eval-tally.py] --> R[결과표] --> F
```

## 경계 · 의존 방향

- 플러그인 스크립트는 개발 쪽 파일을 불러오지(import · source) 않는다. `evals/baseline.json`은 지금 레포의 데이터 파일로 읽기만 하고, 없으면 「해당 없음」이다. 설치본에서도 깨지지 않는다 (← 맥락)
- 결과 채점 쪽은 플러그인 파일을 고치지 않는다. eval 대상은 `scripts/eval-variant.sh` 사본이다 (← 맥락)

## 상태 관리 규약

- `evals/baseline.json`은 사람이 승인한 실행 뒤에만 쓴다. `fire` 칸은 알림 phase가 첫 점검 값으로 한 번 쓰고, `outcome` 칸은 결과 채점 기록 step이 쓴다 (← 4. 고른 안과 버린 안)
- 유료 실행 기록은 `RUNS.md` 승인 줄이 정본이다 (← 맥락)

## 불변 규칙

- 판정 스크립트는 파일을 쓰지 않고 네트워크를 쓰지 않는다 (← 우리 칸)
- 알림은 모델 ID가 다를 때만 낸다. 하네스 · Claude Code 버전 차이로는 내지 않는다 (← 4. 고른 안과 버린 안)
- 승인 줄 없는 `claude plugin eval` · `claude -p` 실행 금지 (← 우리 칸)
- 채점 기준은 스킬 본문을 정답으로 삼지 않는다(ADR-020 ②) (← 맥락)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py` | 새로. 판정 스크립트 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/harness-doctor/SKILL.md` | §11 덜기 점검 알림을 더하고 머리 줄의 검사 범위를 §0~§11로 | (← 6. 목표와 비목표) |
| `evals/baseline.json` | 새로. `fire` 칸 | (← 4. 고른 안과 버린 안) |
| `hooks/tests/test_eval_baseline.py` · `hooks/tests/eval-baseline.sh` · `hooks/test-map.tsv` | 새 테스트와 표 한 줄 | (← 검증 세션) |
| `evals/probe-env/` | 새로. 환경 확인 case | (← 6. 목표와 비목표) |
| `evals/outcome-*/` | 새로. 구간 8 · 흐름 6 | (← 4. 고른 안과 버린 안) |
| `evals/check_outcome.py` | 새로. 채점 기준 기계 검사 | (← 테스트 계획) |
| `scripts/eval-tally.py` | 결과표 꼴 · 채점비 빼기 | (← 4. 고른 안과 버린 안) |
| `docs/outcome-eval-2026-11-26/RUNS.md` · `ADR.md` | 승인 줄 · 문턱 · 결과 · 갱신 절 | (← 6. 목표와 비목표) |
| 취향 스킬 case 8개 `prompt.md`의 `tags` 줄 · `evals/README.md` 발동 명령 | ⑤-1b · ⑤-1 「발동 점검」의 구현(옛 step 17) | (← 맥락) |

## 요청 하나 따라가기

- 사용자가 하네스 레포에서 새 모델 `claude-opus-5-6` 세션으로 `harness-doctor`를 부른다 → §11에 이르러 세션이 `eval_baseline.py claude-opus-5-6`을 부른다 → 스크립트가 `evals/baseline.json`의 `fire` 모델 `claude-opus-5-5`와 비교한다 → 다르므로 「⚠️ 덜기 점검을 돌릴 때 — 기준점 fire claude-opus-5-5 · 지금 claude-opus-5-6」 한 줄과 종료 1 → 점검 보고에 그 줄이 실린다 (← 8. 상황별 동작)

## 테스트 전략

- 판정 스크립트: 임시 폴더에 기준점 파일을 두고 다름 · 같음(`[1m]` 꼬리 포함) · 파일 없음 세 경우를 단언한다(`hooks/tests/test_eval_baseline.py`). 깨진 파일은 실제 환경 step에서 손으로 본다 (← 테스트 계획)
- 결과 채점 쪽: eval 재료라 단위 테스트를 두지 않는다. 형식 확인 · 허가 확인(`--max-cost-usd 0`) · `evals/check_outcome.py` · 파일럿 답과 판정을 사람이 대조한다 (← 테스트 계획)

## 배포와 롤백

- 버전을 올리지 않는다. 알림 줄은 다음 릴리스로 설치본에 들어간다. 되돌리기는 `harness-doctor` §11과 스크립트를 지우는 PR 하나다. 기준점 파일은 남겨도 해가 없다 (← 우리 칸)
- 결과 채점 쪽은 개발 쪽 파일만이라 설치본에 영향이 없다 (← 맥락)

## ADR 문턱을 못 넘은 기술 결정

- `eval-tally.py`는 기존 출력 꼴을 지우지 않고 결과표 꼴을 더한다(첫 점검 결과를 다시 셀 수 있게). 주체: 검증 세션 (← 검증 세션)
- 흐름 단계의 넘김 파일은 `scaffold.sh`가 만든다(이력 파일 안 씀). 주체: 트랙(`evl-flow-stages`) (← 4. 고른 안과 버린 안)
