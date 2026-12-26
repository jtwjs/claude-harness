# Step 3: remove-test-writer

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-16 · 「상황별 동작」의 `test-writer` 줄
- plugins/claude-harness/agents/test-writer.md
- plugins/claude-harness/skills/sdd/references/implement.md
- plugins/claude-harness/agents/code-reviewer.md
- plugins/claude-harness/agents/feature-builder.md
- plugins/claude-harness/agents/root-cause-debugger.md
- plugins/claude-harness/skills/harness-init/SKILL.md
- plugins/claude-harness/skills/sdd/references/design.md
- plugins/claude-harness/templates/.claude/harness.json
- docs/design-notes.md
- plugins/claude-harness/skills/harness-init/references/renames.tsv

## 의도

- 채우는 수용 조건: AC-16 — 부르는 단계가 없는 에이전트를 빼고, 부르던 줄이 지금 테스트를 쓰는 쪽을 가리키게 한다

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다
- `feature-builder`가 하는 일과 영어 설명은 그대로 둔다
- 「스펙에 없는 동작을 단언하지 않는다」는 옮기지 않는다. 까닭은 검증 세션이 PR 본문에 쓴다
- `renames.tsv`의 칸 사이는 탭 글자다. 파일 끝에 한 줄을 더하고 줄바꿈으로 끝낸다

### 고침 1: plugins/claude-harness/agents/test-writer.md

파일을 지운다(`git rm`).

### 고침 2: plugins/claude-harness/skills/sdd/references/implement.md

지금 글자

````text
1. 검증 세션이 step 파일의 「의도」 수용 조건마다 테스트를 하나 쓴다(`.claude/rules/testing.md`의 `test-per-criterion`).
````

새 글자

````text
1. 검증 세션이 step 파일의 「의도」 수용 조건마다 테스트를 하나 쓴다(`.claude/rules/testing.md`의 `test-per-criterion`). 이번 step의 구현을 쓰기 전에 수용 조건만 보고 쓴다. 구현을 보고 쓰면 그 구현이 통과하는 쪽으로 맞춰진다. Then에 결과가 여럿이면 결과마다 단언한다.
````

### 고침 3: plugins/claude-harness/agents/code-reviewer.md

지금 글자

````text
- 테스트 작성 → `test-writer`
````

새 글자

````text
- 테스트 작성 → 나를 부른 세션
````

### 고침 4: plugins/claude-harness/agents/feature-builder.md

지금 글자

````text
테스트 작성은 `test-writer`,
````

새 글자

````text
테스트 작성은 나를 부른 세션,
````

### 고침 5: plugins/claude-harness/agents/root-cause-debugger.md

지금 글자

````text
(작성은 `test-writer`)
````

새 글자

````text
(작성은 나를 부른 세션)
````

### 고침 6: plugins/claude-harness/agents/root-cause-debugger.md

지금 글자

````text
작성은 `test-writer`가 한다
````

새 글자

````text
작성은 나를 부른 세션이 한다
````

### 고침 7: plugins/claude-harness/agents/root-cause-debugger.md

지금 글자

````text
- 재현 실패 테스트·재발 방지 테스트 작성 → `test-writer`
````

새 글자

````text
- 재현 실패 테스트·재발 방지 테스트 작성 → 나를 부른 세션
````

### 고침 8: plugins/claude-harness/skills/harness-init/SKILL.md

지금 글자

````text
검증 세션과 `test-writer`가 중첩
````

새 글자

````text
테스트를 쓰는 세션이 중첩
````

### 고침 9: plugins/claude-harness/skills/sdd/references/design.md

지금 글자

````text
검증 세션과 `test-writer`가 테스트 케이스를
````

새 글자

````text
검증 세션이 테스트 케이스를
````

### 고침 10: plugins/claude-harness/templates/.claude/harness.json

지금 글자

````text
검증 세션·test-writer 는
````

새 글자

````text
테스트를 쓰는 세션은
````

### 고침 11: docs/design-notes.md

지금 글자

````text
- `test-writer`(구현 파일을 열지 않고 실패 테스트)·`feature-builder`(테스트 파일을 고치지 않고 통과)는
````

새 글자

````text
- `feature-builder`(테스트 파일을 고치지 않고 통과)는
````

### 고침 12: docs/design-notes.md

지금 글자

````text
(`test-writer`·`code-reviewer`
````

새 글자

````text
(`code-reviewer`
````

### 고침 13: plugins/claude-harness/skills/harness-init/references/renames.tsv

파일 끝에 더할 줄

````text
test-writer	행 삭제(테스트는 부른 세션이 구현을 쓰기 전에 쓴다. `sdd` 「② IMPLEMENT」 1번)	2026-12-27 뺌
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -n 'test-writer' -- plugins docs ':!docs/plans'`가 `renames.tsv`의 한 줄만 낸다
- `python3 -m json.tool plugins/claude-harness/templates/.claude/harness.json`이 종료 0
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 다른 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**`)은 고치지 않는다. `plugins/claude-harness/templates/CLAUDE.md.tmpl`도 고치지 않는다
