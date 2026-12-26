# Step 7: fix-guard-claim

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/docs/merge-conditions.md: 「조건」 5번(고치지 않는다)

## 의도

- 채우는 수용 조건: AC-8 · AC-10. 글 리뷰 2회차의 지적 하나를 고친다. 필요한 새 세션 리뷰를 안 돌린 PR은 가드가 보고 확인 창을 띄운다

## 작업

- `tdd: false`. 까닭: 이 레포는 플러그인에 새 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 「지금 글자」를 「새 글자」로 바꾼다. 찾은 곳이 하나가 아니면 고치지 않고 알린다

### 7-1. `plugins/claude-harness/skills/conductor/references/decisions.md`

지금 글자:

`````text
머지 가드가 못 보는 것이라, 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다.
`````

새 글자:

`````text
머지 가드가 못 보는 것이 있어, 다른 조건이 다 채워졌으면 확인 창 없이 머지될 수 있기 때문이다.
`````

### 7-2. `plugins/claude-harness/skills/conductor/references/decisions.md`

지금 글자:

`````text
     - 체크리스트나 필요한 새 세션 리뷰를 안 돌렸거나, PR 본문 「못 본 것」에 확인 필요가 남았다. 그 사실을 한 줄로 붙인다
`````

새 글자:

`````text
     - 리뷰 체크리스트를 안 돌렸거나, PR 본문 「못 본 것」에 확인 필요가 남았다. 그 사실을 한 줄로 붙인다
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 장면 모음의 머지 조건 글 검사 어긋남 0. 검증 세션이 돌린다
- `git diff --name-only`에 위 한 파일만 있다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘과 머지 조건 글 검사를 돌린다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 규칙 파일 수정 · 테스트 파일 수정 금지
