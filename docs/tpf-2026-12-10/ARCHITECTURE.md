# ARCHITECTURE — tpf

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(최종본 d00e3f3). 레포 구조는 루트 `CLAUDE.md` 「구조」 그대로다. 이 기능은 플러그인 스킬 안에 스크립트 둘을 더하고 글 · 틀을 고친다 (← 검증 세션)

## 개요

튜토리얼 스킬이 연관 페이지 찾기와 틀 검사를 에이전트 손에서 스크립트로 옮긴다. request-map은 같은 검사를 지운 쪽으로 쓴다. 학습용 틀은 사전 시험 잠김 조건 한 줄과 주석만 바뀐다. (← 1. 한 줄 요약)

## 계층 배치

```mermaid
flowchart TB
  subgraph 스킬 글
    TS[tutorial/SKILL.md]:::chg
    PM[tutorial/references/page-map.md]:::chg
    RS[request-map/SKILL.md]:::chg
  end
  subgraph 스크립트
    PA[tutorial/scripts/page_api.py 새로]:::new
    PC[tutorial/scripts/part_check.py 새로]:::new
    LP[explain/scripts/learn_path.py 주석]:::chg
  end
  subgraph 틀
    TT[tutorial/assets/tutorial-template.html]
    LT[explain/assets/learn-template.html]:::chg
  end
  TS --> PA
  TS --> PC
  RS --> PC
  PC -- 읽기 --> TT
  TS -- 복사 --> TT
  TT -- 첫 style · script 끼움 --> LT
  classDef new fill:#e6f4ea
  classDef chg fill:#fff4e5
```

- 스킬 글: 에이전트가 언제 무엇을 부르는지 정한다. 페이지 세기 · 묶기 · 이동 증거는 여기 남는다 (← 4. 고른 안과 버린 안)
- `page_api.py`: 페이지 파일 목록을 받아 API와 연관 페이지를 낸다. 대상 레포는 읽기만 한다 (← 3. 전체 구조)
- `part_check.py`: 결과 HTML과 튜토리얼 틀의 `data-part` 수를 이름별로 대조한다. 둘 다 읽기만 한다 (← 3. 전체 구조)
- 틀: 튜토리얼 틀은 바뀌지 않는다. 학습용 틀은 사전 시험 처리 한 곳과 복습 칸 주석만 바뀐다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  A[에이전트: 페이지 파일 목록] --> PA[page_api.py]
  R[(대상 레포 .ts/.tsx/.js/.jsx · tsconfig/jsconfig)] -. 읽기 .-> PA
  PA -- JSON stdout --> A2[에이전트: 연관 칸 · 8할 API 줄]
  A2 --> H[결과 HTML 저장]
  H --> PC[part_check.py]
  T[(튜토리얼 틀)] -. 읽기 .-> PC
  PC -- 종료 0/1 · 이름별 수 --> A3[에이전트: 끝 / 다시 쓰기 1번 / 차이 보고]
