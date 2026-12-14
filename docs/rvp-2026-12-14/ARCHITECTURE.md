# ARCHITECTURE — rvp: explain 복습 past를 푼 같은 갈래 학습으로

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(2판 최종본) · [PRD.md](PRD.md) · [ADR.md](ADR.md)의 ADR-060. 줄 번호는 15ae543(0.72.0) 기준 (← 검증 세션)

## 개요

저장 경로 스크립트 `learn_path.py`에 풀이 기록 경로 모드 `solved`를 더하고, `review`의 past 고르기에 거름 둘(풀이 흔적 · 같은 갈래)을 더한다. SKILL은 결과 줄을 받을 때 풀이 기록을 쓰라고 적는다. 층 구조는 그대로다 (← 1. 한 줄 요약 · 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  SK["SKILL.md<br/>복습 장 · 결과 줄 · 범위 줄"]:::chg
  LP["scripts/learn_path.py<br/>solved 모드 · past 거름 · 이름 꼴"]:::chg
  CC["hooks/conductor-context.sh<br/>그대로(.html만 셈)"]
  T["hooks/tests/explain-learn-path.sh"]:::chg
  SK --> LP
  CC --> LP
  T --> LP
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

- `SKILL.md`: 결과 줄을 받으면 `solved` · `wrong`을 어떤 순서로 부르고 무엇을 쓰는지, 복습 장이 past 줄을 어떻게 쓰는지 정한다 (← 검증 세션)
- `learn_path.py`: 경로만 낸다. 파일은 폴더 말고 만들지 않는다. `review`는 읽기만 한다 (← 4. 고른 안과 버린 안)
- `conductor-context.sh`: `list`를 부르고 `.html`만 센다. 바뀌지 않는다 (← 맥락)

## 데이터 흐름

```mermaid
flowchart LR
  RL["결과 줄<br/>대화"] --> SV["learn_path.py solved X.html"]:::new
  SV --> SF["X.solved(-N).md"]:::new
  RL --> WR["learn_path.py wrong X.html<br/>틀린 문항이 있을 때"]
  WR --> WF["X.wrong(-N).md"]
  SF --> RV["learn_path.py review 갈래"]:::chg
  WF --> RV
  H["X.html<br/>data-area"] --> RV
  RV --> OUT["past · wrong 줄"]
  classDef new fill:#e6f4ea,stroke:#1e8e3e
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

## 경계 · 의존 방향

- 개발 쪽(`hooks/tests/`) → 플러그인. 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다 (← 검증 세션, 루트 CLAUDE.md 구조 절)
- `skills/ledger-audit/scripts/audit_path.py`가 `learn_path`의 `_first_free` · `_second_brain` · `_under`를 불러온다. 세 함수의 이름과 동작은 바꾸지 않는다 (← 검증 세션)

## 상태 관리 규약

- 상태는 저장 폴더의 파일뿐이다: HTML · 틀린 목록 · 풀이 기록(새). 「풀었나」는 파일이 있나로만 가른다. 풀이 기록 글은 `review`가 읽지 않는다 (← 4. 고른 안과 버린 안)
- 저장 폴더 안 링크는 지금처럼 따라가지 않고 건너뛴다. 링크인 풀이 기록 · 틀린 목록은 풀이 흔적으로 세지 않는다 (← 8. 상황별 동작)

## 불변 규칙

- `new` · `wrong`의 출력 · 종료 코드를 바꾸지 않는다 (← 우리 칸)
- wrong 줄 고르기(같은 갈래 · 짝 HTML 링크 빼기 · 번호 순)를 바꾸지 않는다 (← 비목표)
- 갈래 없는 `review`는 past에 풀이 흔적 거름만 더한다. 갈래로 거르지 않는다 (← 8. 상황별 동작)
- 결과 줄 꼴 · 「결과 저장」 버튼 · 결과 파일 이름 꼴을 바꾸지 않는다 (← 비목표)
- `_first_free` · `_second_brain` · `_under` 이름과 동작을 바꾸지 않는다 (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/scripts/learn_path.py` | `LEARN_RE`에 `.solved(-N).md` · `solved` 모드(`wrong`과 같은 검사, 이름 꼬리만 다름) · `_review` past 거름 둘 · docstring | (← 3. 전체 구조) |
| `plugins/claude-harness/skills/explain/SKILL.md` | 복습 장 past 설명 · 저장과 결과 줄 4 · 범위 줄 둘(학습용 · 주간) | (← 6. 목표와 비목표) |
| `hooks/tests/explain-learn-path.sh` | AC-1~5 테스트(검증 세션이 쓴다) | (← 테스트 계획) |
| `docs/glossary.md` | 「풀이 기록」 한 줄(지휘 허락 뒤) | (← 검증 세션) |
| 버전 파일 셋 · `docs/changes/` | 0.73.0 · 바뀐 것 | (← 검증 세션) |

## 요청 하나 따라가기

입력: 오늘이 D, 저장 폴더에 `D-3-a.html`(BE, 퀴즈 있음) · `D-3-a.solved.md` · `D-3-b.html`(BE, 퀴즈 있음, 기록 없음) · `D-3-c.html`(FE, 퀴즈 있음) · `D-3-c.solved.md` (← 검증 세션)

1. `review BE`가 폴더를 한 번 훑어 링크 아닌 학습용 이름 꼴 파일을 고른다 (← 상황별 동작)
2. 3일 전 `.html` 가운데 퀴즈가 있는 것: a · b · c (← 맥락)
3. 풀이 흔적(`D-3-x.solved(-N).md` 또는 `D-3-x.wrong(-N).md`)이 있는 것: a · c (← 4. 고른 안과 버린 안)
4. `data-area`가 BE인 것: a (← 4. 고른 안과 버린 안)
5. 출력 `past\t<폴더>/D-3-a.html`. 7일 전은 보지 않는다 (← 8. 상황별 동작)

## 테스트 전략

- 셸 테스트가 임시 HOME · 임시 저장 폴더에 견본 파일을 두고 `learn_path.py`의 출력 줄과 종료 코드를 단언한다(지금 `explain-learn-path.sh`와 같은 꼴) (← 테스트 계획)
- 지금 테스트 `learn_review_picks_3day_and_wrong`이 「틀린 목록도 풀이 흔적」을 지킨다. 고치지 않는다 (← 테스트 계획)
- AC-6(SKILL 글)은 리뷰 대조와 사람이 실제 폴더로 한 번 돌린 출력으로 본다 (← 테스트 계획 · 사람이 볼 것)

## 배포와 롤백

- 배포: 머지 뒤 지휘가 릴리스 · 설치를 정한다. 세컨드브레인 세션에 새 이름 꼴(`.solved(-N).md`)을 지휘가 알린다 (← 12. 배포와 롤백)
- 롤백: PR 되돌리기 하나. 남은 `.solved.md` 파일은 옛 스크립트의 `list` · `review`가 이름 꼴 밖이라 보지 않는다. 지울 필요가 없다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 3일 전 후보가 거름에 다 걸리면 7일 전으로 넘어간다. 이유: 「3일 전, 없으면 7일 전」의 「없으면」을 거른 뒤 기준으로 읽는다. 주체: 검증 세션(구현 선택) (← 검증 세션)
- 풀이 기록 글은 결과 줄에서 후 꼬리(` · 후(<층>) …`)를 뗀 한 줄이다. 이유: 틀린 목록과 같게 후 글을 저장 폴더 기록에 옮기지 않는다(`SKILL.md:118`). 주체: 검증 세션(선례 따름) (← 검증 세션)
- `solved`는 `wrong`과 같은 검사(HTML이 저장 폴더에 있고 링크가 아님)를 같은 코드로 거친다. 이유: 두 모드가 이름 꼬리만 다르다. 링크 막기 테스트 하나가 둘을 지킨다. 주체: 검증 세션(구현 선택) (← 검증 세션)
