# Step 1: add-expected-smells

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「수용 조건」의 AC-15 · AC-16
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「냄새」
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ADR.md: 냄새 목록을 싣는 때
- plugins/claude-harness/skills/sdd/references/plan.md
- plugins/claude-harness/skills/sdd/references/implement.md

## 의도

- 채우는 수용 조건: AC-15 · AC-16. 코드 구조는 계획할 때 정해지는데 계획에 냄새를 적는 자리가 없다. 새 코드 파일을 처음 쓸 때는 목록이 저절로 안 실린다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

### 자리 1: `plugins/claude-harness/skills/sdd/references/plan.md` 「1. 가드레일 로드」

`rule_index.py`를 말하는 항목(「- `.claude/rules/`에 id(`**[id]**`)가 붙은 규칙이 있을 때만:」으로 시작) 바로 뒤에 한 줄을 더한다.

```text
- `.claude/rules/code-smells.md`(냄새 목록)가 있고 소스 코드 파일을 만들거나 고치는 step이 있을 때만(글 · 설정 · 테스트만 고치는 step은 뺀다): 목록을 통째로 읽고, 그 step에 「예상 냄새」 줄을 쓴다(§4의 틀). 냄새는 구조를 정할 때 생기는데, 목록은 코드 파일을 열어야 저절로 실린다
```

### 자리 2: 같은 파일, step 파일 틀의 `## 읽어야 할 파일`

「- <규칙 파일>: <id, …>(걸리는 규칙이 있을 때만. …」 줄 바로 뒤에 한 줄을 더한다.

```text
- .claude/rules/code-smells.md(「작업」에 예상 냄새 줄이 있을 때만. 아니면 이 줄을 지운다). 첫 파일을 쓰기 전에 읽는다
```

### 자리 3: 같은 파일, step 파일 틀의 `## 작업`

「- (장부가 걸릴 때만) 멈춤: …」 줄 바로 뒤에 한 줄을 더한다.

```text
- (소스 코드 파일을 만들거나 고치고 레포에 냄새 목록이 있을 때만) 예상 냄새: `<냄새 id>: <피할 방법 한 줄>`. 이 step의 코드에서 생길 만한 것만 적는다. 걱정되는 것이 없으면 `없음: <까닭>`이다
```

### 자리 4: `plugins/claude-harness/skills/sdd/references/implement.md` 「② IMPLEMENT」 4번

지금

```text
step 「읽어야 할 파일」에 장부 묶음이 있으면 첫 파일을 쓰기 전에 읽는다. 새 파일은 쓴 뒤에야 장부가 자동으로 실린다.
```

바꾼 뒤

```text
step 「읽어야 할 파일」에 장부 묶음이나 냄새 목록이 있으면 첫 파일을 쓰기 전에 읽는다. 새 파일은 쓴 뒤에야 둘이 자동으로 실린다. 냄새 목록은 대화가 압축됐으면 다음 파일을 쓰기 전에 다시 읽고, step의 「예상 냄새」에 적힌 것이 생기지 않게 쓴다.
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 네 자리의 새 글자가 그대로 있다
- `git diff --numstat`에서 `plan.md`는 3줄 더함 · 0줄 지움, `implement.md`는 1줄 더함 · 1줄 지움

## 검증 절차

1. 검증 세션이 새 글자를 견준다
2. 결과를 `phases/expected-smells/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- 훅 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
