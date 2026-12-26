# Step 7: small-work-path-order

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/skills/sdd/references/interview.md

## 의도

- 채우는 수용 조건: AC-9. 다른 글과 차례가 다를 때 어느 쪽이 앞서는지 적는다

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다

### 고침 1: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
계획 글과 구현 글은 읽지 않는다. 화면 일도
````

새 글자

````text
계획 글과 구현 글은 읽지 않는다. `sdd`의 다른 글 · 질문 규칙 · `commit` 스킬과 차례가 다르면 이 절을 따른다. 프로젝트 규칙과 머지 조건은 그대로 따른다. 화면 일도
````

### 고침 2: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
PR을 올리면 안 될 문제가 남으면 PR 앞에서
````

새 글자

````text
🔴가 남으면 PR 앞에서
````

### 고침 3: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
회고를 파일로 만들지 않고 마지막 보고에
````

새 글자

````text
회고를 마지막 보고에
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -c '파일로 만들지 않고\|올리면 안 될 문제' plugins/claude-harness/skills/sdd/references/interview.md`가 0
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 다른 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**`)은 고치지 않는다. `plugins/claude-harness/templates/CLAUDE.md.tmpl`도 고치지 않는다
