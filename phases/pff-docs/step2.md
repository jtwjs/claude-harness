# Step 2: reflect-ship-audit

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10 · AC-11 · AC-12 · 「상황별 동작」의 규칙 후보 두 줄
- plugins/claude-harness/skills/sdd/references/reflect.md
- plugins/claude-harness/skills/sdd/references/ship.md
- plugins/claude-harness/agents/rule-auditor.md
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/skills/harness-gaps/SKILL.md

## 의도

- 채우는 수용 조건: AC-10 · AC-11 · AC-12 — 어긴 규칙을 세고, 답 없는 후보를 한 번 더 묻고, 걸린 적 없는 규칙을 지울 후보와 가른다

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다
- 「어긴 규칙」은 구현 규칙 판정이 「어김」으로 낸 규칙 id다. 계획 판정의 어김은 들지 않는다

### 고침 1: plugins/claude-harness/skills/sdd/references/reflect.md

지금 글자

````text
- **반복**(같은 지시·같은 교정·안 불린 스킬·같은 수작업) →
````

새 글자

````text
- **반복**(같은 지시·같은 교정·안 불린 스킬·같은 수작업·이번 구현 판정에서 어긴 규칙) →
````

### 고침 2: plugins/claude-harness/skills/sdd/references/reflect.md

지금 글자

````text
그대로 `.claude/observations.md`에 +1. 승격
````

새 글자

````text
그대로 `.claude/observations.md`에 +1. 어긴 규칙은 규칙마다 「불발」로 센다. 한 PR에서 여러 곳을 어겼어도 1이고, 고친 어김도 센다. 규칙 id는 구현 규칙 판정의 어김에서 읽는다. 공개 레포에서 가린 보안 규칙은 세지 않는다. 승격
````

### 고침 3: plugins/claude-harness/skills/sdd/references/ship.md

지금 글자

````text
승인받지 못한 규칙은 적용하지 않고 회고의 「남긴 자산」을 고친다.
````

새 글자

````text
PR은 승인받았는데 답이 없는 규칙 후보가 있으면 그 후보만 한 번 더 짧게 묻는다. 또 답이 없으면 후보로 남기고 이어 간다. 버림이나 보류로 답한 후보는 다시 묻지 않는다. 승인받지 못한 규칙은 적용하지 않고 회고의 「남긴 자산」을 고친다.
````

### 고침 4: plugins/claude-harness/agents/rule-auditor.md

지금 글자

````text
판정을 받지 못한 줄이다. 아래의 「그 id의 줄」은 근거로 쓰는 줄만 말한다.
````

새 글자

````text
판정을 받지 못한 줄이다. 아래의 「그 id의 줄」은 근거로 쓰는 줄만 말한다. 그 가운데 `result` 칸이 「해당없음」이 아닌 줄을 「쓰인 줄」이라고 한다. 「해당없음」은 규칙이 걸릴 일이 없었다는 답이라 쓰인 것으로 세지 않는다.
````

### 고침 5: plugins/claude-harness/agents/rule-auditor.md

지금 글자

````text
가장 늦은 것과 그 바로 앞 것에 그 id의 줄이 없고 그보다 앞의 것에는 있으면 「지울 후보」다. 근거는 그 id의 줄이 있는 가장 늦은 날이다.
````

새 글자

````text
가장 늦은 것과 그 바로 앞 것에 그 id의 쓰인 줄이 없고 그보다 앞의 것에는 있으면 「지울 후보」다. 근거는 쓰인 줄이 있는 가장 늦은 날이다. 가장 늦은 두 달 파일에 그 id의 「해당없음」 줄이 있으면 근거에 「최근 두 달은 해당없음만」을 붙인다.
````

### 고침 6: plugins/claude-harness/agents/rule-auditor.md

지금 글자

````text
   - `LOG`에 그 id의 줄이 하나도 없으면
````

새 글자

````text
   - 그 id의 줄은 있는데 쓰인 줄이 하나도 없으면 후보로 내지 않는다. 표 아래에 「걸린 적 없음: <개수>개」 한 줄을 쓴다. id를 적는 법은 아래 「모름」 줄과 같다. 한 번도 안 걸린 규칙과 쓰이다가 안 쓰이게 된 규칙은 다르다.
   - `LOG`에 그 id의 줄이 하나도 없으면
````

### 고침 7: plugins/claude-harness/agents/rule-auditor.md

지금 글자

````text
지울 후보는 규칙 줄 하나와 그 id의 줄이 있는 가장 늦은 날을 쓴다.
````

새 글자

````text
지울 후보는 규칙 줄 하나와 절차 6이 정한 근거를 쓴다.
````

### 고침 8: plugins/claude-harness/skills/conductor/references/decisions.md

지금 글자

````text
「지울 후보: 없음」 · 「모름: 기록 없음」
````

새 글자

````text
「지울 후보: 없음」 · 「걸린 적 없음」 · 「모름: 기록 없음」
````

### 고침 9: plugins/claude-harness/skills/conductor/references/decisions.md

지금 글자

````text
「지울 후보」 행은 그 규칙이 기록에 마지막으로 판정되거나 거절된 날을 같이 보이고,
````

새 글자

````text
「지울 후보」 행은 감사가 적은 근거를 같이 보이고,
````

### 고침 10: plugins/claude-harness/skills/harness-gaps/SKILL.md

지금 글자

````text
「지울 후보: 없음」 · 「모름: 기록 없음」
````

새 글자

````text
「지울 후보: 없음」 · 「걸린 적 없음」 · 「모름: 기록 없음」
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `grep -rln '걸린 적 없음' plugins/claude-harness`가 감사 글 · 결정 글 · harness-gaps 글 셋을 낸다
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 다른 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**`)은 고치지 않는다. `plugins/claude-harness/templates/CLAUDE.md.tmpl`도 고치지 않는다
