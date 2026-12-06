# Step 5: live-check

## 읽어야 할 파일

- docs/slim-2026-12-06/ARCHITECTURE.md 「테스트 전략」

## 의도

- 실제 환경 step(리뷰 앞 마지막). kind: measure · tdd: false. 검증 세션이 돈다

## 작업

- 해당 없음: 스킬 글 · 시험 · 측정 스크립트만 바뀌었다. 바뀐 스킬로 답을 받는 실행은 이번 승인 밖이다. 실제 도구 실행은 step 4(다시 채점)가 겸한다
- 첫 진입 크기 뒤 값을 옮기기 전과 같은 방법으로 잰다: `wc -c` · `LC_ALL=en_US.UTF-8 wc -m` on `plugins/claude-harness/skills/sdd/SKILL.md` · `plugins/claude-harness/skills/sdd/references/interview.md` · `plugins/claude-harness/docs/principles/ask-questions.md` · `plugins/claude-harness/docs/principles/INDEX.md` (AC-12, 앞 값 56,592B · 29,064자)

## Acceptance Criteria

- `summary`에 「해당 없음: 이유」와 첫 진입 크기 전후가 있다

## 검증 절차

- 결과는 `phases/slim/index.json` step 5에 적는다

## 금지사항

- 유료 실행을 하지 않는다
