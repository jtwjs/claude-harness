# ARCHITECTURE — par

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md)의 ADR-038.

기존 구조 그대로 — 바뀌는 층: 지휘 현황 스크립트 하나(`skills/conductor/scripts/tracks_status.py`의 겹침 계산). 나머지는 플러그인 스킬 · 템플릿 글과 레포 문서다. 구조는 루트 [CLAUDE.md](../../CLAUDE.md) 「구조」 절을 따른다 (← 목표와 비목표)

## 불변 규칙

- phase 안 흐름(테스트 커밋 → 넘김 → 구현 → 판정 둘)과 판정 스크립트 코드는 바꾸지 않는다 (← 고른 안과 버린 안)
- 상태 파일(`phases/{task}/index.json`)은 트랙 worktree 한 곳에서만 고친다 (← 상황별 동작)
- 하네스 글에 칸 여는 도구 이름을 두지 않는다(ADR-036) (← 우리 칸)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/conductor/scripts/tracks_status.py` | phase worktree(진행 중 브랜치 + `-`)는 겹침으로 세지 않는다 | 고른 안과 버린 안 |
| `hooks/test.sh` 2-g | phase worktree 겹침 제외 · 별개 PR · 트랙 표 없음 · 끝난 worktree 케이스 | 테스트 계획 |
| `plugins/claude-harness/skills/sdd/SKILL.md` | 나눔 모드 병렬 갈래 · 구현 세션 이름 · 한 예 | 목표와 비목표 |
| `plugins/claude-harness/skills/sdd-plan/SKILL.md` | phase별 바꿀 파일 · 크기 기준 · FE · BE 관계 | 목표와 비목표 |
| `plugins/claude-harness/skills/sdd/references/design.md` | PRD 키워드 칸 = 용어집 항목을 가리킴 · Readiness 8에 동시 phase | 고른 안과 버린 안 |
| `plugins/claude-harness/skills/sdd/references/reflect.md` · `templates/.claude/rules/non-obvious-patterns.md` | 흘린 것 세 갈래 · 장치 예 | 목표와 비목표 |
| `plugins/claude-harness/skills/conductor/references/{dispatch,seat,session-end}.md` | 같은 worktree 줄 · `-impl` 이름 찾기 | 목표와 비목표 |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 판정 재료 세 줄 | 목표와 비목표 |
| `plugins/claude-harness/templates/docs/glossary.md` | 용어집 틀(새 파일) | 고른 안과 버린 안 |
| `plugins/claude-harness/skills/harness-init/SKILL.md` | 기본 생성 · 업그레이드 모드에 용어집 | 고른 안과 버린 안 |
| `plugins/claude-harness/skills/harness-doctor/SKILL.md` | §3 빈 축적소에 용어집 | 고른 안과 버린 안 |
| `plugins/claude-harness/skills/commit/SKILL.md` | 「사전 준비」 한 줄 | 목표와 비목표 |
| `docs/verify-flow-2026-11-25/ADR.md` · `docs/design-tools-2026-11-25/ADR.md` | ADR-019 · ADR-017 머리 갱신 줄 | 고른 안과 버린 안 |
| `docs/glossary.md` · `docs/design-notes.md` | 이 레포 용어집(새 파일) · 0.57.0 줄 | 목표와 비목표 |

## 요청 하나 따라가기

```mermaid
flowchart LR
  T[트랙 worktree<br/>계획 커밋] --> A[git worktree add<br/>feature/트랙-phaseA]
  A --> TC[phase A: 테스트 커밋]
  TC --> I[-impl 구현 커밋]
  I --> J[판정 둘 · phase A 폴더에서]
  J --> S[트랙 worktree: index.json 갱신]
  S --> M[트랙 브랜치로 merge]
  M --> R[worktree 지움 · -impl 닫음]
```

## 테스트 전략

- 새 테스트는 지휘 현황 phase worktree 겹침 제외 묶음이다(`hooks/test.sh` 2-g). 지휘가 거짓 겹침을 보고 디스패치를 멈추는 피해라 「필요한 테스트」(`docs/test-trim-2026-11-30/ADR.md`) 기준에 맞는다. 나머지는 글이라 grep 출력과 사람이 읽기로 판정한다 (← 테스트 계획)

## 배포와 롤백

- 버전은 올리지 않는다. 되돌릴 때는 PR 머지 커밋을 되돌린다. 날짜 폴더 문서는 기록이라 그대로 둔다 (← 검증 세션)
