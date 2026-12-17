# ARCHITECTURE — ckp: 카드 개념 종류 · 기존 이름 다시 쓰기

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md)(3판 최종본) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md) ADR-068. 시작점은 eb4668a(0.80.0)다 (← 검증 세션)

## 개요

카드 스크립트 하나(`catalog_card.py`)에 두 가지를 더한다: 검사가 `form` 칸을 보고, 새 명령 `names`가 이름 목록을 낸다. 가르는 기준과 이름 고르는 순서는 정본 `learning-level.md` 한 곳에 둔다 (← 3. 전체 구조 · 10. 상세 설계)

## 계층 배치와 각 층의 책임

```mermaid
flowchart TB
  SK[카드를 내는 글<br/>sdd · 분석 스킬 · 입구] --> LL[docs/learning-level.md ★<br/>form 칸 · 이름 고르기]
  TB[track-brief 틀 ★<br/>못 읽음 줄 옮기기] --> LL
  LL --> CC[scripts/catalog_card.py ★<br/>check · names · to]
  CC --> LS[docs/learning-lists.md 그대로]
  CC --> CF[지휘 설정<br/>secondBrain.catalog ★]
  CF --> ST[지식 저장소 카탈로그<br/>레포 밖 · 읽기만]
```

- `learning-level.md`: 종류를 가르는 기준 · 이름을 고르는 순서 · 못 읽을 때 기본값의 정본 (← 10. 상세 설계)
- `catalog_card.py`: 꼴 검사와 이름 읽기만 한다. 같은 개념인지 판단하지 않는다 (← 5. 트레이드오프 · 10. 상세 설계)
- 지휘 설정: 저장소 위치와 카탈로그 패턴을 안다. 레포에는 실제 값을 쓰지 않는다 (← 우리 칸 · 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  G[지휘 설정<br/>path · catalog] --> P[패턴에 맞는 폴더]
  P --> M[카드 파일 머리말<br/>tags · concepts]
  M --> O[slug 탭 name<br/>겹침 없이]
  O --> W[세션이 카드를 씀]
  W --> C[check · form 포함]
  C --> S[보내기 그대로]
```

(← 10. 상세 설계)

## 요청 하나 따라가기

`sdd` ⑤ 마무리에서 카드 두 장을 내는 경우 (← 8. 상황별 동작)

1. 세션이 `catalog_card.py names`를 한 번 부른다. 스크립트가 설정을 읽고, 패턴에 맞는 폴더의 카드 머리말에서 `slug<탭>name`을 낸다 (← 10. 상세 설계)
2. 첫 카드의 개념이 목록에 있는 개념과 「안 쓰면」이 같다. 그 `slug`를 쓴다. `form`을 고른다 (← 8. 상황별 동작)
3. `check` → `to` → `ListAgents` → `SendMessage`. 지금 절차 그대로다 (← 우리 칸)
4. 둘째 카드는 같은 목록에 첫 카드의 새 이름을 더해 본다. `names`를 다시 부르지 않는다 (← 8. 상황별 동작)

## 경계 · 의존 방향

- 저장소에는 쓰지 않는다. 읽는 것은 카탈로그 카드 머리말의 `tags` · `concepts[].slug` · `concepts[].name`뿐이다(ADR-022 D7의 좁은 예외, ADR-068 D1) (← 4. 고른 안과 버린 안 · 11. 공통 관심사)
- 세션은 저장소 파일을 직접 열지 않는다. 스크립트 출력만 본다 (← 11. 공통 관심사)
- `names`의 stderr 이유에는 저장소 경로 · 파일 이름을 넣지 않는다. 이 줄은 PR 본문까지 갈 수 있다 (← 10. 상세 설계)
- `catalog_card.py`는 다른 플러그인 스크립트를 불러오지 않는다(지금과 같다) (← 검증 세션)

## 상태 관리 규약

- 하네스 쪽에 이름 사본을 두지 않는다. 부를 때마다 저장소에서 읽는다 (← 4. 고른 안과 버린 안)

## 불변 규칙

- 열쇠 줄 · 「보내기」 · 「입구 카드」 절은 바꾸지 않는다 (← 우리 칸)
- 개념 블록은 12줄 이하다 (← 10. 상세 설계)
- 「내 한 줄」은 비워 둔다 (← 4. 고른 안과 버린 안)
- `to`의 출력 · 종료 코드 · 이유 글은 그대로다 (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/scripts/catalog_card.py` | `check`에 `form` · 새 명령 `names` · 머리 설명 | (← 10. 상세 설계) |
| `plugins/claude-harness/docs/learning-level.md` | 예시 블록 둘에 `form` · 칸 설명 · 「이름 고르기」 | (← 10. 상세 설계) |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 「학습 카드」 줄에 「이름 목록 못 읽음」 줄 옮기기 | (← 10. 상세 설계) |
| `plugins/claude-harness/skills/conductor/references/seat.md` | 설정 예 · 칸 설명 한 줄(소유 경로 밖, 지휘 허락 2026-12-17) | (← 10. 상세 설계) |
| `hooks/tests/catalog-card.sh` | 기본 카드에 `form` · 새 케이스 | (← 10. 상세 설계) |
| `docs/glossary.md` | 「개념 종류」 · 「이름 목록」 | (← 10. 상세 설계) |
| 버전 파일 · `docs/changes/0.81.0.md` | 0.81.0 | (← 12. 배포와 롤백) |

## 테스트 전략

- AC-1 ~ AC-4: `hooks/tests/catalog-card.sh`가 실제 스크립트를 부른다. 설정과 저장소는 임시 폴더의 가짜다. 실제 `~/.claude`를 읽지 않는다 (← 테스트 계획)
- AC-5: 글이라 테스트를 쓰지 않는다(레포 「필요한 테스트」 기준 밖). ③ REVIEW에서 `grep` 출력으로 확인한다 (← 테스트 계획 · 검증 세션)
- AC-6: 실제 환경 step에서 `names`를 실제 저장소에 한 번 돌리고, ⑤에서 카드를 보낸다 (← 테스트 계획)

## 배포와 롤백

- 0.81.0. 버전 파일 셋을 같이 올린다. 설정 칸은 지휘가 사용자 승인을 받아 더한다. 칸과 새 버전 중 무엇이 먼저여도 깨지지 않는다 (← 12. 배포와 롤백)
- 롤백: PR을 되돌린다. 설정 칸은 남아도 된다 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 기술 결정

- 이름 목록 명령의 이름은 `names`, 출력은 `slug<탭>name`이다. 부르는 곳이 정본 한 곳이라 되돌리기 싸다. 주체: 트랙 (← 10. 상세 설계)
- YAML 라이브러리를 들이지 않고 줄 단위로 읽는다. 플러그인 스크립트는 표준 라이브러리만 쓴다. 주체: 트랙 (← 10. 상세 설계)
