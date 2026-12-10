# Step 4: real-env

## 읽어야 할 파일

- docs/hgf-2026-12-10/PRD.md
- plugins/claude-harness/hooks/hypothesis-gate.sh

## 의도

- 채우는 수용 조건: AC-1 ~ AC-5를 실제 훅 경로로 한 번씩 — 테스트가 통과해도 실제 입력 꼴에서 깨지는 것을 리뷰 전에 찾는다

## 작업

- kind: measure, tdd: false
- 레포의 훅 파일을 가짜 지휘 자리 설정(`CLAUDE_CONDUCTOR_CONFIG`) · 임시 원장(`CLAUDE_HYPOTHESIS_LEDGER`) · 임시 훅 기록(`CLAUDE_HARNESS_HOOK_LOG`)으로 부른다. 실제 원장에 시험 줄을 넣지 않는다
- 입력 꼴 다섯: 사람 프롬프트 · Inbox 답(머리 줄 없음) · 승인 답(머리 줄 없음) · 세션 간 메시지 · `[seat]` 깨움. 꼴마다 판정 지시가 붙는지와 훅 기록 줄을 남긴다
- 판정 지시가 나온 꼴은 그 안내대로 `ledger.py append`를 한 번 불러 원장에 붙은 줄을 남긴다
- 고친 훅 10회 시간을 잰다

## Acceptance Criteria

- 실행한 명령과 출력을 `summary`에 남긴다

## 금지사항

- 실제 원장 `~/.claude/hypothesis-ledger.jsonl`에 쓰지 않는다
- 실제 대화 원문을 입력으로 쓰지 않는다
