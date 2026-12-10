# Step 1: ledger-src-field

## 읽어야 할 파일

- CLAUDE.md, docs/hgf-2026-12-10/{PRD,ARCHITECTURE,ADR}.md
- plugins/claude-harness/hooks/lib/ledger.py — 선택 칸 `OPTS`(intent · effort · verify) 처리 꼴을 따른다
- hooks/tests/ledger-write.sh — 기존 append 테스트 꼴

## 의도

- 채우는 수용 조건: AC-6 — Inbox 답 줄에 붙일 `src` 칸을 원장 쓰기가 받아야 훅이 안내할 수 있다

## 작업

- `ledger.py`에 `SRCS = ("inbox",)`를 두고, `build_entry`가 선택 칸 `src`를 받는다. 있으면 값이 `SRCS` 안이어야 하고 아니면 `Reject`(exit 2). 빠지면 줄에 쓰지 않는다
- 칸 이름 · 값은 ADR-053 참조
- 읽기 명령(`state` · `pending-*`)은 바꾸지 않는다
- 원장은 추가 전용 — 옛 줄을 고치지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since {since}` 통과(검증 세션)
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 칸이 없을 때는 기존 append 테스트가 이미 덮는다
  - 비정상 입력: `src 허용 밖 값 → exit 2 · 줄 안 늘어남`
  - 실패 경로: 해당 없음: 쓰기 실패 경로는 바뀌지 않는다
  - 상태 전이: 해당 없음: 상태 계산을 바꾸지 않는다
  - 동시성: 해당 없음

## 검증 절차

1. 하나 모드: 같은 세션이 테스트를 먼저 커밋하고 구현한다. 판정 스크립트는 쓰지 않는다
2. 결과를 `phases/hgf/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정(구현 커밋에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
