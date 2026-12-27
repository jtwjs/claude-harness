# Step 9: review-round-1

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- plugins/claude-harness/skills/sdd/references/interview.md: 「작은 일의 길」
- plugins/claude-harness/skills/sdd/references/review.md: 「회차 기록」
- plugins/claude-harness/skills/conductor/references/dispatch.md: 「작은 일」 문단

## 의도

- 새 세션 글 리뷰 1회차의 지적 둘을 고친다: 보안 지적 3501b72-1(고침 1 · 2), 3501b72-2(고침 3: 지휘가 맡긴 작은 일이 작은 일의 길을 어디까지 따르는지 두 글이 다르게 말한다)
- 닿는 수용 조건: AC-9

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다

### 고침 1: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
고친 어김도 PR 본문 「리뷰 결과」에 한 줄로 쓴다. 공개 레포의 보안 규칙이면 같은 글 「회차 기록」의 `phases/`를 지운 뒤 줄대로 내용을 가린다. 이어서
````

새 글자

````text
고친 어김도 PR 본문 「리뷰 결과」에 한 줄로 쓴다. 이어서
````

### 고침 2: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
남은 지적과 안 고친 이유는 PR 본문 「리뷰 결과」에 쓴다. 🔴가
````

새 글자

````text
남은 지적과 안 고친 이유는 PR 본문 「리뷰 결과」에 쓴다. 공개 레포의 보안 지적은 규칙 판정에서 나왔든 리뷰에서 나왔든 같은 글 「회차 기록」의 `phases/`를 지운 뒤 줄대로 내용을 가린다. 🔴가
````

### 고침 3: plugins/claude-harness/skills/conductor/references/dispatch.md

지금 글자

````text
나머지 차례는 리뷰까지 인터뷰 글의 「작은 일의 길」을 따른다.
````

새 글자

````text
나머지 차례는 회고와 PR까지 인터뷰 글의 「작은 일의 길」을 따른다.
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 바뀐 파일은 위 둘뿐이다
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**` · `templates/CLAUDE.md.tmpl`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 커밋 메시지에는 `보안 지적 3501b72-1`과 고친 파일만 쓰고, 그 내용은 쓰지 않는다
