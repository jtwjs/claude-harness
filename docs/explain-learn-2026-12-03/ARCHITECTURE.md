# ARCHITECTURE — explain-learn

> 원문: [DESIGN-DOC.md](DESIGN-DOC.md) · [PRD.md](PRD.md) · [ADR.md](ADR.md)(ADR-033). 줄 끝 `(← 칸 이름)`은 설계서 출처다. `(← 검증 세션)`은 설계서에 없는 줄이다. 경로 기준: `skills/` · `scripts/` · `hooks/lib/` · 훅 파일은 `plugins/claude-harness/` 기준, `hooks/test*` · `hooks/tests/` · `docs/`는 레포 루트 기준이다.

## 개요

- `explain` 스킬에 학습용 절과 대상 없는 호출 줄을 더한다. 스킬 폴더에 틀 HTML과 저장 스크립트가 새로 생긴다. 지휘 시작 현황 훅에 한 줄이 는다 (← 전체 구조)
- 구조는 루트 [CLAUDE.md](../../CLAUDE.md) 「구조」 절을 따른다. 의존 방향(개발 쪽 → 플러그인)은 그대로다. 새 의존은 플러그인 안에서만 생긴다: 훅 → explain 스크립트 (← 검증 세션)

## 계층 배치

```mermaid
flowchart TB
  subgraph PL[plugins/claude-harness]
    SK[skills/explain/SKILL.md<br/>학습용 절 · 대상 없는 호출 줄 ★]
    TP[skills/explain/assets/learn-template.html ★]
    SC[skills/explain/scripts/learn_path.py ★<br/>new · wrong · list]
    HK[hooks/conductor-context.sh<br/>현황 끝 한 줄 ★]
    BB[scripts/base-branch.sh<br/>그대로]
  end
  subgraph USER[사용자 컴퓨터 · 하네스는 읽기만]
    CF[~/.claude/explain-learn.json]
    CJ[~/.claude/conductor.json<br/>secondBrain.path]
  end
  DIR[(저장 폴더<br/>세컨드브레인 밖)]
  SK --> TP
  SK --> SC
  SK --> BB
  HK --> SC
  SC -. 읽기 .-> CF
  SC -. 읽기 .-> CJ
  SC --> DIR
```

★ 이번에 생기거나 바뀌는 칸이다 (← 검증 세션)

- `SKILL.md`: 언제 학습용으로 도는지, 층 · 칸에 무엇을 쓰는지, 언제 스크립트를 부르는지를 말한다. 경로를 짓지 않는다 (← 고른 안과 버린 안)
- 틀: 층 셋 × 칸 넷의 자리와 고정 id, CSS, 펼치기 · 단계 재생 · 퀴즈 채점 · 결과 줄 코드를 갖는다. 내용은 비어 있다 (← 고른 안과 버린 안)
- 저장 스크립트: 저장 폴더를 정하고 쓸 경로를 낸다. 파일 내용을 쓰지 않는다(새 HTML 모드는 폴더만 만든다) (← 열린 질문과 누가 정하나)
- 훅: 지휘 자리에서만 스크립트 `list`를 불러 수를 센다. 폴더 경로를 갖지 않는다 (← 열린 질문과 누가 정하나)

## 데이터 흐름

```mermaid
flowchart LR
  A[/explain 대상 학습용으로/] --> B[how · why 읽기]
  B --> C[틀 복사 · 층 채우기]
  C --> D[learn_path.py new slug]
  D -->|경로 한 줄| E[세션이 HTML 쓰기]
  E --> F[대화: 경로 한 줄]
  F -.->|결과 줄| G[learn_path.py wrong 파일 이름]
  G -->|경로 한 줄| H[세션이 틀린 문항 목록 쓰기]
  I[지휘 시작 · 재개 · 압축] --> J[conductor-context.sh]
  J --> K[learn_path.py list]
  K -->|학습용 파일 목록| J
  J -->|N개 ≥ 1이면 한 줄| L[지휘 현황]
```

