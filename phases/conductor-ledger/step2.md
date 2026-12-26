# Step 2: shrink-report-docs

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-17
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「장부와 보고」
- plugins/claude-harness/skills/conductor/references/session-end.md
- plugins/claude-harness/docs/track-common.md
- plugins/claude-harness/skills/sdd/references/reflect.md
- plugins/claude-harness/skills/conductor/references/doorbell.md
- plugins/claude-harness/skills/sdd/references/flow.md
- plugins/claude-harness/skills/conductor/references/dispatch.md
- plugins/claude-harness/skills/conductor/references/ledger.md
- plugins/claude-harness/skills/conductor/references/decisions.md

## 의도

- 채우는 수용 조건: AC-17. 끝 보고의 「실은 사실」을 안 쓴 것과 틀린 것만 적게 하고, 그 말을 하는 글을 같이 맞춘다

## 작업

- `tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072)
- 아래 자리마다 지금 글자를 새 글자로 바꾼다. 다른 글자는 고치지 않는다. 지금 글자가 그 파일에 한 번만 있는지 먼저 본다. 아니면 멈추고 알린다

### 자리 1: `plugins/claude-harness/skills/conductor/references/session-end.md`

지운다.

```text
   - `done`을 부르기 전에, 끝 보고의 「실은 사실」을 장부에 적는다(`ledger.md` 「언제 무엇을 부르나」). 「씀」은 트랙의 말이라, 설계서 「4. 고른 안과 버린 안」의 「이유」 칸에 그 번호가 있는지 먼저 본다. 「맥락」과 「9. 열린 질문」에 있는 번호는 쓰임으로 세지 않는다. 세트를 지운 PR이면 보고의 「설계 세트」 줄에 적힌 sha에서 읽는다. 거기 없거나 설계서를 못 읽으면, 보고의 「실은 사실」 아래에 그 번호를 어느 결정에 썼는지 적은 줄을 본다. 둘 다 없을 때만 그 번호를 「모름」으로 적는다. 설계서가 없는 작은 일은 대조할 곳이 없으니 트랙의 말을 그대로 적는다
```

### 자리 2: `plugins/claude-harness/skills/conductor/references/session-end.md`

지운다.

```text
   - 보고에 「실은 사실」이 없으면 적지 않고 이어 간다. 트랙을 멈추거나 다시 묻지 않는다. 셀 때 「모름」이 된다
```

### 자리 3: `plugins/claude-harness/skills/conductor/references/session-end.md`

지금

```text
   - 「틀림」이면 「올릴 것」의
```

바꾼 뒤

```text
   - 끝 보고의 「실은 사실」에 「틀림」이 있으면 「올릴 것」의
```

### 자리 4: `plugins/claude-harness/skills/conductor/references/session-end.md`

지금

```text
   - 공개 레포의 작업이면 `done`을 부르기 전에 가린 보안 지적의 원문을 옮긴다. 이 작업의 PR마다 따로 한다. 원문 파일은 그 레포의 git 공용 폴더(`git -C <작업 폴더> rev-parse --git-common-dir`) 아래 `claude-harness/hidden-findings/<그 PR의 브랜치 이름의 / 를 - 로 바꾼 것>.md`다(쓰는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」). 회차 기록은 그 PR에서 `phases/`를 지운 커밋의 바로 앞 커밋에서 읽는다. 작업 폴더의 지금 브랜치가 다음 작업일 수 있으니 PR의 머리에서 찾는다: `git -C <작업 폴더> fetch -q origin refs/pull/<N>/head` 뒤 `git -C <작업 폴더> log --diff-filter=D --format=%H --name-only -1 origin/<기준 브랜치>..FETCH_HEAD -- 'phases/*/index.json'`이 지운 커밋과 지운 파일의 경로를 내고, `git -C <작업 폴더> show <그 커밋>^:<그 경로>`로 연다. `reviews`의 모든 회차에서 `text`가 `보안 지적 `으로 시작하고 `fixed`가 `true`가 아닌 줄을 모은다. 번호는 `text`에서 `보안 지적 `을 뗀 글자다. 원문 파일에 회차 기록의 어느 줄에도 없는 번호의 묶음이 있으면 그 번호도 모은다. `phases/`를 지운 뒤의 리뷰에서 가린 지적이다. 번호마다 원문 파일에서 같은 번호의 마지막 묶음을 지휘 자리 아래의 공개되지 않는 파일에 베껴 적는다. 원문 파일은 고치거나 지우지 않는다. 어느 파일인지는 지휘 자리 문서가 정하고, 없으면 지휘가 정한다. 레포 글 · 이슈 · PR에는 원문과 그 경로를 적지 않는다. 베낀 뒤 모은 번호와 베낀 번호를 맞춰 본다. 묶음이 없는 번호가 있거나 회차 기록을 못 읽으면, 있는 묶음은 베끼고 `done`은 그대로 부르되 3에서 그 작업의 작업 폴더와 브랜치를 지우지 않고 빈 번호를 사용자에게 알린다. 지운 커밋이 안 나오고 원문 파일도 없으면 넘어간다. 지휘 자리가 없거나 공개 레포 안이면 베끼지 않고 원문 파일을 그대로 둔다