```

## 경계 · 의존 방향

- 플러그인 스크립트는 개발 쪽 파일(`hooks/` 테스트 등)을 불러오지 않는다(루트 `CLAUDE.md` 「구조」) (← 검증 세션)
- `part_check.py`는 틀 경로를 자기 파일 위치에서 계산한다(`../assets/tutorial-template.html`). 설치본에서도 같은 꼴이다 (← 검증 세션)
- `page_api.py`는 레포 루트 밖 파일 · 레포 밖을 가리키는 링크를 읽지 않는다. 출력 경로는 레포 기준 상대 경로만이다 (← 8. 상황별 동작)

## 상태 관리 규약

- 두 스크립트 모두 상태를 남기지 않는다. 파일을 쓰지 않고 stdout · stderr · 종료 코드만 낸다 (← 검증 세션)

## 불변 규칙

- 튜토리얼 틀의 `data-part="page-map"` 7곳과 이름은 그대로다(ADR-050 결정 6) (← 우리 칸)
- 학습용 틀 첫 `<style>` · `<script>` 블록의 함수 · 이벤트 이름(`lrn:slide` 등)은 그대로다. 사전 시험 처리에 조건만 더한다 (← 우리 칸)
- 연관 페이지 찾는 법은 ADR-050 D3 그대로다. 스크립트는 그 규칙을 옮긴 것이고 규칙을 바꾸지 않는다 (← 맥락)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/tutorial/scripts/page_api.py` | 새로. 연관 페이지 찾기 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/tutorial/scripts/part_check.py` | 새로. 고정 표시 수 대조 | (← 4. 고른 안과 버린 안) |
| `hooks/tests/tutorial-page-api.sh` | 새로. AC-1~4 | (← 테스트 계획) |
| `hooks/tests/tutorial-part-check.sh` | 새로. AC-5 | (← 테스트 계획) |
| `plugins/claude-harness/skills/tutorial/SKILL.md` | 「틀과 저장」 · 재시도 상한 · 보고 형식에 두 스크립트 | (← 8. 상황별 동작) |
| `plugins/claude-harness/skills/tutorial/references/page-map.md` | 「연관 페이지 찾기」에 스크립트 부르기, 빈칸 8줄 | (← 8. 상황별 동작) |
| `plugins/claude-harness/skills/request-map/SKILL.md` | 「틀과 저장」 2번에 그림 id, 저장 뒤 검사 | (← 8. 상황별 동작) |
| `plugins/claude-harness/skills/explain/assets/learn-template.html` | 사전 시험 잠김 조건 · 복습 칸 주석 | (← 8. 상황별 동작) |
| `plugins/claude-harness/skills/explain/scripts/learn_path.py` | 주석 두 곳(「짝 원본」 → 「짝 HTML」) | (← 맥락) |

## 요청 하나 따라가기

앱 화면이 있는 레포로 `/tutorial`을 부르면 이렇게 지난다 (← 3. 전체 구조)

1. 에이전트가 `page-map.md` 「페이지 세기」대로 페이지 파일 목록을 만든다(모달 · 개발용 · 문서 틀 뺌).
2. `python3 page_api.py <레포 루트> <페이지 파일 …> [--skip 레이아웃 이름 …]`을 한 번 부른다.
3. 스크립트가 페이지마다 본문 이름에서 시작해 가져온 이름의 정의 본문을 따라가고, 요청 클라이언트를 부르는 정의(API 함수)에서 멈춘다. 8할 이상이 부르는 API는 `common`으로 뺀다.
4. 에이전트가 JSON으로 페이지 표 연관 칸과 들어가기의 「거의 모든 페이지가 부르는 API」 줄을 채우고 저장한다.
5. `python3 part_check.py <결과 HTML>`이 `page-map` 수를 틀과 대조한다. 다르면 에이전트가 틀에서 한 번 다시 쓰고 다시 대조한다.

## 테스트 전략

- 스크립트 둘은 `hooks/tests/` 셸 테스트로 덮는다. 레포 「필요한 테스트」 (바) 실제로 겪은 문제(파일 단위로 넓게 잡힘 · 문자열 속 이름 · 고정 표시 0개)와 (라) 레포 밖 읽기 막기, 정상 하나 (← 테스트 계획)
- 두 테스트 파일 이름에 스크립트 파일 이름이 글자로 들어가 `hooks/test-map.tsv`의 `skills/*/scripts/** {mentions}` 줄로 골라진다. 표는 고치지 않는다 (← 검증 세션)
- 스킬 글 · 틀 주석은 grep으로, 사전 시험 잠김은 헤드리스 Chrome으로, 끝까지 확인 몫은 실제 환경 두 번으로 본다 (← 테스트 계획)

## 배포와 롤백

- 다음 플러그인 릴리스로 나간다. 버전은 이 PR에서 올리지 않는다(릴리스 스크립트 몫) (← 검증 세션)
- 되돌리기: PR 하나를 되돌리면 된다. 스크립트 둘은 새 파일이고 다른 스킬이 기대지 않는다. 학습용 틀은 조건 한 줄이라 되돌려도 원래 동작(링크로 가면 잠김)으로 돌아갈 뿐이다 (← 검증 세션)

## ADR 문턱을 못 넘은 결정

- 스크립트 실패 시 동작(tpf-script-failure) · 고정 표시 수 다름 시 동작(tpf-part-mismatch): 스킬 글 몇 줄이라 되돌리기 싸다. 주체: 사용자(2026-12-10, AI 추천 수용) (← 9. 열린 질문과 누가 정하나)
- 스크립트 입력을 페이지 파일 목록으로 하고 페이지 세기는 에이전트에 남김: 주체 트랙 (← 4. 고른 안과 버린 안)
- 출력은 JSON 한 덩어리(stdout): 에이전트와 테스트가 같은 꼴을 읽는다. 주체 트랙 (← 검증 세션)
- 요청 클라이언트 인스턴스(`<라이브러리>.create(...)`)는 API 함수가 아니라 클라이언트로 본다. 안 그러면 모든 API가 인스턴스 이름 하나로 모여 8할 API로 빠진다. 감싸기 함수(`request(url)`)가 있는 레포는 `--client`로 넘긴다. 주체 트랙 (← 검증 세션)
- 8할 API는 「두 페이지 이상이 부르고, 넘긴 페이지 수의 8할 이상」으로 센다. 「8할 이상」만 두면 페이지 하나를 넘길 때 모든 API가 빠진다. 대가: 페이지 둘인 레포에서 둘 다 부르는 API는 연관이 아니라 8할 API로 빠진다. 주체 트랙(구현 세션 짚음, step 1) (← 검증 세션)
- API 함수는 요청 클라이언트를 첫 인자가 글자 그대로의 문자열(주소)인 꼴로 부르는 정의다. 첫 인자가 모두 변수 · 객체면 감싸기(클라이언트)로 보고, 따라가기는 감싸기 안으로도 들어간다. 실제 환경 사전 확인에서 인스턴스 생성 함수 → 공용 get/post → API 모듈 세 층 견본이 공용 get/post를 API로 잡아 연관이 한 이름으로 모였다. 위 「`<라이브러리>.create(...)`는 클라이언트」 줄을 이 줄이 넓힌다. 대가: 주소를 변수에 담아 넘기는 API 함수는 감싸기로 보여 빠진다. 주체 트랙(step 3) (← 검증 세션)