## 경계 · 의존 방향

- 저장 스크립트는 사용자 설정 두 파일을 읽기만 한다. 쓰지 않는다 (← 고른 안과 버린 안)
- 저장 스크립트는 저장 폴더 밖에 아무것도 만들지 않는다. slug와 HTML 파일 이름에 경로 문자(`/` · `\` · `..`)가 있으면 거부한다 (← 검증 세션)
- 훅은 스크립트가 없거나 실패해도 멈추지 않는다. 그 줄만 건너뛴다 (← 열린 질문과 누가 정하나)
- 세컨드브레인 경로를 읽는 코드는 저장 스크립트 하나다. `hooks/lib/conductor.py`에 함수를 더하지 않는다(소유 경로 밖). 테스트용 경로 바꾸기는 `conductor.py`와 같은 `CLAUDE_CONDUCTOR_CONFIG`를 따른다 (← 열린 질문과 누가 정하나)
- 대상 없는 호출의 기준 브랜치는 `scripts/base-branch.sh` 한 곳이 정한다. 스킬 글에 규칙을 다시 쓰지 않는다 (← 맥락)

## 상태 관리 규약

- 상태는 저장 폴더의 파일뿐이다. 폴더에 남은 학습용 파일이 안 옮긴 결과다. 넘김 기록 · 색인 파일은 없다 (← 고른 안과 버린 안)
- 학습용 파일 이름 꼴: `YYYY-MM-DD-<slug>.html`, 그 짝 `YYYY-MM-DD-<slug>.wrong.md`. 덮어쓰기를 피한 이름은 HTML이 `-2` · `-3`(`X-2.html`), 목록이 `.wrong-2`(`X.wrong-2.md`)다 (← 열린 질문과 누가 정하나)

## 불변 규칙

- 저장 스크립트가 내는 경로는 늘 세컨드브레인 밖이다. 설정 폴더가 안이면 기본 폴더로, 기본 폴더까지 안이면 경로를 내지 않고 종료 1이다 (← 상황별 동작)
- 저장 스크립트가 내는 경로에는 파일이 없다. 있던 파일을 덮지 않는다 (← 상황별 동작)
- 「학습용으로」가 없으면 `explain`의 지금 동작(대화 · 문서로 · 노션으로)과 「학습 카드 재료」 절은 그대로다 (← 전체 구조)
- 학습용은 끝나면 경로 한 줄을 내고 기다리지 않는다. 일을 막지 않는다 (← 고른 안과 버린 안)
- 결과 HTML은 외부 요청 0개다. 코드 조각은 HTML 이스케이프를 거친다. 비밀값은 옮기지 않는다 (← 상황별 동작)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/scripts/learn_path.py` | 새 파일. `new <slug>` · `wrong <HTML 파일 이름>` · `list` 세 모드 | 열린 질문과 누가 정하나 |
| `hooks/tests/explain-learn-path.sh` | 새 테스트. AC-1 · AC-2 · AC-3 | 테스트 계획 |
| `plugins/claude-harness/hooks/conductor-context.sh` | 현황 끝에 학습용 결과 한 줄(AC-10) | 열린 질문과 누가 정하나 |
| `hooks/tests/conductor-learn-line.sh` | 새 테스트. AC-10 ①②③ | 테스트 계획 |
| `plugins/claude-harness/skills/explain/assets/learn-template.html` | 새 파일. 층 셋 × 칸 넷 · 출처 칸 · 고정 코드(AC-5) | 고른 안과 버린 안 |
| `plugins/claude-harness/skills/explain/SKILL.md` | 대상 없는 호출 줄(AC-11) · 학습용 절(AC-4) · argument-hint · description | 목표와 비목표 |
| `README.md` | explain 행에 학습용(AC-8) | 목표와 비목표 |

## 요청 하나 따라가기

1. 사람이 브랜치에서 `/explain 학습용으로`를 부른다. 대상이 없다 (← 상황별 동작)
2. 세션이 `base-branch.sh`로 기준 브랜치를 받고, 갈라진 뒤 커밋과 커밋 안 한 변경을 대상으로 잡는다. 첫 줄에 브랜치 · 커밋 수 · 커밋 안 한 파일 수를 쓴다 (← 상황별 동작)
3. 세션이 how · why 절차로 읽고, 틀을 복사해 개념 → 원리 → 응용을 채운다. 퀴즈는 개념 1 · 원리 2 · 응용 2다 (← 고른 안과 버린 안)
4. 세션이 `learn_path.py new <slug>`를 부른다. 설정이 없으면 기본 폴더 안 새 경로 한 줄이 나온다 (← 상황별 동작)
5. 세션이 그 경로에 HTML을 쓰고, 대화에 경로 한 줄을 낸다. 끝 (← 고른 안과 버린 안)
6. 며칠 뒤 사람이 HTML을 열어 풀고, 결과 줄을 대화에 붙인다. 세션이 `learn_path.py wrong <파일 이름>`으로 목록 경로를 받아 쓴다 (← 상황별 동작)
7. 지휘가 다음에 시작하면 훅이 `list`를 불러 「안 옮긴 학습용 결과 N개」 한 줄을 넣는다. 지휘가 목록을 세컨드브레인 세션에 넘긴다 (← 고른 안과 버린 안)

## 테스트 전략

- 자동 테스트는 「필요한 테스트」(`docs/test-trim-2026-11-30/ADR.md:49-61`)에 드는 것만 쓴다. 저장 스크립트: (나) 덮어쓰기 · (라) 세컨드브레인 쓰기 + 정상 하나. 훅 한 줄: 지휘 판정 조건(실패해도 현황이 깨지지 않는다) + 1개 · 0개 (← 테스트 계획)
- 테스트는 실제 `~/.claude`를 읽지 않는다. `HOME` · `CLAUDE_CONDUCTOR_CONFIG` · `CLAUDE_EXPLAIN_LEARN_CONFIG`를 임시 폴더로 돌린다 (← 검증 세션)
- 새 테스트 파일은 `hooks/test.sh:453`이 자동으로 읽는다. 표(`hooks/test-map.tsv`)에 줄을 더하지 않는다. 스크립트 · 훅 파일 이름이 테스트 글에 들어 있어야 `{mentions}`로 골린다(`hooks/test-map.tsv:52`, 훅은 `plugins/claude-harness/hooks/*.sh main {mentions}`) (← 맥락)
- 스킬 글 · 틀 · README는 검색 판정과 실측(AC-6 · AC-7)으로 본다 (← 테스트 계획)

## 배포와 롤백

- 순서: 이 PR은 사용자가 머지한다(훅 · 스킬 글이 바뀌는 PR). 버전 · 릴리스는 지휘가 따로 묻는다. 릴리스 전에는 설치본에 학습용이 없다 (← 검증 세션)
- 되돌리기: PR 되돌리기 하나. 사용자 컴퓨터에 남는 것은 저장 폴더의 결과 파일뿐이고, 되돌려도 지우지 않는다(사용자 파일) (← 검증 세션)

## ADR 문턱을 못 넘은 기술 결정

- 퀴즈는 보기 넷의 객관식, 채점 코드는 틀에 고정. 결정 주체: 검증 세션 (← 열린 질문과 누가 정하나)
- 저장 스크립트 테스트용 설정 경로 바꾸기 이름 `CLAUDE_EXPLAIN_LEARN_CONFIG`, 훅의 스크립트 바꿔 끼우기 이름 `CLAUDE_EXPLAIN_LEARN_SCRIPT`(`CLAUDE_CONDUCTOR_TS`와 같은 꼴). 결정 주체: 검증 세션 (← 검증 세션)
- 틀 파일 이름 `assets/learn-template.html`. 결정 주체: 검증 세션 (← 검증 세션)
