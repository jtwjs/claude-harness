# ARCHITECTURE — wrv: explain 「주간 복습」 꼴

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(3판 최종본) · [PRD.md](PRD.md) · [ADR.md](ADR.md)의 ADR-058. 줄 번호는 453a753(0.70.1) 기준 (← 검증 세션)

## 개요

explain 스킬에 두 번째 HTML 꼴 「주간 복습」을 더한다. 틀 · 검사 갈래 · 갈래 값은 주간 꼴만의 것이고, 퀴즈 · 결과 저장 JS와 저장 경로는 학습용과 같은 것을 쓴다. 학습용 꼴은 제목 검사 하나와 틀 제목 자리 글만 바뀐다 (← 1. 한 줄 요약 · 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  SK["SKILL.md<br/>학습용 절 · 주간 복습 절(새)"]:::chg
  LT["assets/learn-template.html<br/>제목 자리 글만 바뀜"]:::chg
  WT["assets/weekly-template.html(새)<br/>script는 학습용과 같은 글자"]:::new
  LP["scripts/learn_path.py<br/>갈래 값 「복습」 더함"]:::chg
  LC["scripts/learn_check.py<br/>title 갈래 · 주간 갈래 · --topics"]:::chg
  LS["scripts/learn_shot.py<br/>그대로(주간은 안 부름)"]
  T["hooks/tests/explain-learn-*.sh"]:::chg
  SK --> LT
  SK --> WT
  SK --> LP
  SK --> LC
  SK --> LS
  T --> LC
  T --> LP
  T --> WT
  classDef new fill:#e6f4ea,stroke:#1e8e3e
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

- `SKILL.md`: 언제 어느 틀을 쓰고 어느 스크립트를 어떤 인자로 부르는지 정하는 절차 글. 주간 복습 절은 범위 · 보고 형식 · 재시도 상한 · 애매할 때 기본값을 따로 적는다 (← 검증 세션 · 맥락)
- 틀 둘: 채움 자리만 가진 HTML. 모델이 복사해 채운다. 주간 틀의 `<script>`는 학습용 틀 `<script>`와 글자 그대로 같다 (← 4. 고른 안과 버린 안)
- `learn_path.py`: 저장 경로 · 틀린 목록 경로 · 복습 후보. 이번에는 짝 맺는 갈래 목록에 「복습」 하나만 더한다 (← 4. 고른 안과 버린 안)
- `learn_check.py`: 저장한 HTML 하나(주간이면 목록 파일 하나 더)를 읽기만 하고 걸린 것을 줄로 낸다. 꼴은 `<body data-form>`으로 가른다 (← 4. 고른 안과 버린 안)

## 데이터 흐름

```mermaid
flowchart LR
  J["주제 목록 JSON<br/>부르는 쪽"]:::new --> M["모델: 주간 틀 채움"]
  M --> H["YYYY-MM-DD-slug.html<br/>data-form=weekly · data-area=복습"]:::new
  H --> C{"learn_check.py<br/>HTML + --topics JSON"}:::chg
  J --> C
  H --> B["브라우저: 퀴즈 JS(그대로)"]
  B --> R["slug.result.txt<br/>꼴 그대로 · 꼬리 없음"]
  R --> N["노트 쪽 루틴(바뀌지 않음)"]
  classDef new fill:#e6f4ea,stroke:#1e8e3e
  classDef chg fill:#fef7e0,stroke:#f9ab00
```

## 경계 · 의존 방향

- 개발 쪽(`hooks/tests/`) → 플러그인(`plugins/claude-harness/skills/explain/`). 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다 (← 검증 세션, 루트 CLAUDE.md 구조 절)
- `learn_shot.py`는 `learn_check.py`의 `TreeBuilder`를 불러온다(`scripts/learn_shot.py:33`). `TreeBuilder` · `Node`의 이름과 동작은 바꾸지 않는다 (← 검증 세션)
- `learn_check.py`는 목록 파일을 읽기만 한다. 어떤 파일도 쓰지 않는다 (← 검증 세션)

## 상태 관리 규약

- 상태는 파일뿐이다: 저장 폴더의 HTML · 틀린 목록, 브라우저 다운로드 폴더의 결과 파일. 이번 변경은 새 상태를 만들지 않는다. 목록 파일은 부르는 쪽 것이다 (← 검증 세션)

## 불변 규칙

- 퀴즈 · 「결과 저장」 · 결과 줄 JS(`assets/learn-template.html:1516-1686`)를 바꾸지 않는다. 주간 틀은 같은 `<script>`를 쓴다 (← 우리 칸)
- `learn_path.py new` · `wrong` · `list`의 출력과 종료 코드를 바꾸지 않는다. `review`는 갈래 인자 「복습」만 새로 받는다 (← 우리 칸 · 4. 고른 안과 버린 안)
- 결과 파일 이름 꼴 `<HTML 이름에서 .html을 뺀 것>.result.txt`와 결과 줄 머리 `explain 학습용 결과 · `를 바꾸지 않는다 (← 우리 칸)
- `<body data-form>`이 없는 HTML(학습용)의 검사 갈래 · 줄 글 · 종료 코드는 지금 그대로다. 더하는 것은 `title` 갈래 하나다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/assets/learn-template.html` | `<title>` 자리 글을 `<h1>` 자리 글과 다른 글로 | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/assets/weekly-template.html` | 새로 만든다. 표지 · 표 · 갈래 칸 · 주제 카드 · 퀴즈 · 출처 · 결과 줄, `<script>`는 학습용과 같다 | (← 3. 전체 구조) |
| `plugins/claude-harness/skills/explain/scripts/learn_check.py` | `title` 갈래 · 주간 갈래(`topics` · `core` · `quiz` · `figs` · `order`) · `--topics` 인자 · 목록 파일 오류는 종료 2 | (← 4. 고른 안과 버린 안 · 8. 상황별 동작) |
| `plugins/claude-harness/skills/explain/scripts/learn_path.py` | `AREAS`에 「복습」 · docstring | (← 4. 고른 안과 버린 안) |
| `plugins/claude-harness/skills/explain/SKILL.md` | description · argument-hint · 「주간 복습」 절 · 저장 절 갈래 값 | (← 검증 세션) |
| `hooks/tests/explain-learn-check.sh` · `hooks/tests/explain-learn-path.sh` · 새 `hooks/tests/explain-weekly.sh` | 검증 세션이 쓴다 | (← 테스트 계획) |
| `hooks/test-map.tsv` | 주간 틀 줄 하나 더함 | (← 검증 세션) |
| `plugins/claude-harness/.claude-plugin/plugin.json` · `docs/changes/` | 버전 · 바뀐 것 | (← 검증 세션) |

## 요청 하나 따라가기

입력: 주제 2개 목록 `{"week":"2026-W50","topics":[{"area":"FE","name":"Next.js App Router 큰 그림(RSC · 'use client' 경계)","after":"서버 컴포넌트가 기본이고 'use client' 아래만 브라우저에서 돈다.","confused":"","wrong":[]},{"area":"UX","name":"폼 오류를 언제 보여 주나","after":"","confused":"onChange마다 띄웠다","wrong":["입력 중에 오류를 띄운다"]}]}` (← 검증 세션)

1. 모델이 주간 틀을 복사한다. 표의 FE 줄에 「Next.js App Router 큰 그림(RSC · 'use client' 경계)」, UX 줄에 「폼 오류를 언제 보여 주나」, BE · infra · 내 프로젝트 줄은 「이번 주 없음」 (← 8. 상황별 동작)
2. FE 칸 카드의 핵심 줄 하나는 후 줄 「서버 컴포넌트가 기본이고 'use client' 아래만 브라우저에서 돈다.」 원문이다. UX 카드는 핵심 줄을 새로 쓰고 헷갈린 곳 한 줄을 둔다 (← 8. 상황별 동작)
3. 퀴즈 칸에 문항 4개: FE 2(`data-layer="FE"`) · UX 2(`data-layer="UX"`, 첫 문항 오답 보기에 「입력 중에 오류를 띄운다」) (← 4. 고른 안과 버린 안)
4. `learn_check.py <HTML> --topics <목록>` → 종료 0 (← 8. 상황별 동작)
5. 사람이 FE 둘째 문항만 틀리면 결과 줄은 `explain 학습용 결과 · 2026-12-20-weekly-review-2026-w50.html · 3/4 · 틀림 2(FE)` (← 4. 고른 안과 버린 안)

## 테스트 전략

- 검사 · 경로는 셸 테스트가 견본 HTML · 목록 JSON · 임시 저장 폴더로 종료 코드와 줄을 단언한다(지금 `explain-learn-*.sh`와 같은 꼴). 주간 정상 견본은 주간 틀을 복사해 채운 것으로 만든다 (← 테스트 계획)
- AC-7은 두 틀 파일의 `<script>…</script>` 본문을 글자로 비교한다 (← 테스트 계획)
- AC-10은 실제 환경 step에서 검증 세션이 W50 목록으로 실제 HTML을 만들어 검사하고 Aside로 연다 (← 테스트 계획)

## 배포와 롤백

- 배포: 머지 뒤 지휘가 릴리스 · 설치를 정한다. 노트 쪽 루틴이 목록 파일을 쓰도록 고치는 일은 지휘가 노트 세션에 넘긴다. 루틴이 안 바뀌어도 학습용 동작은 그대로다 (← 12. 배포와 롤백)
- 롤백: PR 되돌리기 하나. 저장 폴더에 남은 주간 HTML(`data-area="복습"`)은 옛 `learn_path.py`에서 `review`의 갈래 인자로 못 부를 뿐 읽기는 된다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 제목 검사는 `<title>` 요소가 있을 때만 본다(비었거나 「채움」이 들면 걸림). 요소가 아예 없는 HTML은 걸지 않는다. 이유: 겪은 문제는 채움 글이 남는 것이고, 지금 학습용 테스트 견본에는 `<title>`이 없다. 주체: 검증 세션(구현 선택) (← 검증 세션)
- 주간 꼴에서 비유 그림(`data-kind="analogy"`)은 쓰지 않는다. 쓰면 `figs:` 줄로 걸린다. 이유: 비유 그림 규칙(12살 단락 · 쉬운 말 조각)이 주간 카드에 없어 `learn_shot.py` 점검과 맞지 않는다. 주체: 검증 세션(구현 선택) (← 검증 세션)
- 목록 주제와 HTML은 주제 이름(공백을 하나로 줄이고 앞뒤를 뗀 글자)으로 맞춘다. 목록에 id 칸을 두지 않는다. 이유: 부르는 쪽이 지을 값이 하나 준다. 주체: 검증 세션(구현 선택) (← 검증 세션)
