# Step 10: rqm-story-number

## 읽어야 할 파일

- plugins/claude-harness/skills/request-map/SKILL.md 「틀과 저장」 2번 끝 문장(step 9가 더한 문장, 고칠 곳)
- plugins/claude-harness/skills/tutorial/assets/tutorial-template.html 한 줄 이야기 `.node-k`의 「N · 이름」(고치지 않는다)

## 의도

- 채우는 수용 조건: request-map이 페이지 지도 몫을 지운 뒤 보이는 장 번호가 어긋나지 않는다(ADR-050 결정 6)
- 왜: 새 맥락 리뷰 2회차 🟡(확인함). step 9 문장은 `href` · `.badge` · 「N장」만 말한다. 한 줄 이야기 상자는 「N · 이름」 꼴이라 이 문장에 걸리지 않아, 지운 뒤 「1 · 2 · 4 · 5」로 남을 수 있다

## 작업

step 9가 더한 문장(「장 칸을 가리키는 `href="#ch-N"` · `.badge` 숫자 · 「N장」 글자도 같은 번호로 당긴다.」)의 목록에 「한 줄 이야기의 「N · 」 번호」를 더한다. 다른 글은 고치지 않는다.

## Acceptance Criteria

- `verify.$step.test` 통과 — 검증 세션이 판정한다
- request-map SKILL.md에서 `grep -c '한 줄 이야기의'` ≥ 1 · `grep -c '같은 번호로 당긴다'` 가 1 · `grep -c 'ch-3'` 가 0
- 범위: `git diff --numstat <step 10 시작 sha>` 가 request-map/SKILL.md `1 1` 뿐
- tdd: false 이유: 스킬 글 한 구절이다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/pgf/index.json`의 step 10에 적는다.

## 금지사항

- hook 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `phases/*/` · 회고는 고치지 않는다. 틀을 고쳐야 하면 멈춘다.
