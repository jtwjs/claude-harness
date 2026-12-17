# ARCHITECTURE — efg: 학습용 큰 그림을 분야 정석 그림 배치로 그린다

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(1판 최종본) · [PRD.md](PRD.md). ADR은 없다(되돌리기 비싼 결정이 없음). 줄 번호는 c5271c3(0.79.0) 기준 (← 검증 세션)

## 개요

기존 구조 그대로다. 바뀌는 층은 규칙 글 · 틀 주석과, 렌더 점검이 높이를 재는 시점이다. 구조는 루트 [CLAUDE.md](../../CLAUDE.md) 「구조」 절을 따른다 (← 3. 전체 구조)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  SK["SKILL.md<br/>실물 그림 줄"]:::chg
  FK["references/figure-kinds.md<br/>고르는 규칙 · 실물 단계 그림"]:::chg
  LT["assets/learn-template.html<br/>큰 그림 실물 장 주석"]:::chg
  LC["scripts/learn_check.py<br/>(그대로)"]
  LS["scripts/learn_shot.py<br/>창 폭을 맞춘 뒤 높이를 잰다"]:::chg
  SK --> FK
  SK --> LT
  SK --> LC
  SK --> LS
  classDef chg fill:#fde68a,stroke:#b45309
```

- `SKILL.md`: 언제 정석 배치로 그리는지 정한다. 꼴은 `figure-kinds.md`를 가리킨다 (← 10. 상세 설계)
- `figure-kinds.md`: 런타임 순서 줄과 상자 자리의 꼴 정본 (← 10. 상세 설계)
- `learn_shot.py`: 찍을 높이를 찍는 폭에서 잰다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  H["학습 HTML"] --> C["learn_check"]
  C --> O["Aside 탭을 연다<br/>(창 폭은 앱이 정함)"]
  O --> W["창 폭을 800px로"]
  W --> M["펼친 상자 높이를 잰다"]:::chg
  M --> X{"상한 안인가"}
  X -->|예| P["그 높이로 찍는다"]
  X -->|아니요| E["종료 2 「높이」"]
  classDef chg fill:#fde68a,stroke:#b45309
```

## 경계 · 의존 방향

- 개발 쪽(테스트) → 플러그인. 플러그인 글은 개발 쪽 파일을 가리킬 때 「하네스 레포」를 붙인다(루트 CLAUDE.md) (← 검증 세션)

## 상태 관리 규약

해당 없음 (← 검증 세션)

## 불변 규칙

- 실물 단계 그림 필수 자리 셋과 비유 그림 관문(ADR-059) · 12살 단락 비유(ADR-063)는 바꾸지 않는다 (← 우리 칸)
- `learn_check.py`는 바꾸지 않는다. 단계마다 켜진 줄이 있어야 한다는 검사는 그대로다 (← 4. 고른 안과 버린 안)
- `learn_shot.py`의 종료 코드 · 높이 상한 · 여백 · Aside만 쓰는 방식은 그대로다 (← 10. 상세 설계)
- 틀의 CSS · JS는 바꾸지 않는다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/explain/SKILL.md:83` | 정석 배치 · 애매할 때 기본값 · 런타임 단계 문장 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/references/figure-kinds.md:7` · `:282` | 「고르는 규칙」 한 줄 · 「실물 단계 그림」 두 줄 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/assets/learn-template.html:555` | 채움 주석에 같은 말 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/explain/scripts/learn_shot.py:95` · `:104-128` | 높이를 창 폭을 맞춘 뒤 잰다 | (← 10. 상세 설계) |
| `hooks/tests/explain-learn-shot.sh` | 잘림 테스트 하나(검증 세션) | (← 테스트 계획) |
| 버전 파일 셋 · `docs/changes/0.80.0.md` | 0.80.0 · 변경 기록 | (← 6. 목표와 비목표) |

## 요청 하나 따라가기

`/explain 이벤트 루프 학습용으로` → `SKILL.md` 실물 그림 줄에서 정석 그림이 있다고 본다 → `figure-kinds.md`에서 꼴을 본다 → 상자 넷을 2열로 놓고 코드 4줄 뒤에 런타임 순서 줄을 잇는다 → `learn_check.py` 종료 0 → `learn_shot.py`가 800px 폭에서 높이를 재고 8단계를 다 찍는다 → 만드는 세션이 그림을 보고 점검한다 (← 3. 전체 구조 · 8. 상황별 동작)

## 테스트 전략

- 렌더 잘림은 실제 Aside 렌더로 높이를 본다(AC-6). Aside가 없는 컴퓨터에서는 지금처럼 건너뛰고 통과로 세지 않는다 (← 테스트 계획)
- 규칙 글은 검증 세션이 읽고 대조한다(AC-1 · AC-2). AC-5는 실제 HTML 한 장과 화면으로 본다 (← 테스트 계획)

## 배포와 롤백

- 배포: PR 머지 → `scripts/release.sh`로 0.80.0 → 자동 업데이트 (← 12. 배포와 롤백)
- 롤백: PR 커밋을 되돌린다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 정석 배치는 규칙 글로만 정한다. 화살표 · 순환 부품은 더하지 않는다. 주체: 사용자 (← 4. 고른 안과 버린 안)
- 정석의 화살표는 값 조각이 옮겨 가는 방향으로 맞춘다. 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 상자 자리는 상자 묶음의 인라인 열 설정으로 맞춘다. 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 런타임 줄은 「<움직이는 쪽>: <동작>」으로 쓰고 새 클래스를 두지 않는다. 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 렌더 점검은 창 폭을 맞춘 뒤 높이를 다시 잰다. 주체: 트랙(ADR-026), 범위 추가는 지휘 동의(2026-12-17) (← 4. 고른 안과 버린 안)