```

바꾼 뒤

````text
   - 공개 레포의 작업이면 `done`을 부르기 전에 가린 보안 지적의 원문을 PR마다 옮긴다. 레포 글 · 이슈 · PR에는 원문과 그 경로를 적지 않는다. 지휘 자리가 없거나 공개 레포 안이면 옮기지 않고 원문 파일을 그대로 둔다
     1. 원문 파일은 `~/.local/share/claude-harness/hidden-findings/<레포>/<그 PR의 브랜치 이름의 / 를 - 로 바꾼 것>.md`다. 고치거나 지우지 않는다. `<레포>`를 구하는 명령과 쓰는 법은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/review.md` 「회차 기록」에 있고, 명령은 작업 폴더에서 돌린다
     2. 회차 기록을 연다. 작업 폴더는 다음 작업일 수 있으니 PR의 머리에서, `phases/`를 지운 커밋의 바로 앞 커밋을 찾는다. 지운 커밋이 안 나오고 원문 파일도 없으면 넘어간다

        ```bash
        git -C <작업 폴더> fetch -q origin refs/pull/<N>/head
        git -C <작업 폴더> log --diff-filter=D --format=%H --name-only -1 origin/<기준 브랜치>..FETCH_HEAD -- 'phases/*/index.json'   # 지운 커밋과 파일 경로
        git -C <작업 폴더> show <그 커밋>^:<그 경로>
        ```

     3. 번호를 모은다. `reviews`의 모든 회차에서 `text`가 `보안 지적 `으로 시작하고 `fixed`가 `true`가 아닌 줄의, `보안 지적 `을 뗀 글자다. 회차 기록의 어느 줄에도 없는 번호가 원문 파일에 있으면 그것도 모은다. `phases/`를 지운 뒤의 리뷰에서 가린 지적이다
     4. 번호마다 원문 파일의 마지막 묶음을 지휘 자리 아래의 공개되지 않는 파일에 베낀다. 어느 파일인지는 지휘 자리 문서가 정하고, 없으면 지휘가 정한다
     5. 모은 번호와 베낀 번호를 맞춰 본다. 묶음이 없는 번호가 있거나 회차 기록을 못 읽으면, `done`은 그대로 부르되 바깥 목록의 「세션을 닫고, phase 워크트리와 임시 워크트리를 지운다」에서 그 작업의 작업 폴더와 브랜치를 지우지 않고 빈 번호를 사용자에게 알린다
````

### 자리 5: `plugins/claude-harness/docs/track-common.md`

지금

