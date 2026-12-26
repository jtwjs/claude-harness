# Step 6: small-work-path-fix

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- docs/plans/plugin-five-fix-2026-12-27/ADR.md: ADR-133(작은 일의 길)
- plugins/claude-harness/skills/sdd/references/interview.md
- plugins/claude-harness/skills/sdd/SKILL.md
- plugins/claude-harness/skills/conductor/references/dispatch.md
- plugins/claude-harness/skills/sdd/references/ship.md

## 의도

- 채우는 수용 조건: AC-9 · AC-11. 글 시험에서 나온 빈칸을 메운다

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다

### 고침 1: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
계획 글과 구현 글은 읽지 않는다. 단계 줄은
````

새 글자

````text
계획 글과 구현 글은 읽지 않는다. 화면 일도 모양을 고를 것이 없을 때만 이 길로 하고, 디자인 트랙의 글은 읽지 않는다. 모양을 고를 것이 있으면 다른 방법이 있는 것이라 「보통 이상」이다. 단계 줄은
````

### 고침 2: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
2. 고칠 파일에 걸리는 규칙을
````

새 글자

````text
2. 지금 브랜치가 기준 브랜치(`bash "$(claude-harness root)/scripts/base-branch.sh"` 출력)면 새 브랜치를 만든다. 고칠 파일에 걸리는 규칙을
````

### 고침 3: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
멈추고 「보통 이상」으로 다시 가른다.
````

새 글자

````text
멈추고 「보통 이상」으로 다시 가른다. 고친 뒤 수용 조건을 하나씩 확인하고, 못 본 것은 PR 본문 「못 본 것」에, 눈으로 볼 것은 「사람이 볼 것」에 쓴다.
````

### 고침 4: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
3. 커밋하고 새 세션 리뷰를 한 번 받는다. `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md`의 「새 세션 리뷰」 절을 따른다. 리뷰어가 걸리는 규칙까지 보므로 규칙 판정과 체크리스트는 돌리지 않고, `CHECKED`에는 「없음」을 쓴다.
````

새 글자

````text
3. 승인을 묻지 않고 커밋한다. `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「규칙 판정」의 구현 명령을 한 번 돌리고, 나온 글을 그대로 `claude-harness:rule-judge`에 준다. 「부르지 않는다」가 나오면 넘어간다. 어김은 고쳐 커밋하고 다시 판정하지 않는다. 고친 어김도 PR 본문 「리뷰 결과」에 한 줄로 쓴다. 공개 레포의 보안 규칙이면 같은 글 「회차 기록」의 `phases/`를 지운 뒤 줄대로 내용을 가린다. 이어서 같은 글의 「새 세션 리뷰」 절대로 리뷰를 한 번 받는다. 체크리스트는 돌리지 않고, `CHECKED`에는 「없음」을 쓴다.
````

### 고침 5: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
올리지 않으면 push하지 않고 한 번만 받는다.
````

새 글자

````text
올리지 않으면 push하지 않고 한 번만 받는다. 이때는 고친 뒤 다시 부르지 않고, 남은 지적을 마지막 보고에 쓴다.
````

### 고침 6: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
올리지 않기로 했으면 회고를 마지막 보고에 싣고 끝낸다.
````

새 글자

````text
올리지 않기로 했으면 회고를 파일로 만들지 않고 마지막 보고에 싣고 끝낸다.
````

### 고침 7: plugins/claude-harness/skills/sdd/SKILL.md

지금 글자

````text
| 예 (UI·화면) | **디자인 트랙** |
````

새 글자

````text
| 예 (UI·화면. 크기가 「작다」면 뺀다) | **디자인 트랙** |
````

### 고침 8: plugins/claude-harness/skills/conductor/references/dispatch.md

지금 글자

````text
**화면 일**: 화면을 만들거나 바꾸는 일이면
````

새 글자

````text
**화면 일**: 화면을 만들거나 바꾸는 일이면(아래 「작은 일」은 뺀다)
````

### 고침 9: plugins/claude-harness/skills/conductor/references/dispatch.md

지금 글자

````text
다른 트랙과 겹치는 파일을 지휘가 보기 때문이다.
````

새 글자

````text
다른 트랙과 겹치는 파일을 지휘가 보기 때문이다. 까닭과 PR을 올릴지도 미리 적고, 설계서와 관문 둘은 걸지 않는다고 적는다.
````

### 고침 10: plugins/claude-harness/skills/sdd/references/ship.md

지금 글자

````text
또 답이 없으면 후보로 남기고 이어 간다.
````

새 글자

````text
또 답이 없으면 후보로 남기고 이어 간다. 후보를 집어 말하지 않은 대답(「응, 올려」)은 답이 없는 것으로 본다.
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -n '리뷰어가 걸리는 규칙까지' plugins/claude-harness/skills/sdd/references/interview.md`가 0줄
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 다른 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**`)은 고치지 않는다. `plugins/claude-harness/templates/CLAUDE.md.tmpl`도 고치지 않는다
