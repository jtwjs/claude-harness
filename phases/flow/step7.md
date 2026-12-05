# Step 7: live-check

## 읽어야 할 파일

- docs/flow-2026-12-05/PRD.md (수용 조건 AC-1 · AC-7 · AC-9)

## 의도

- 채우는 수용 조건: AC-1 · AC-7 · AC-9의 0건 출력 — 이 트랙의 실제 환경 step(ADR-037 결정 5). 검증 세션이 돈다

## 작업

- 실제 환경: 이 트랙은 글만 바뀌어 돌릴 동작이 없다. 대신 새 규칙의 기존 위반 0건을 출력으로 남긴다
  1. 구현 세션에게 테스트를 돌리라고 읽히는 줄: `plugins/claude-harness`에서 「위 AC 명령을 실제 실행한다」 grep 0건. 지시문 템플릿 「완료 조건」에는 「테스트 출력은 검증 세션」 줄이 있다(「자기 쪽 명령」은 타입 검사 · 린트 · 빌드라 남는다, step 4 판정 때 계획을 고침)
  2. 학습 카드 빈칸: `plugins/claude-harness`에서 「빈칸:」 · 「정답:」 · 「빈칸은 카드」 grep 0건
  3. 질문 자리 도구 이름: `plugins/claude-harness/skills/conductor`에서 `Inbox` · `plannotator` grep 0건
- 실행한 명령과 출력을 `summary`에 적는다

## Acceptance Criteria

- 위 세 grep이 0건이다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 `phases/flow/index.json`에 적는다

## 금지사항

- 코드 · 글을 고치지 않는다(측정 전용). 0건이 아니면 수정 step을 만든다
