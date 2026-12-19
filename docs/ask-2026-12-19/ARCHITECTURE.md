# ARCHITECTURE — ask

> 갱신(사용자, 2026-12-19, 지휘 경유): 지우기 경로 판정은 5단계로 넘기고, 훅에서는 `rm-recursive-force` 패턴만 뺀다.

## 개요

트랙 확인 창은 코드가 아니라 트랙 여는 명령의 설정으로 바뀐다. 레포에서는 막는 패턴 하나 · 설정 파일 · 지시문 틀이 바뀐다 (← 10. 상세 설계)

## 데이터 흐름

```mermaid
flowchart LR
  I[Bash 명령] --> H[위험 명령 훅<br/>패턴 하나 뺌]
  H -->|막음| X[거절]
  H -->|통과| Q{permissions.ask에<br/>걸리나}
  Q -->|아니오| O[실행]
  Q -->|예 · 거절 설정 있음| X
  Q -->|예 · 거절 설정 없음| A[확인 창]
  X --> S[트랙이 지휘에 보냄]
```

## 경계 · 의존 방향

- 훅 스크립트와 `lib/`는 고치지 않는다. 패턴 파일만 고친다 (← 우리 칸)

## 불변 규칙

- 홈 · `/`를 글자로 적은 재귀 지우기는 `rm-rf-root-home`이 계속 막는다 (← 4. 고른 안과 버린 안)
- 지휘 칸의 확인 창은 그대로다. 거절 설정은 전역 설정에 넣지 않는다 (← 4. 고른 안과 버린 안)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/deny-patterns.yaml` | `rm-recursive-force`를 빼고 `rm-rf-root-home`을 넓힌다 | 10. 상세 설계 |
| `dotfiles/claude/settings.json` | `permissions.ask` 두 줄을 뺀다 | 10. 상세 설계 |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 거절당하면 지휘에 보내는 줄 | 10. 상세 설계 |

## 테스트 전략

자동 테스트를 쓰지 않는다(ADR-072(하네스 레포 테스트 삭제)). 검증 세션이 실제 세션을 열어 창과 거절을 센다 (← 테스트 계획)

## 배포와 롤백

설계서 「12. 배포와 롤백」과 같다 (← 12. 배포와 롤백)