```text
- **실은 사실** — 끝 보고에만 싣는다. 「개인 기록 관련 사실」의 번호마다 한 낱말을 한 줄로 적는다: `실은 사실: 1 씀 · 2 안 씀 · 3 틀림`. 레포와 PR에는 쓰지 않는다
  - 씀: 설계나 구현의 결정이 그 사실에 기댔다. 안 씀: 기댄 결정이 없다. 틀림: 사실이 실제와 달랐다. 썼는데 사실이 틀렸으면 틀림으로 적는다
  - 설계서 「4. 고른 안과 버린 안」의 「이유」 칸에 번호가 없는 「씀」은, 그 줄 아래에 어느 결정에 썼는지 번호마다 한 줄로 적는다: `1: <결정 한 줄>`
  - 틀림이면 무엇이 왜 틀렸는지와 근거를 아래 「올릴 것」의 「반대 근거」에 적는다
  - 실은 사실이 없으면 `실은 사실: 없음`이다. PR이 여럿이면 마지막 보고의 줄을 쓴다. 그 줄은 작업 전체의 쓰임이다
```

바꾼 뒤

```text
- **실은 사실** — 끝 보고에만 싣는다. 「개인 기록 관련 사실」 가운데 안 쓴 것과 틀린 것만 번호와 까닭으로 적는다: `실은 사실: 2 안 씀(<까닭>) · 3 틀림(<까닭>)`. 모두 썼으면 `모두 씀`, 실은 사실이 없었으면 `없음`이다. 레포와 PR에는 쓰지 않는다
  - 안 씀: 기댄 결정이 없다. 틀림: 사실이 실제와 달랐다. 썼는데 틀렸으면 틀림이다. 틀림의 근거는 아래 「올릴 것」의 「반대 근거」에 적는다
```

### 자리 6: `plugins/claude-harness/skills/sdd/references/reflect.md`

지금

```text
번호마다 결과와 한 번 견줘 씀 · 안 씀 · 틀림 가운데 하나로 정한다. 뜻과 꼴은 지시문 「끝나면 지휘에 보고」의 「실은 사실」에 있다.
```

바꾼 뒤

```text
결과와 한 번 견줘 안 쓴 것과 틀린 것을 고른다. 뜻과 꼴은 `${CLAUDE_PLUGIN_ROOT}/docs/track-common.md` 「끝나면 지휘에 보고」의 「실은 사실」에 있다.
```

### 자리 7: `plugins/claude-harness/skills/conductor/references/doorbell.md`

지운다.

```text
 실은 사실은 지휘가 장부에 적는다(§7).
```

### 자리 8: `plugins/claude-harness/skills/sdd/references/flow.md`

지금

```text
실은 사실의 쓰임(씀 · 안 씀 · 틀림)
```

바꾼 뒤

```text
실은 사실 가운데 안 쓴 것과 틀린 것
```

### 자리 9: `plugins/claude-harness/skills/sdd/references/flow.md`

지금

```text
지휘(설계서 결정과 대조해 장부에 적는다)
```

바꾼 뒤

```text
지휘(틀린 것은 대기 줄에 적는다)
```

### 자리 10: `plugins/claude-harness/skills/conductor/references/dispatch.md`

지금

```text
번호가 없으면 끝 보고에서 쓰임을 셀 수 없다.
```

바꾼 뒤

```text
번호가 없으면 끝 보고에서 어느 사실인지 가리킬 수 없다.
```

### 자리 11: `plugins/claude-harness/skills/conductor/references/ledger.md`

지금

```text
| PR 없이 지휘가 결정했다 |
```

바꾼 뒤

```text
| PR 없이 지휘가 결정했고, 그 결정이 나중에 뒤집힐 수 있다 |
```

### 자리 12: `plugins/claude-harness/skills/conductor/references/decisions.md`

지금

```text
| PR 없이 지휘가 정한 것 |
```

바꾼 뒤

```text
| PR 없이 지휘가 정한 것 가운데 나중에 뒤집힐 수 있는 것 |
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 바꾼 뒤 글자가 자리마다 그대로 있고, 지금 글자는 남지 않는다
- `git diff --name-only`에 위 파일만 나온다

## 검증 절차

1. 검증 세션이 새 글자를 견주고 위 명령을 돌린다
2. 결과를 `phases/conductor-ledger/index.json`에 적는다(구현 세션은 적지 않는다)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/`)은 고치지 않는다
- 장부 명령을 돌리지 않는다. 글만 고친다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서는 예외다
