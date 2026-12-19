# ARCHITECTURE — ask

## 개요

위험 명령 훅의 재귀 지우기 절만 바뀐다. 트랙 확인 창은 코드가 아니라 트랙 여는 명령의 설정으로 바뀐다 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TD
  H[block-dangerous-bash.sh<br/>바뀜] --> Y[deny-patterns.yaml<br/>글만 바뀜]
  H --> G[lib/rm_guard.py<br/>새 파일]
  G --> W[lib/worktree_session.py<br/>그대로]
  W --> I[lib/identifier_check.py<br/>그대로]
  H --> C[lib/conductor.py<br/>그대로]
```

- `rm_guard.py`: 명령 · 폴더 → 갈래와 대상. 거절할지 물을지는 정하지 않는다 (← 10. 상세 설계)
- `block-dangerous-bash.sh`: 갈래를 거절 · 확인 창 · 통과로 바꾼다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  I[훅 입력 JSON] --> P[deny 패턴]
  P -->|다른 패턴에 걸림| X[종료 2]
  P --> R[rm_guard 판정]
  R -->|empty-var · dot-git · root · unreadable| X
  R -->|outside · 트랙| X
  R -->|outside · 그 밖| K[나머지 검사] --> A[확인 창]
  R -->|통과| K2[나머지 검사] --> O[통과]
```

## 경계 · 의존 방향

- 훅은 개발 쪽 파일을 불러오지 않는다. `worktree_session.py` · `identifier_check.py`는 고치지 않는다 (← 우리 칸)

## 불변 규칙

- 지금 막히는 꼴은, 모든 `rm`을 읽어 냈고 모든 대상이 안일 때만 새로 통과한다 (← 4. 고른 안과 버린 안)
- `rm_guard.py`가 죽으면 `rm-recursive-force`에 걸린 명령은 막는다 (← 11. 공통 관심사)
- `rm-rf-root-home`은 그대로 먼저 막는다 (← 맥락)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/lib/rm_guard.py` | 새로 만든다 | 10. 상세 설계 |
| `plugins/claude-harness/hooks/block-dangerous-bash.sh` | 판정을 부르고 결과를 가른다 | 10. 상세 설계 |
| `plugins/claude-harness/hooks/deny-patterns.yaml` | `rm-recursive-force` 주석 · 제목 · 이유 | 10. 상세 설계 |
| `dotfiles/claude/settings.json` | `permissions.ask` 두 줄을 뺀다 | 12. 배포와 롤백 |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 거절당하면 지휘에 보내는 줄 | 6. 목표와 비목표 |

## 요청 하나 따라가기

`cd a && rm -rf ../b` → 조각 둘 → 대상 `../b`를 처음 폴더와 `a` 기준으로 각각 푼다 → 처음 폴더 기준이 밖이라 `outside` → 트랙이면 거절 (← 10. 상세 설계)

## 테스트 전략

자동 테스트를 쓰지 않는다(ADR-072(하네스 레포 테스트 삭제)). 검증 세션이 훅에 입력을 직접 넣고, 실제 세션을 열어 확인한다 (← 테스트 계획)

## 배포와 롤백

설계서 「12. 배포와 롤백」과 같다 (← 12. 배포와 롤백)
