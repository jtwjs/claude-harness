# ARCHITECTURE — ana: explain 학습용 필수 그림을 실물 단계 그림으로

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(2판 최종본) · [PRD.md](PRD.md) · [ADR.md](ADR.md)의 ADR-059. 줄 번호는 f1a6dad(0.71.1) 기준 (← 검증 세션)

## 개요

explain 학습용 그림 규칙에서 비유 그림 필수를 빼고, 새 그림 종류 `trace`(실물 단계 그림)를 큰 그림 · 개념 층 · 원리 층에 필수로 둔다. 비유는 선택이 되어 이유 표시 · 돕는 실물 그림 짝을 단다. 「~같다」 칸은 「한 장면」 칸이 된다. 검사 · 렌더 점검 · 틀 · 규칙 글이 같이 바뀐다. 주간 복습 꼴 · 퀴즈 · 결과 저장 JS · 저장 경로는 그대로다 (← 1. 한 줄 요약 · 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  SK["SKILL.md<br/>칸 채우기 · 저장 절"]:::chg
  FK["references/figure-kinds.md<br/>trace 조각(새) · 비유 기준"]:::chg
  LL["references/learn-look.md<br/>부품 표 · data-kind"]:::chg
  AM["references/area-map.md<br/>「한 장면」"]:::chg
  LT["assets/learn-template.html<br/>세 자리 trace · CSS"]:::chg
  WT["assets/weekly-template.html<br/>trace CSS만"]:::chg
  LC["scripts/learn_check.py<br/>trace 갈래 · analogy · like"]:::chg
  LS["scripts/learn_shot.py<br/>찍는 대상"]:::chg
  T["hooks/tests/explain-learn-check.sh · explain-learn-shot.sh"]:::chg
  SK --> FK
  SK --> LL
  SK --> AM
  SK --> LT
  SK --> LC
  SK --> LS
  T --> LC
  T --> LS
  T --> LT
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

- `SKILL.md`: 학습용 절차 글. 세 자리 필수 그림 · 비유 기준 넷 · 「한 장면」 · 검사 · 렌더 점검을 부르는 줄을 바꾼다. 범위 · 보고 · 재시도 · 기본값 줄은 남기고 「~같다」 기본값 줄만 「한 장면」으로 바꾼다 (← 검증 세션)
- `figure-kinds.md`: 그림 종류 고르기와 조각의 정본. `trace` 절을 새로 두고 「비유 그림」 절을 선택 · 기준 · 이유 표시 · 짝 · 자기 점검 목록으로 바꾼다 (← 4. 고른 안과 버린 안)
- 틀 둘: 학습용 틀은 세 자리 `trace` 조각 · `trace` CSS를 갖고 비유 조각 · 쉬운 말 조각 CSS를 뺀다. 주간 틀은 그림 CSS를 학습용과 같이 두므로 `trace` CSS만 더한다(주간 카드도 `figure-kinds.md` 종류를 쓸 수 있다) (← 검증 세션)
- `learn_check.py`: 저장한 HTML 하나를 읽기만 한다. 학습용 꼴에 `trace` 갈래를 더하고 `analogy` · `like` 갈래를 ADR-059 결정 5 · 7대로 바꾼다 (← 4. 고른 안과 버린 안)
- `learn_shot.py`: 렌더 점검. 찍는 대상만 바꾼다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  M["모델: 학습용 틀 채움<br/>세 자리 trace · 비유 0~n"]:::chg --> H["YYYY-MM-DD-slug.html"]
  H --> C{"learn_check.py<br/>trace · analogy · like 갈래"}:::chg
  C -- 종료 0 --> S["learn_shot.py<br/>trace + analogy 그림 찍기"]:::chg
  S --> V["모델: 렌더 뒤 점검 목록<br/>실물 그림 줄 더함"]:::chg
  H --> B["브라우저: 단계 엔진 · 퀴즈 JS(그대로)"]
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

## 경계 · 의존 방향

- 개발 쪽(`hooks/tests/`) → 플러그인(`plugins/claude-harness/skills/explain/`). 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다 (← 검증 세션, 루트 CLAUDE.md 구조 절)
- `learn_shot.py`는 `learn_check.py`의 `TreeBuilder`를 불러온다(`scripts/learn_shot.py:33`). `TreeBuilder` · `Node`의 이름과 동작은 바꾸지 않는다 (← 검증 세션)
- 플러그인 글에서 하네스 레포 ADR을 가리킬 때 앞에 「하네스 레포」를 붙인다 (← 검증 세션, 루트 CLAUDE.md 구조 절)

## 상태 관리 규약

- 상태는 파일뿐이다: 저장 폴더의 HTML · 틀린 목록. 이번 변경은 새 상태를 만들지 않는다. 비교 장 하나가 저장 폴더에 새 이름으로 더해진다 (← 검증 세션)

## 불변 규칙

- 틀 안 `<script>`(단계 엔진 · 퀴즈 · 결과 저장)를 바꾸지 않는다. 학습용 틀과 주간 틀의 `<script>`는 글자 그대로 같다(ADR-058 결정 5) (← 우리 칸)
- `learn_check.py`의 종료 코드 뜻 · 주간 꼴 갈래 · `title` · `chars` · `claim` · `cast` · `callback` · `anchor` · `stack` · `terms` 갈래는 그대로다 (← 우리 칸)
- `learn_shot.py`의 종료 코드 뜻 · Aside 찾는 차례 · 임시 폴더 · 입력 HTML 안 고침은 그대로다(ADR-057 결정 5 · 6) (← 검증 세션)
- `learn_path.py`는 바꾸지 않는다 (← 우리 칸)
- 이미 만든 학습 HTML은 고치지 않는다. 저장 폴더에서 14일이 안 된 파일을 지우거나 덮어쓰지 않는다 (← 우리 칸)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/scripts/learn_check.py` | `trace` 갈래(새) · `analogy` 갈래(자리 줄 · 쉬운 말 조각 줄 지움, 이유 표시 · 짝 줄 더함) · `like` 갈래(「장면:」 · 「한 장면」) · docstring | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/scripts/learn_shot.py` | 찍는 대상 `trace` + `analogy`(콜백 제외) · 없으면 「찍을 그림 없음」 · docstring | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/assets/learn-template.html` | 「큰 그림 · 실물」 장 · 개념 · 원리 층 그림 칸 첫 장을 `trace` 조각으로 · `trace` CSS · 비유 조각과 쉬운 말 조각 CSS 지움 · 도착 표 열 머리 · 지도 행 「장면:」 · 채움 주석 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/assets/weekly-template.html` | `trace` CSS(학습용과 같은 글자) | (← 검증 세션) |
| `plugins/claude-harness/skills/explain/references/figure-kinds.md` | 「실물 단계 그림(`trace`)」 절(새) · 고르는 규칙 · 종류 표 · 「비유 그림」 절 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/references/learn-look.md` | 부품 표 · `data-kind` 목록 · 배역 색 줄의 쉬운 말 조각 | (← 검증 세션) |
| `plugins/claude-harness/skills/explain/references/area-map.md` | 「~같다」 → 「한 장면」 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/SKILL.md` | 칸 채우기(12살 단락 · 실물 그림 · 비유 · 큰 그림 · 「한 장면」 · 그림 칸) · 저장 절 6 · 7 · 기본값 | (← 검증 세션) |
| `hooks/tests/explain-learn-check.sh` · `hooks/tests/explain-learn-shot.sh` | 검증 세션이 쓴다(견본을 새 꼴로) | (← 테스트 계획) |
| 버전 파일 · `docs/changes/0.72.0.md` · `docs/glossary.md` | 0.71.1 → 0.72.0 · 바뀐 것 · 용어 줄 | (← 검증 세션) |

## 요청 하나 따라가기

입력: 원리 층 실물 그림 하나(가린 샘플). 코드 두 줄 `queryClient.setQueryData(['todos'], next)` · `await api.post(todo)`, 영역 상자 셋 `useQuery 캐시` · `서버` · `화면`, `data-steps="2"` (← 검증 세션)

1. 모델이 틀의 `#fig-principle-trace` 조각을 채운다. 1번 줄 `data-hl="1"`, 2번 줄 `data-hl="2"`. `useQuery 캐시` 상자에 값 조각 `todos 3개`(`data-on="1-"`), `서버` 상자에 `POST todo`(`data-on="2-"`) (← 10. 상세 설계)
2. `learn_check.py`가 `trace` 갈래를 돈다: 원리 층에 콜백 아닌 `trace` 있음 · 상자 3 · 이름 셋 다 머리 글과 같음 · 줄 2 · 단계 1 · 2마다 켜진 줄 있음 · `data-on` 값 조각 2 → 줄 없음 (← 8. 상황별 동작)
3. 2번 줄 `data-hl`을 떼면 `trace: fig-principle-trace · 단계 2에 켜진 줄(.ln[data-hl]) 없음` (← 8. 상황별 동작)
4. 검사가 종료 0이면 `learn_shot.py`가 이 그림을 단계 1 · 2를 펼쳐 한 장으로 찍는다 (← 4. 고른 안과 버린 안)

## 테스트 전략

- 검사는 셸 테스트가 견본 HTML로 종료 코드와 줄을 단언한다(지금 `explain-learn-check.sh` 꼴). 지금 견본의 비유 세 자리를 `trace` 세 자리로 바꾸고, 비유 하나를 더한 견본을 따로 만든다. 지금 비유 필수 · 쉬운 말 조각을 단언하는 테스트는 지우거나 새 꼴로 바꾼다 (← 테스트 계획)
- 렌더 점검은 가짜 Aside(지금 `explain-learn-shot.sh` 꼴)로 경로 줄 수를 단언한다 (← 테스트 계획)
- AC-11은 학습용 틀 그대로를 검사에 넣는다 (← 테스트 계획)
- AC-14는 실제 환경 step에서 검증 세션이 비교 장을 만들어 검사 · 렌더 점검하고 Aside로 연다 (← 테스트 계획)

## 배포와 롤백

- 배포: 머지 뒤 지휘가 릴리스 · 설치를 정한다. 설치가 바뀌기 전 세션은 옛 규칙으로 학습용을 만든다 (← 12. 배포와 롤백)
- 롤백: PR 되돌리기 하나. 새 꼴로 만든 학습 HTML은 옛 검사에서 비유 자리 줄로 걸리지만 읽기는 된다(자기완결 HTML) (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 지도 행 클래스 이름은 `span.map-like` 그대로 두고 글만 「장면:」으로 바꾼다. 이유: 클래스 이름을 바꾸면 두 틀의 CSS 셀렉터와 검사까지 바뀌는데, 뜻은 글 머리 「장면:」이 진다. 좁은 폭에서 도착 표 넷째 칸 앞에 CSS가 붙이는 머리 글(`assets/learn-template.html:290`)도 「한 장면」으로 바꾼다. 주체: 검증 세션(구현 선택) (← 검증 세션)
- 쉬운 말 조각 · 옛 비유 조각의 CSS는 학습용 틀에서 지우고, 다리 · 깨지는 곳 · 장면 CSS는 남긴다(비유가 선택으로 남으므로). 이유: 쓰이지 않는 부품을 틀에 두면 채우는 세션이 다시 쓴다. 주체: 검증 세션(구현 선택) (← 검증 세션)
- 원리 층 기본 `code` 카드(고장 단계 · 확대 창)는 그대로 둔다. 실물 그림은 그림 칸 첫 장에 더한다. 이유: 원리 층 본문의 「그럴듯한 첫 해법 → 깨지는 입력 → 고친 방법」 흐름은 그 카드가 맡는다. 주체: 검증 세션(구현 선택) (← 검증 세션)
- 이유 표시의 사람 눈 글자(「비유를 둔 이유: 크기 감각」 등)는 CSS가 `data-why` 값으로 그림 제목 뒤에 붙인다. 주체: 검증 세션(구현 선택) (← 검증 세션)
