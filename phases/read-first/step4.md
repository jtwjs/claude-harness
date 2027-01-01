# Step 4: tighten-after-trial

step 3의 AC-5를 돌려 나온 것을 고친다. step 3은 이 step 뒤에 다시 돈다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/read-first-2027-01-01/PRD.md: 「상황별 동작」 · 「수용 조건」의 AC-5

## 의도

- 채우는 수용 조건: AC-5. 새 글로 쓴 설계서의 카드가 1440×900 첫 화면에서 마지막 줄이 잘렸다. 위험 줄이 같은 말을 두 번 쓰게 시켰기 때문이다
- 나머지 셋은 글을 따라 쓴 에이전트가 뜻을 추측하거나 수를 틀리게 쓴 곳이다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

아래 글자대로 바꾼다. 「지금」의 글자는 그 파일에 정확히 한 번 나온다. 아니면 멈추고 알린다

1. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
 — 확인 못 함: <그 줄> · <까닭> · <기대는 결정>` 한 줄을 쓴다
````

새 글자

````text
 — 확인 못 함: <까닭> · <기대는 결정>` 한 줄을 쓴다. 열린 줄의 글을 다시 옮기지 않는다
````

2. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
ADR로 가거나 데이터 · API · 에러 · 삭제 · 보안 · 장부 · 규칙이나 기준에 걸리는 것은 표에 더 두고
````

새 글자

````text
ADR로 가거나 「새 눈 검토」의 여섯에 걸리는 것은 표에 더 두고
````

3. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
(<정한 쪽> · 「<볼 칸>」)` 한 줄로 쓴다.
````

새 글자

````text
(<정한 쪽> · 「<볼 칸>」)` 한 줄로 쓴다. 번호나 버린 것이 없으면 그 자리를 뺀다.
````

4. `plugins/claude-harness/skills/sdd/references/human-card.md`

지금

````text
세션이 정한 나머지의 개수와
````

새 글자

````text
세션이 정한 것 가운데 1을 뺀 나머지의 개수와
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only HEAD~1`이 위의 두 파일만 낸다

## 검증 절차

1. 검증 세션이 위 명령을 돌리고 step 3을 다시 돈다

## 금지사항

- step 1의 「금지사항」과 같다: hook 우회 · 테스트 파일 수정 · 검사와 스크립트의 코드 고치기 · 요청 범위 밖 수정 금지. 적힌 새 글자를 다듬지 않는다
