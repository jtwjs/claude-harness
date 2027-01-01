# Step 9: surface-risk-from-folded-cells

글 리뷰 2회차의 지적(9e7ec07-1)을 고친다. 결정 주체: 지휘, 2027-01-01.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/read-first-2027-01-01/DESIGN-DOC.md: 「기준선」 · 「상황별 동작」

## 의도

- 접은 칸에 있는 것을 사람이 승인 전에 읽는다고 적은 옛 틀의 말을 없앤다. 사람이 볼 위험과 정할 숫자는 위에 둔다
- 바꿀 글 13개에서 그런 줄을 모두 찾았다. 셋이고 아래가 그 셋이다
- `tdd: false`. 까닭: 플러그인에는 테스트를 두지 않는다(ADR-072)

## 작업

아래 글자대로 바꾼다. 「지금」의 글자는 그 파일에 정확히 한 번 나온다. 아니면 멈추고 알린다

1. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
「상세 설계」에는 사람이 확정 전에 알아야 할 몇 줄과, ARCHITECTURE를 가리키는 줄만 쓴다
````

새 글자

````text
「상세 설계」에는 요지 몇 줄과, ARCHITECTURE를 가리키는 줄만 쓴다
````

2. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
← 사람이 확정 전에 알아야 할 몇 줄 + `- 보안:` 줄(보안 · 개인정보 · 운영 · 비용) + `- 되돌리기:` 줄(되돌릴 수 있는지와 배포에서 알아야 할 것) + 「자세한 것은 ARCHITECTURE.md」. 늘 마지막 칸이다
````

새 글자

````text
← 요지 몇 줄 + `- 보안:` 줄(보안 · 개인정보 · 운영 · 비용) + `- 되돌리기:` 줄(되돌릴 수 있는지와 배포에서 알아야 할 것) + 「자세한 것은 ARCHITECTURE.md」. 보안이나 되돌리기에 위험이 있으면 카드의 「위험」에도 쓴다. 늘 마지막 칸이다
````

3. `plugins/claude-harness/skills/sdd/references/design.md`

지금

````text
모르면 「추정 모음」으로(검증 세션이 초안, 사람이 검수)
````

새 글자

````text
모르면 「추정 모음」으로(검증 세션이 쓴다. 사람이 정할 숫자는 「열린 질문과 누가 정하나」에 올린다)
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --name-only HEAD~1`이 위의 한 파일만 낸다

## 검증 절차

1. 검증 세션이 위 명령과 AC-1 · AC-3을 다시 돌리고, 글 리뷰 3회차를 부른다. 3회차가 마지막이다

## 금지사항

- step 1의 「금지사항」과 같다: hook 우회 · 테스트 파일 수정 · 검사와 스크립트의 코드 고치기 · 요청 범위 밖 수정 금지. 적힌 새 글자를 다듬지 않는다
