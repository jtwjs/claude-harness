# Step 10: align-decision-owner

규칙 글 감사에서 나온 부딪힘 둘을 고친다. 결정 주체: 지휘, 2027-01-01. 이것이 글의 마지막 고침이다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/read-first-2027-01-01/DESIGN-DOC.md: 「기준선」 · 「상황별 동작」

## 의도

- 첫째 · 둘째: 세션이 정한 것이 PRD와 ADR에서 「AI 추천 수용」으로 적혀 사용자가 고른 것처럼 읽히지 않게 한다
- 셋째: 결정이 놓이는 세 자리를 모두 본다. 표 밖에 적은 결정을 사용자에게 다시 묻지 않게 한다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

아래 글자대로 바꾼다. 「지금」의 글자는 그 파일에 정확히 한 번 나온다. 아니면 멈추고 알린다

1. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
배경 3줄 · 결정 · **결정 주체**(사람 / AI 추천 수용) ·
````

새 글자

````text
배경 3줄 · 결정 · **결정 주체**(사람 / AI 추천 수용 / 정한 쪽) ·
````

2. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
**결정 주체**(사람 / AI 추천 수용) · 대안(
````

새 글자

````text
**결정 주체**(사람 / AI 추천 수용 / 정한 쪽) · 대안(
````

3. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
세 장 안의 결정이 설계서 「고른 안과 버린 안」에 없으면 설계서로 돌아가 묻는다
````

새 글자

````text
세 장 안의 결정이 설계서 「고른 안과 버린 안」 · 「열린 질문과 누가 정하나」의 답이 난 줄 · 「맥락」 어디에도 없으면 설계서로 돌아가 묻는다
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only HEAD~1`이 위의 한 파일만 낸다

## 검증 절차

1. 검증 세션이 위 명령과 AC-1 · AC-3을 다시 돌리고, 글 리뷰 3회차를 부른다. 3회차가 마지막이다

## 금지사항

- step 1의 「금지사항」과 같다: hook 우회 · 테스트 파일 수정 · 검사와 스크립트의 코드 고치기 · 요청 범위 밖 수정 금지. 두 리뷰어의 글은 고치지 않는다. 적힌 새 글자를 다듬지 않는다
