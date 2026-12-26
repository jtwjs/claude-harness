# Step 3: clarify-smell-lines

step 2와 순서가 상관없다. 글 시험에서 나온 흐린 줄 둘을 고친다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/plan.md
- plugins/claude-harness/skills/sdd/references/implement.md

## 의도

- 채우는 수용 조건: AC-15 · AC-16. 파일을 하나만 만드는 step에서는 「다음 파일을 쓰기 전」이 오지 않아, 압축 뒤에 목록을 다시 읽을 때가 없었다. 예상 냄새가 여럿일 때의 꼴도 없었다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

### 자리 1: `plugins/claude-harness/skills/sdd/references/implement.md` 「② IMPLEMENT」 4번

지금

```text
냄새 목록은 대화가 압축됐으면 다음 파일을 쓰기 전에 다시 읽고, step의 「예상 냄새」에 적힌 것이 생기지 않게 쓴다.
```

바꾼 뒤

```text
step의 「예상 냄새」에 적힌 것이 생기지 않게 쓴다. 대화가 압축됐으면 코드를 더 쓰거나 고치기 전에 step 파일과 거기 적힌 냄새 목록을 다시 읽는다.
```

### 자리 2: `plugins/claude-harness/skills/sdd/references/plan.md` step 파일 틀의 「예상 냄새」 줄

지금

```text
이 step의 코드에서 생길 만한 것만 적는다. 걱정되는 것이 없으면
```

바꾼 뒤

```text
이 step의 코드에서 생길 만한 것만 적고, 여럿이면 한 줄에 하나씩 적는다. 걱정되는 것이 없으면
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 두 자리의 새 글자가 그대로 있고, 옛 글자는 0곳이다
- `git diff --numstat`에서 두 파일 모두 1줄 더함 · 1줄 지움

## 검증 절차

1. 검증 세션이 새 글자를 견주고 `implement.md`의 글 시험을 한 번 다시 돌린다
2. 결과를 `phases/expected-smells/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- 훅 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
