# ARCHITECTURE — flow

> 원문: 같은 폴더의 [DESIGN-DOC.md](DESIGN-DOC.md) · [PRD.md](PRD.md). 기술 결정은 [ADR.md](ADR.md)의 ADR-037.

기존 구조 그대로 — 바뀌는 층: 없음. 플러그인 스킬 · 템플릿 글과 레포 문서만 바뀌고, 훅 · 스크립트 코드는 바뀌지 않는다. 구조는 루트 [CLAUDE.md](../../CLAUDE.md) 「구조」 절을 따른다 (← 목표와 비목표)

## 코드 지도

| 파일 | 이번에 하는 일 | 출처 |
|---|---|---|
| `plugins/claude-harness/skills/sdd/SKILL.md` | 구현 세션 테스트 금지 · 바뀐 부분 판정 · PR 전 전체 한 번 · `$step` 채우기는 테스트 커밋에 · 학습 카드 「시행착오」 | 목표와 비목표 |
| `plugins/claude-harness/skills/sdd-plan/SKILL.md` | 실제 환경 step · 옛 테스트 찾기 · step 템플릿 「검증 절차」를 검증 세션 몫으로 | 목표와 비목표 |
| `plugins/claude-harness/skills/harness-init/SKILL.md` | `$step.test` 늘 제안, 비우면 이유 한 줄 | 고른 안과 버린 안 |
| `plugins/claude-harness/skills/harness-doctor/SKILL.md` | `$step.test` 빈칸 ⚠️ | 고른 안과 버린 안 |
| `plugins/claude-harness/templates/.claude/references/track-brief.md` | 완료 조건 · 구현 세션 칸 · 판정 재료 시간 줄 · 학습 카드 · 머지 · 메시지 보류 | 목표와 비목표 |
| `plugins/claude-harness/docs/learning-level.md` | 「시행착오」 칸 · 「빈칸」 빼기 | 목표와 비목표 |
| `plugins/claude-harness/skills/conductor/**` | 머지 결정 한 곳 · 질문 자리 · effort가 ADR-037을 가리킴 | 목표와 비목표 |
| `docs/design-flow-2026-12-02/ADR.md` | ADR-031 머리 갱신 줄 하나 | 고른 안과 버린 안 |
| `.claude/observations.md` · `docs/design-notes.md` | 원장 한 줄 · 0.56.0 줄 | 목표와 비목표 |

## 테스트 전략

- 새 테스트는 쓰지 않는다. 「필요한 테스트」(`docs/test-trim-2026-11-30/ADR.md`) 기준에 맞는 동작 변경이 없다(글만 바뀐다). 판정은 step마다 `bash hooks/test.sh --since {since}`와 grep 출력이다 (← 테스트 계획)

## 배포와 롤백

- 버전을 올리지 않는다. 릴리스는 사용자 승인 뒤 따로 한다. 되돌릴 때는 PR 머지 커밋을 되돌린다 (← 우리 칸)
