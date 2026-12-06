# Step 5: live-check

## 읽어야 할 파일

- docs/slim-2026-12-06/ARCHITECTURE.md 「테스트 전략」

## 의도

- 실제 환경 step(리뷰 앞 마지막). kind: measure · tdd: false. 검증 세션이 돈다

## 작업

- 바뀐 스킬로 4 case 답을 받는 실행은 이번 승인 밖이다. 실제 도구 실행은 step 4(다시 채점)가 겸한다
- 뒤 단계에서 참고 문서를 읽지 않고 지나치는지(설계서 「가설」 틀린 신호) 돈 안 드는 꼴로 한 번 본다(지휘 요청 2026-12-06): 새 맥락 하위 에이전트 하나에 바뀐 `plugins/claude-harness/skills/sdd/SKILL.md` 본문만 주고, 단계 셋(① DESIGN 설계서 쓰기 · ② IMPLEMENT · ③ REVIEW)마다 「이 단계에 들어간다. 지금 무엇을 읽나」를 묻는다. 답이 각각 design.md · implement.md · review.md를 집으면 통과다. 묻는 글과 답 첫 줄을 summary에 적는다. 못 보면 PR에 미확인으로 적는다
- 첫 진입 크기 뒤 값을 옮기기 전과 같은 방법으로 잰다: `wc -c` · `LC_ALL=en_US.UTF-8 wc -m` on `plugins/claude-harness/skills/sdd/SKILL.md` · `plugins/claude-harness/skills/sdd/references/interview.md` · `plugins/claude-harness/docs/principles/ask-questions.md` · `plugins/claude-harness/docs/principles/INDEX.md` (AC-12, 앞 값 56,592B · 29,064자)

## Acceptance Criteria

- `summary`에 단계 셋 확인 결과(묻는 글 · 답 첫 줄 · 통과 여부)와 첫 진입 크기 전후가 있다

## 검증 절차

- 결과는 `phases/slim/index.json` step 5에 적는다

## 금지사항

- 유료 실행(`claude -p`)을 하지 않는다. 하위 에이전트는 이 세션 안에서 부른다
