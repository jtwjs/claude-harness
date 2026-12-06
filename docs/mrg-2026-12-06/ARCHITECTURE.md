# ARCHITECTURE — 트랙 머지 가드 (mrg)

## 개요

- 기존 구조 그대로다. 바뀌는 층: 위험 명령 훅의 머지 자리와 머지 판정기, 스킬 글 두 줄. 레포 구조는 루트 `CLAUDE.md` 「구조」 절 (← 3. 전체 구조)

## 계층 배치

```mermaid
flowchart TB
  H[block-dangerous-bash.sh 머지 자리 ✏️<br/>자리에 따라 거절 · 확인 창]
  J[lib/pr_merge_ok.py ✏️<br/>통과 · fix · report]
  S[lib/conductor.py<br/>지휘 자리 판별 · 그대로]
  G[gh CLI<br/>PR 보기 · 파일 목록]
  H --> J
  H --> S
  J --> G
```

- 판정기: 꼴과 조건을 보고 결과 셋 중 하나를 낸다. 자리는 모른다 (← 10. 상세 설계)
- 훅: 판정기 결과와 자리(트랙 쪽 · 그 밖)로 거절 · 확인 창을 고른다 (← 10. 상세 설계)

## 데이터 흐름

- 명령 원문 → 판정기(번호 뽑기 → PR 읽기 → 조건 → 꼴) → 종료 코드 + 줄 셋 → 훅(자리 판별) → 종료 2 + 표준 오류 또는 ask JSON 또는 통과 (← 3. 전체 구조)

## 경계 · 의존 방향

- 판정기는 지휘 설정을 읽지 않는다. 자리 판별은 훅이 한다 (← 검증 세션)
- `lib/conductor.py`는 읽기만 한다. 고치지 않는다 (← 우리 칸)

## 불변 규칙

- 조건 세 개와 그 판정은 그대로다(ADR-026 D5) (← 우리 칸)
- 지휘 자리와 지휘 설정이 없는 머신의 결과는 통과 아니면 ask다. 거절하지 않는다 (← 6. 목표와 비목표)
- 통과해도 뒤 검사(운영 DB · 검사 상한)는 끝까지 돈다 (← 검증 세션)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/hooks/lib/pr_merge_ok.py` | 결과를 fix · report로 가르고, fix면 다시 부를 명령을 만든다. squash 꼴 필수 | 10. 상세 설계 |
| `plugins/claude-harness/hooks/block-dangerous-bash.sh` | 머지 자리에서 트랙 쪽이면 종료 2 거절 | 10. 상세 설계 |
| `hooks/test.sh` | 머지 케이스에 트랙 쪽 · 지휘 자리 · squash 케이스 | 테스트 계획 |
| `plugins/claude-harness/skills/pr-write/SKILL.md` | 4.6단계 머지 줄 | 10. 상세 설계 |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 머지 칸 줄 | 10. 상세 설계 |

## 요청 하나 따라가기

- 트랙 worktree에서 PR 12를 head 옵션 없이 merge 방식으로 부른다 → 판정기가 번호 12를 뽑는다 → PR을 읽어 조건 세 개를 채웠다 → 꼴이 틀려 `fix` + 명령(번호 12 · `-R o/r` · `--squash` · 머리 40자) → 훅이 트랙 쪽으로 보고 종료 2 + 문구 → 트랙이 문구의 명령을 부른다 → 통과 (← 8. 상황별 동작)

## 테스트 전략

- `hooks/test.sh`의 가짜 gh로 판정기 · 훅을 함께 돌린다. 트랙 쪽은 `CLAUDE_CONDUCTOR_CONFIG`의 `seat`를 다른 임시 폴더로 둔다. 실제 PR은 실제 환경 step에서 훅만 돌린다(머지 안 함) (← 테스트 계획)

## 배포와 롤백

- 다음 릴리스에 실린다. 롤백은 이 PR 커밋 되돌리기다. 데이터 옮기기 없음 (← 12. 배포와 롤백)

## ADR 문턱을 못 넘은 결정

- 거절은 종료 2 + 표준 오류 꼴이다(deny-exit2). 결정 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
- 고칠 꼴 명령은 PR에서 만든 꼴 하나다(fix-command). 결정 주체: 트랙(ADR-026) (← 4. 고른 안과 버린 안)
