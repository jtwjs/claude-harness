# ARCHITECTURE — cin: 카탈로그 입구 더하기

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(2판 최종본) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md) ADR-067. 줄 번호는 ecb6c24(0.78.0) 기준이다 (← 검증 세션)

## 개요

입구 카드의 언제 · 누가 · 무엇을 정본 한 곳(`docs/learning-level.md` 새 「입구 카드」 절)에 두고, 새 `source_kind` 다섯을 `docs/learning-lists.md`에 더한다. `sdd` 마무리 글과 두 에이전트 출력 형식이 그 절을 가리킨다. 검사 스크립트는 그대로다 (← 3. 전체 구조 · 10. 상세 설계)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  subgraph Agents[에이전트 글]
    CR[code-reviewer ★ 카드 재료 칸]
    RD[root-cause-debugger ★ 카드 재료 칸]
  end
  subgraph Skills[스킬 글]
    SH[sdd ship.md ★ 입구 카드 줄]
  end
  subgraph Docs[플러그인 docs/]
    LL[learning-level.md ★ 입구 카드 절]
    LS[learning-lists.md ★ source_kind 다섯]
  end
  CC[scripts/catalog_card.py 그대로]
  CR --> LL
  RD --> LL
  SH --> LL
  LL --> CC
  CC --> LS
```

- 에이전트 글: 보고 끝에 카드 재료만 낸다. 카드를 쓰거나 보내지 않는다 (← 10. 상세 설계)
- `sdd` ship.md: `sdd` 카드 다음 입구 카드를 낼 때인지 보고 「보내기」를 카드마다 돈다 (← 10. 상세 설계)
- `learning-level.md`: 카드 꼴 · 보내기 · 입구 카드의 정본 (← 10. 상세 설계)
- `learning-lists.md`: 값 목록 정본 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  A[에이전트 보고 끝<br/>카드 재료] --> M[부른 메인 세션]
  P[설계서 · ADR · 함정 줄] --> M
  M --> W[카드 씀 · 열쇠 · 작업 요약]
  W --> C[catalog_card.py check]
  C --> T[catalog_card.py to · ListAgents]
  T --> S[SendMessage]
  S --> V[지식 저장소 세션 ★ 레포 밖]
```

(← 10. 상세 설계)

## 요청 하나 따라가기

`sdd` 트랙 ⑤ 마무리, 리뷰에서 고친 🟡 하나가 있는 경우 (← 8. 상황별 동작)

1. 검증 세션이 `pr-write`로 PR을 만들고 `sdd` 카드를 보낸다 (← 10. 상세 설계)
2. `learning-level.md` 「입구 카드」 `review` 줄을 본다. 고친 🔴 · 🟡가 있으니 낸다 (← 10. 상세 설계)
3. ③에서 받은 `code-reviewer` 보고의 지적 줄 「문제」 부분을 작업 요약에, 카드 재료의 개념 후보를 개념 블록에 옮긴다 (← 10. 상세 설계)
4. 스크래치 파일에 쓰고 `check` → `to` → `ListAgents` → `SendMessage`. 결과 줄을 마무리 보고에 단다 (← 10. 상세 설계)

## 경계 · 의존 방향

- 에이전트는 `ListAgents` · `SendMessage`를 갖지 않는다. 보내기는 부른 메인 세션 몫이다(ADR-067 D1) (← 4. 고른 안과 버린 안)
- 끝 훅(`hooks/lib/review_status.py`)은 대괄호 번호와 결과 줄만 읽는다. 「카드 재료」 칸에 대괄호 번호를 쓰지 않는다 (← 10. 상세 설계 · 11. 공통 관심사)
- 스킬 · 에이전트 글은 카드 꼴을 다시 쓰지 않고 `learning-level.md`를 가리킨다(ADR-066) (← 맥락)

## 상태 관리 규약

- 보내는 쪽은 상태를 갖지 않는다. 보낸 `slug`를 기억하지 않는다. 겹침은 저장소가 `slug`로 묶는다(ADR-067 D2) (← 4. 고른 안과 버린 안)

## 불변 규칙

- 카드 꼴 · 보내기 절차(ADR-066)는 바꾸지 않는다 (← 우리 칸)
- `code-reviewer` 보고의 마지막 줄은 결과 줄 `REVIEW-RESULT …`다 (← 10. 상세 설계)
- 「내 한 줄」은 비워 둔다 (← 맥락)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/docs/learning-lists.md` | 「source_kind」에 다섯 줄 | (← 10. 상세 설계) |
| `plugins/claude-harness/docs/learning-level.md` | 머리말 「카드를 내는 곳」에 입구 다섯 · 새 절 「입구 카드」(표 · 카드 재료 꼴 · 겹침) | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/sdd/references/ship.md` | 「학습 카드」 줄에 입구 카드 낼 때 보기 | (← 10. 상세 설계) |
| `plugins/claude-harness/agents/code-reviewer.md` | 「출력 형식」 5와 6 사이에 「카드 재료」 | (← 10. 상세 설계) |
| `plugins/claude-harness/agents/root-cause-debugger.md` | 「출력 형식」 4 뒤에 「카드 재료」(원인 확정 때만, 부른 세션 할 일 한 줄) | (← 10. 상세 설계) |
| `hooks/tests/catalog-card.sh` | 다섯 `source_kind` 카드 검사 케이스 하나 | (← 10. 상세 설계) |
| 버전 파일 · `docs/changes/0.79.0.md` | 0.79.0 | (← 12. 배포와 롤백) |

## 테스트 전략

- AC-1: `hooks/tests/catalog-card.sh`에 케이스 하나. 실제 `catalog_card.py check`를 부른다 (← 테스트 계획)
- AC-2 · AC-3: 글이라 테스트를 쓰지 않는다(레포 「필요한 테스트」 기준 밖). ③ REVIEW에서 `grep`으로 가리키는 줄 · 「카드 재료」 칸 · 대괄호 번호 없음을 확인하고 출력을 붙인다 (← 테스트 계획 · 검증 세션)
- AC-4: ⑤에서 실제로 보낸 출력을 PR에 붙인다 (← 테스트 계획)

## 배포와 롤백

- 0.79.0. `plugin.json` · `marketplace.json` · `.claude/harness.json` 버전을 같이 올리고 `docs/changes/0.79.0.md`를 쓴다. 버전을 올린 PR이라 `local-verify.sh`가 전체 테스트를 돈다 (← 12. 배포와 롤백)
- 롤백: 글 넷과 목록 다섯 줄을 되돌린다. 이미 보낸 카드는 저장소에 남는다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- source-kind-names: 새 값 `review` · `design` · `adr` · `pitfall` · `root-cause`. 목록 한 줄씩이라 되돌리기 싸다. 주체: 트랙, 사용자에게 알렸고 이의 없음 (← 4. 고른 안과 버린 안)
