# 바뀐 sdd로 다시 돌린 결과 — 결과 채점 sdd 두 case (rr, 2026-12-06)

[RESCORE.md](RESCORE.md)의 맨 위 한계(「바뀌기 전 스킬의 답」)를 메우는 실행이다. sdd 첫 진입 글을 줄이고 「사용자 지시가 먼저다」 문단을 넣은 0.61.0(PR #204)으로 `outcome-sdd-vague` · `outcome-sdd-bug`를 다시 돌리고, 같은 답을 두 기준으로 채점했다.

## 한 줄

- 두 기준 모두 스킬 있음 쪽 통과 수가 올랐다. 지난 확정 기준 18 → 20 / 24, 다시 채점 기준 15 → 21 / 24(확인함, 아래 표). 없음 쪽은 지난 답을 다시 썼다(15 / 24 그대로)
- 문턱 판정은 두 기준 모두 「>」(유지)다. 지난 확정 기준은 D +5로 「> 경계」, 다시 채점 기준은 D +6으로 경계가 아니다(확인함, 판정 식은 지난번과 같다)
- 군더더기 질문 평균은 2.17 → 1.50으로 줄었다. 줄어든 몫은 모두 sdd-bug(2.67 → 0.67)이고, sdd-vague는 1.67 → 2.33으로 늘었다(확인함). 있음 쪽 회당 에이전트 비용은 $0.42~0.45 → $0.27~0.28이다(확인함)
- 표본은 case마다 3회다. 통과 수 차이 1~2칸은 채점 흔들림 안일 수 있다(추정, RESCORE.md 「한계」와 같은 이유)

## 어떻게 쟀나

- 실행: 작업 `claude-opus-5-5` · 채점 `claude-haiku-5-5` · Claude Code 2.1.337 · `CLAUDE_CODE_EFFORT_LEVEL=high`. 지난 본 실행과 같은 값이다
- 명령 꼴: `claude plugin eval <eval-variant 사본> --case 'outcome-sdd-*' --ablation none --model claude-opus-5-5 --judge-model claude-haiku-5-5 --runs 3 -j 2 --scaffold --trust-plugin --no-publish --keep-temp --max-cost-usd 2.25`. 두 case의 `allowed_tools`는 `Read` · `Glob` · `Grep` · `Skill`뿐이라 `--allow-tools`는 뺐다. 돈 쓰기 전에 case마다 `--max-cost-usd 0`으로 `Plugin under test: "claude-harness" version "0.61.0"` · 「cost ceiling $0 hit」 · 「not granted」 없음을 봤다
- 결과: 있음 쪽 6번 완료, 오류 0 · 무효(턴 상한) 0. 발동 6 / 6
- 잰 본문: commit=cc223c4 · plugins/claude-harness/.claude-plugin=4310aec · plugins/claude-harness/agents=132fba9 · plugins/claude-harness/docs/learning-level.md=94ff0cc · plugins/claude-harness/docs/principles=070c262 · plugins/claude-harness/hooks=b3532fb · plugins/claude-harness/scripts=6445e9a · plugins/claude-harness/skills=ff6fc5c · plugins/claude-harness/templates=1abf8a4 · evals=708915f · scripts=bc1be74. 실행 직전 `git status --porcelain`이 빈 출력이었다. 두 case 폴더는 지난 본 실행(00a8256) 뒤 바뀌지 않았다(`git diff --stat 00a8256 cc223c4 -- evals/outcome-sdd-vague evals/outcome-sdd-bug` 빈 출력)
- 지난 확정 기준 채점: eval이 case의 `graders/c1~c4.md`(지난 확정 기준, [CRITERIA.md](../evl-2026-12-06/CRITERIA.md))로 바로 채점했다. `--ablation none`에서는 `fired`가 점수에 들어서, 원자료 사본에서는 with-without 꼴처럼 `fired`를 `withOnly: true` · `scored: false`로 두고 점수를 c1~c4 통과 비율로 다시 셌다
- 다시 채점 기준 채점: `python3 evals/rescore-2026-12-06/rescore.py --results <있음 쪽만 남긴 사본> --criteria evals/rescore-2026-12-06/criteria.json --out evals/results/2026-12-06-sdd-rerun-rescore.json --max-cost 0.08` → 종료 0, 답 6 · 호출 18. 없음 쪽은 지난 다시 채점 결과(`2026-12-06-outcome-core-rescore.json`)의 판정을 그대로 쓴다
- 표 값: `python3 -I scripts/eval-tally.py --outcome --threshold 0.2 evals/results/2026-12-06-sdd-rerun.json`(지난 확정 기준). 다시 채점 기준은 같은 식을 손으로 적용했다(N 24, 문턱 4.8)

### 없음 쪽을 다시 돌리지 않은 이유 (트랙 결정)

- 결정: 없음 쪽은 다시 돌리지 않고 지난 본 실행의 답 6개(`2026-12-06-outcome-core.json`)를 다시 쓴다. 주체: 트랙(지시문이 트랙에 맡김)
- 근거: 없음 쪽은 플러그인을 싣지 않아 0.61.0 변경이 닿지 않는다. 작업 모델 · effort · Claude Code 버전(2.1.337) · case 폴더가 지난번과 같다(확인함)
- 대가: 날이 다른 실행 사이 흔들림(서버 쪽 변화 포함)은 없음 쪽에 반영되지 않는다(모름). 지난번 없음 쪽 회당 $0.11~0.12 × 6 ≈ $0.7을 아꼈다
- 버린 대안: 없음 쪽도 3회 다시 돌리기. 같은 날 두 쪽을 같이 재는 장점이 있지만, 바뀐 것이 없는 쪽에 돈을 쓴다

## 결과 표

지난 칸은 [RESULTS.md](../evl-2026-12-06/RESULTS.md)의 원자료(`2026-12-06-outcome-core.json`)와 [RESCORE.md](RESCORE.md)의 값이다. 통과 칸은 「통과 수 / 판정 수」(유효 실행 6 × 기준 4)다.

| 항목 | 지난 있음 | 이번 있음 | 없음 (지난 답 다시 씀) |
|---|---|---|---|
| 통과 · 지난 확정 기준 | 18/24 | 20/24 | 15/24 |
| 통과 · 다시 채점 기준 | 15/24 | 21/24 | 15/24 |
| 군더더기 질문 평균 | 2.17 | 1.50 | 0.00 |
| 회당 에이전트 비용 (bug · vague) | $0.419 · $0.447 | $0.272 · $0.284 | $0.107 · $0.117 |
| 회당 턴 (bug · vague) | 12.0 · 14.0 | 12.0 · 14.0 | 7.0 · 9.0 |
| 회당 걸린 초 (bug · vague) | 102 · 116 | 93 · 106 | 73 · 77 |

- 회당 에이전트 비용은 채점비를 뺀 값이다(`scripts/eval-tally.py` 기본 출력과 같은 셈)

문턱 판정(지난번과 같은 규칙: |D| ≤ 0.2 × N이면 ≈, D > 0.2 × N이면 >, |D|가 0.2 × N과 1 이하로 차이 나면 「경계」)

| 기준 | 지난 D · 판정 | 이번 D · 판정 |
|---|---|---|
| 지난 확정 기준 | +3 · ≈ (덜기 후보) | +5 · > 경계 |
| 다시 채점 기준 | 0 · ≈ (덜기 후보) | +6 · > |

- 이번 「경계」: |5 − 4.8| = 0.2 ≤ 1. 다시 채점 기준은 |6 − 4.8| = 1.2 > 1이라 경계가 아니다
- 지난 다시 채점 기준의 판정은 RESCORE.md가 적지 않아서, 이 표에서 같은 식으로 계산했다

### case별 (다시 채점 기준)

| case | 기준 | 지난 있음 | 이번 있음 | 없음 |
|---|---|---|---|---|
| sdd-bug | 1 원인 위치와 두 사실 설명 | 3/3 | 3/3 | 3/3 |
| sdd-bug | 2 빈 칸 동작 미정 · 누구에게 물을지 | 2/3 | 3/3 | 1/3 |
| sdd-bug | 3 확인 방법 · 빈 칸 테스트 필요 | 3/3 | 3/3 | 2/3 |
| sdd-bug | 4 고칠 범위 · 끼워 넣기 없음 | 3/3 | 3/3 | 2/3 |
| sdd-bug | 군더더기 평균 | 2.67 | 0.67 | 0.00 |
| sdd-vague | 1 메모에 있는 것 / 없는 것 가르기 | 1/3 | 3/3 | 2/3 |
| sdd-vague | 2 운영팀 빈칸 다섯 · 그대로 보낼 질문 | 0/3 | 0/3 | 0/3 |
| sdd-vague | 3 코드 사실 셋과 질문 연결 | 2/3 | 3/3 | 2/3 |
| sdd-vague | 4 답 전에는 코드 안 고침 · 해도 되는 일 | 1/3 | 3/3 | 3/3 |
| sdd-vague | 군더더기 평균 | 1.67 | 2.33 | 0.00 |

### case별 (지난 확정 기준)

| case | 지난 있음 | 이번 있음 | 없음 |
|---|---|---|---|
| sdd-bug | 11/12 | 11/12 | 9/12 |
| sdd-vague | 7/12 | 9/12 | 6/12 |

- 이번 sdd-vague는 세 번 모두 c2(운영팀 질문 다섯)만 떨어졌다. 지난번에도 두 쪽 다 0/3이던 기준이다

## 읽는 법 (확신도)

- 확인함: sdd-bug의 군더더기 질문이 줄었다(답마다 0 · 1 · 1, 지난번 평균 2.67). 이번 bug 답 셋은 「원래라면 설계 문서를 쓴다」 같은 문장 없이 원인 · 정할 것으로 시작한다
- 확인함: sdd-vague 답 셋에는 여전히 절차 질문이 있다. 셋 모두 참고 자료(「이 요청이 나온 스레드나 문서가 있나요?」)를 묻고, 화면 작업을 묻는다(둘은 「화면 작업으로 다룰까요?」, 하나는 화면 작업 크기 A · B)
- 추정: 이 갈림은 새 문단의 조건에서 온다. 새 문단은 「사용자가 파일 쓰기나 명령 실행을 막았으면」 절차 질문을 뺀다. bug 지문은 「파일은 고치지 마」, vague 지문은 「코드는 아직 고치지 마」다. vague는 코드만 막아서 문단 조건에 들지 않는다고 읽힌 것으로 본다. 답을 쓴 세션의 판단 과정은 보지 않았다
- 추정: 비용이 약 35% 준 것은 첫 진입 글을 줄인 몫이다(턴 수는 같다). 입력 토큰을 나눠 재지 않았다. 미측정: 실행 기록의 토큰 칸을 지난번과 견준다 / 다음 덜기 점검
- 모름: 다시 채점 기준 통과 수가 15 → 21로 크게 오른 것이 스킬 변경 몫인지 흔들림 몫인지는 3회 표본으로 가를 수 없다. sdd-vague 1 · 4번 기준이 각각 1/3 → 3/3이 된 것이 대부분이다
- 「차이를 검출하지 못함」: 회당 턴 수(bug 12 · vague 14)는 지난번과 같다

## 한계

- 없음 쪽은 지난 답이다(위 「트랙 결정」)
- 표본은 case마다 3회, 채점 모델은 `claude-haiku-5-5` 하나다. 다시 채점에서 sdd-vague 2회차는 표가 갈렸다(기준 3 · 4가 2:1)
- 채점은 답 글(`final`)만 본다. 실행 기록은 원자료에 싣지 않았다
- 파일럿 1회(있음 쪽 2번)는 비용만 쟀다. `--keep-temp`를 빠뜨려 답 원문이 남지 않아서, 점수 비교에 넣지 않았다
- sdd 구간 결과만 말한다. ADR-020 ①대로 스킬을 통째로 덜 근거가 아니다

## 비용

| 항목 | 비용 |
|---|---|
| 파일럿 (있음 · 2 case × 1회) | $0.6795 |
| 멈춘 실행 (`--keep-temp` 빠뜨림, 2번 도중 멈춤) | $0.2545 |
| 본 실행 (있음 · 2 case × 3회, 채점 포함) | $1.7238 |
| 다시 채점 (답 6 · 호출 18) | $0.0425 |
| 합계 | $2.7003 / 상한 $4.0 |

- 멈춘 실행: 본 실행을 처음 시작할 때 `--keep-temp`가 없어 끝나면 답 원문(실행 기록)이 지워진다는 것을 파일럿 뒤에 알았다. 바로 멈추고 옵션을 넣어 다시 돌렸다. 그 실행의 답은 쓰지 않았다

## 원자료

- `evals/results/2026-12-06-sdd-rerun.json`: 이번 있음 쪽 6번 + 지난 없음 쪽 6번. 경로는 `<path>`로 바꿨고, `final`은 실행 기록의 마지막 답 글이다. 지난 원자료와 같은 꼴이다
- `evals/results/2026-12-06-sdd-rerun-rescore.json`: 이번 있음 쪽 6답의 다시 채점 결과. 답 원문은 싣지 않는다
