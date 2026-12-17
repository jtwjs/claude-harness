# ARCHITECTURE — lcd: 학습 카드 머리 고정 · 지식 저장소로 보내기

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(3판 최종본) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md) ADR-066. 줄 번호는 7efcb4e(0.77.0) 기준이다 (← 검증 세션)

## 개요

카드 꼴 정본을 플러그인 문서(`docs/learning-level.md`)에 두고, 값 목록을 새 문서(`docs/learning-lists.md`)에 둔다. 공용 검사 스크립트(`scripts/catalog_card.py`)가 카드를 JSON으로 뽑고 저장소 세션 이름을 설정에서 읽는다. 카드를 만드는 스킬(`sdd` 마무리 · 분석 스킬 셋)은 정본의 「보내기」 절을 가리켜 검사 뒤 직접 보낸다. 지휘 글은 「넘기지 않음」으로 바뀐다 (← 3. 전체 구조 · 10. 상세 설계)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  subgraph Skills[스킬 글]
    SH[sdd ship.md ★]
    AN[tutorial · request-map · ledger-audit ★]
    CO[conductor SKILL · doorbell · seat ★]
    TB[track-brief 틀 ★]
  end
  subgraph Docs[플러그인 docs/]
    LL[learning-level.md ★<br/>카드 꼴 · 보내기]
    LS[learning-lists.md ★ 새로<br/>카테고리 · 분야 · source_kind]
  end
  subgraph Scripts[플러그인 scripts/]
    CC[catalog_card.py ★ 새로<br/>check · to]
  end
  SH --> LL
  AN --> LL
  TB --> SH
  LL --> CC
  CC --> LS
```

- 스킬 글: 언제 카드를 쓰고 보내는지만 적고, 꼴 · 절차는 `learning-level.md`를 가리킨다 (← 10. 상세 설계)
- `learning-level.md`: 카드 꼴과 보내기 절차의 정본 (← 10. 상세 설계)
- `learning-lists.md`: 값 목록의 정본. 사람과 검사 스크립트가 같이 읽는다 (← 10. 상세 설계)
- `catalog_card.py`: 읽기만 한다. 카드 → JSON · 설정 → 이름 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  W[세션이 카드를 스크래치에 씀] --> C[catalog_card.py check]
  C -->|목록 대조| L[(learning-lists.md)]
  C -->|종료 0 JSON| T[catalog_card.py to]
  T -->|설정 읽기| F[(conductor.json<br/>secondBrain.session)]
  T -->|이름| A[ListAgents로 줄 고름]
  A --> S[SendMessage 카드 그대로]
  S --> V[지식 저장소 세션 ★ 레포 밖]
```

(← 10. 상세 설계)

## 경계 · 의존 방향

- 플러그인 스크립트는 개발 쪽 파일을 불러오지 않는다(레포 `CLAUDE.md` 「구조」). `catalog_card.py`는 자기 위치 기준 `../docs/learning-lists.md`만 읽는다 (← 우리 칸)
- `catalog_card.py`는 `hooks/lib/conductor.py`를 불러오지 않고 같은 설정 경로 규칙(`CLAUDE_CONDUCTOR_CONFIG` 또는 `~/.claude/conductor.json`)으로 직접 읽는다. 스킬 · 세션이 부르는 스크립트가 훅 내부 모듈에 기대지 않게 한다 (← 검증 세션)
- 지식 저장소는 하네스 스크립트에 기대지 않는다(받는 쪽 검사 없음) (← 4. 고른 안과 버린 안)

## 상태 관리 규약

- 상태가 없다. 스크립트는 파일을 쓰지 않는다. 보내기 실패는 다시 보내기 큐 없이 보고 · 결과에 남는다 (← 11. 공통 관심사)

## 불변 규칙

- 보고 계약 순서(세 줄 요약 → 판정 재료 → 카드 → 저장소 칸) (← 우리 칸)
- 「내 한 줄」은 사용자만 채운다. 검사가 채워진 카드를 막는다 (← 맥락)
- 설정 칸 실제 값 · 저장소 안 경로는 레포에 쓰지 않는다 (← 11. 공통 관심사)
- `learning-level.md` 「기술 카드」 절 이름은 그대로 둔다. `explain/SKILL.md:164`가 그 이름을 가리킨다 (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/scripts/catalog_card.py` | 새로. `check <파일\|->` · `to` | (← 10. 상세 설계) |
| `plugins/claude-harness/docs/learning-lists.md` | 새로. 세 목록 | (← 10. 상세 설계) |
| `plugins/claude-harness/docs/learning-level.md` | 카드 전체 꼴 · 「보내기」 절 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/sdd/references/ship.md` | 학습 카드 줄을 정본 · 보내기로 | (← 10. 상세 설계) |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 학습 카드 칸에 보낸 결과 한 줄 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/conductor/SKILL.md` · `references/doorbell.md` · `references/seat.md` | 넘기지 않음 · 설정 칸 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/{tutorial,request-map,ledger-audit}/SKILL.md` | 보고 형식에 카드 · 보내기 | (← 10. 상세 설계) |
| `hooks/tests/catalog-card.sh` · `hooks/test-map.tsv` | 검사 스크립트 테스트 · 표 줄 | (← 10. 상세 설계) |

## 요청 하나 따라가기

`/tutorial` 끝 → 세션이 카드를 스크래치 파일에 쓴다 → `catalog_card.py check <파일>` 종료 0 · JSON → `catalog_card.py to` → 이름 → `ListAgents`에서 그 이름 줄 둘 중 `offline` 아닌 `[ref]` → `SendMessage` → 결과 줄 「카드 저장소로 보냄」 (← 10. 상세 설계)

## 테스트 전략

- `hooks/tests/catalog-card.sh`: 임시 폴더의 카드 파일 · 가짜 설정(`CLAUDE_CONDUCTOR_CONFIG`)으로 `check` · `to`를 돌려 종료 코드와 출력을 본다(AC-1 · 2 · 3 · 4 · 6 · 9). 실제 `~/.claude`를 읽지 않는다 (← 테스트 계획)
- 글 바뀜(스킬 · 정본 · 틀)은 기존 `@docs` 묶음(경로 · 크기 검사)이 돈다 (← 검증 세션)
- AC-7 · AC-8 · AC-5는 실제 환경 step에서 검증 세션이 실제 세션으로 돌린다 (← 테스트 계획)

## 배포와 롤백

- 0.78.0으로 낸다. 설정 칸이 없는 컴퓨터는 지금처럼 보고에만 남는다 (← 12. 배포와 롤백)
- PR을 되돌리면 옛 꼴로 돌아간다. 저장소에 쌓인 엔트리는 저장소 쪽 몫이다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 결정

- 카드는 코드 블록 하나에 담는다(card-in-fence). 주체: 트랙 (← 4. 고른 안과 버린 안)
- 뜻풀이 줄 이름 「키워드」 → 「쉬운 말」(rename-plain-line). 주체: 트랙 (← 4. 고른 안과 버린 안)
- 학습 HTML · 주간 복습 갈래는 그대로(explain-lists-unchanged). 주체: 트랙 (← 4. 고른 안과 버린 안)
- 검사 스크립트는 `conductor.py`를 불러오지 않고 설정을 직접 읽는다. 주체: 검증 세션 (← 검증 세션)
