# Step 1: small-work-path

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9 · 「상황별 동작」의 작은 일 세 줄
- docs/plans/plugin-five-fix-2026-12-27/ARCHITECTURE.md: 「작은 일의 길」
- docs/plans/plugin-five-fix-2026-12-27/ADR.md: ADR-133(작은 일의 길)
- plugins/claude-harness/skills/sdd/references/interview.md
- plugins/claude-harness/skills/sdd/SKILL.md
- plugins/claude-harness/skills/sdd/references/plan.md
- plugins/claude-harness/skills/conductor/references/dispatch.md

## 의도

- 채우는 수용 조건: AC-9 — 작은 일이 어느 글로 들어와도 같은 다섯 줄로 간다

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다
- 바꾸지 않는 줄: `skills/absorb/SKILL.md`의 「한 문장」 세 줄(들여올 것의 크기를 재는 말) · `references/plan.md` 3-b의 「한 문장으로 말할 수 있는 수정」(시안을 볼지 가르는 말) · `skills/why/SKILL.md` 「크기」(이미 같은 잣대)

### 고침 1: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
들은 것 한 줄 → WHY 한 질문 → 수용 조건 1~3줄로 끝. PRD를 만들지 않는다
````

새 글자

````text
아래 「작은 일의 길」대로 한다. PRD를 만들지 않는다
````

### 고침 2: plugins/claude-harness/skills/sdd/references/interview.md

지금 글자

````text
작은 일을 전 과정으로 돌리면 사람이 이 흐름을 피하게 된다.

## 순서 (보통 이상)
````

새 글자

````text
작은 일을 전 과정으로 돌리면 사람이 이 흐름을 피하게 된다.

### 작은 일의 길

크기가 「작다」면 여기서 `sdd`를 끝내고 아래 차례로 한다(하네스 레포 ADR-133(작은 일의 길)). 설계 확정 · 계획 승인 · 마무리에서 멈추지 않는다. 계획 글과 구현 글은 읽지 않는다. 단계 줄은 1을 마쳤을 때 `단계 끝: 설계`까지만 쓴다.

1. 들은 것을 한 줄로 되비추고 까닭을 한 번 묻는다. 답을 받으면 수용 조건 1~3줄을 보이고, 승인을 기다리지 않고 이어 간다.
2. 고칠 파일에 걸리는 규칙을 `python3 "$(claude-harness root)/scripts/rule_index.py" for <고칠 파일…>`로 찾아 읽고 고친다. 종료 2면 나온 오류를 마지막 보고에 한 줄 적고 이어 간다. 고치다 다른 방법이 둘 이상 나오면 멈추고 「보통 이상」으로 다시 가른다.
3. 커밋하고 새 세션 리뷰를 한 번 받는다. `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md`의 「새 세션 리뷰」 절을 따른다. 리뷰어가 걸리는 규칙까지 보므로 규칙 판정과 체크리스트는 돌리지 않고, `CHECKED`에는 「없음」을 쓴다. 지적은 step을 만들지 않고 고치고, 고친 부분만 다시 본다. 남은 지적과 안 고친 이유는 PR 본문 「리뷰 결과」에 쓴다. PR을 올리면 안 될 문제가 남으면 PR 앞에서 멈추고 알린다. 처음 요청에 PR이 있었으면 묻지 않고 push한 뒤 리뷰를 받는다. 처음 요청에 PR이 없었으면 커밋한 뒤 리뷰를 부르기 전에 PR을 올릴지 한 줄로 묻는다. 올리면 push하고 리뷰를 받는다. 올리지 않으면 push하지 않고 한 번만 받는다.
4. 회고 한 장을 PR 본문에 쓸 글로 적는다. `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/reflect.md` 「1. 회고 1장」을 따르고 그 글의 다른 절은 돌지 않는다. 규칙 후보는 규칙 파일에 쓰지 않고 후보 줄로 남긴다.
5. 올리기로 했으면 `pr-write`로 PR을 올린다. 올리지 않기로 했으면 회고를 마지막 보고에 싣고 끝낸다.

## 순서 (보통 이상)
````

### 고침 3: plugins/claude-harness/skills/sdd/SKILL.md

지금 글자

````text
| 하나 | 작은 작업(diff 한 문장) · 지휘 없이 혼자 도는 작업 | 한 세션이 ①~⑤를 이 흐름 그대로 |
````

새 글자

````text
| 하나 | 지휘 없이 혼자 도는 작업 · 지휘가 세션 하나로 맡긴 작은 일 | 한 세션이 ①~⑤를 이 흐름 그대로. 크기가 「작다」면 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md` 「작은 일의 길」대로 |
````

### 고침 4: plugins/claude-harness/skills/sdd/SKILL.md

지금 글자

````text
세 곳에서만 멈춘다(🎨 제외).
````

새 글자

````text
세 곳에서만 멈춘다(🎨 제외). 크기가 「작다」면 이 세 곳에서 멈추지 않는다.
````

### 고침 5: plugins/claude-harness/skills/sdd/SKILL.md

지금 글자

````text
크기가 「작다」면 수용 조건을 적어 보인 것으로 끝난다 |
````

새 글자

````text
크기가 「작다」면 수용 조건을 적어 보인 것으로 끝나고, 뒤의 단계 줄은 쓰지 않는다 |
````

### 고침 6: plugins/claude-harness/skills/sdd/references/plan.md

지금 글자

````text
## 설계문서가 없을 때

`docs/plans/<기능-날짜>/`에
````

새 글자

````text
## 설계문서가 없을 때

크기가 「작다」면 세 장도 계획도 만들지 않고 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md` 「작은 일의 길」을 따른다. 그 밖에 `docs/plans/<기능-날짜>/`에
````

### 고침 7: plugins/claude-harness/skills/conductor/references/dispatch.md

지금 글자

````text
**한 문장 diff 작업**(diff를 한 문장으로 설명할 수 있는 작업)은 그 영역의
````

새 글자

````text
**작은 일**(`${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/interview.md` 「0. 크기를 먼저 본다」의 「작다」)은 그 영역의
````

### 고침 8: plugins/claude-harness/skills/conductor/references/dispatch.md

지금 글자

````text
지시문에 「구현 전에 계획과 바꿀 파일을 지휘에 보내고 답을 기다린다」를 적는다. 계획이 오면 diff가 아직 한 문장인지 다시 본다. 아니면 구현 전에 나눔 모드를 권한다. 머지를 묻기 전에 `sdd` ③ REVIEW대로 리뷰한다(세션 하나 모드도 같은 규칙이다).
````

새 글자

````text
지시문에 「고치기 전에 수용 조건과 바꿀 파일을 지휘에 보내고 답을 기다린다」를 적는다. 다른 트랙과 겹치는 파일을 지휘가 보기 때문이다. 받으면 아직 「작다」인지 다시 본다. 아니면 고치기 전에 나눔 모드를 권한다. 나머지 차례는 리뷰까지 인터뷰 글의 「작은 일의 길」을 따른다.
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rn '한 문장 diff' plugins/claude-harness`가 0줄
- `grep -rn '작은 일의 길' plugins/claude-harness`가 인터뷰 글 · `sdd` 글 · 계획 글 · 지휘 글에서 나온다
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 다른 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**`)은 고치지 않는다. `plugins/claude-harness/templates/CLAUDE.md.tmpl`도 고치지 않는다
