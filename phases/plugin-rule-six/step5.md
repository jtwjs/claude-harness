# Step 5: fix-trial-lines

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-rule-six-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-3 · AC-6
- docs/plans/plugin-rule-six-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3

## 의도

- 채우는 수용 조건: AC-1 · AC-3 · AC-6. 새 맥락에서 추측이 갈린 네 곳을 고친다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

- 허락: 사용자가 2026-12-28 Inbox에서 이 네 글자대로 고치는 것을 허락했다. 글자가 하나라도 달라지면 다시 허락받는다
- `지금` 글자를 `새 글자`로 바꾼다. 그 줄의 나머지 글자는 그대로 둔다. `지금` 글자는 그 파일에 정확히 한 번 있다. 한 번이 아니면 고치지 않고 검증 세션에 알린다

### 1. `plugins/claude-harness/skills/sdd/references/ship.md`

지금:

```text
그래서 남긴 것이 하나도 없게 되면 「안 남긴 이유」를 적는다.
```

새 글자:

```text
그래서 막힌 지점이 있는데 남긴 것이 하나도 없게 되면 「안 남긴 이유」를 적는다.
```

### 2. `plugins/claude-harness/skills/sdd/references/plan.md`

지금:

```text
새 글자를 넣은 사본을 임시 폴더에 두고 `NEW`로 준다.
```

새 글자:

```text
새 글자를 넣은 사본을 임시 폴더에 두고 `NEW`로 준다. `OLD`는 고치기 전의 지금 파일이고, `DECIDED`는 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/doc-trial.md` 「올리기 전 글 시험」의 맞대기와 같은 값이다.
```

### 3. `plugins/claude-harness/skills/sdd/references/doc-trial.md`

지금:

```text
이 한 번은 다시 부르는 횟수에 넣지 않는다.
```

새 글자:

```text
확인은 막힘마다 한 번이고, 다시 부르는 횟수에 넣지 않는다.
```

### 4. `plugins/claude-harness/skills/sdd/references/review-criteria.md`

지금:

```text
공개 레포에서 가리는 조건이 새 자리에 없는 것도 든다
```

새 글자:

```text
공개 레포에서 가리는 조건이 새 자리에도, 그 줄이 가리키는 글에도 없는 것도 든다
```

## Acceptance Criteria

- 네 `새 글자`가 정한 파일에 1번씩 있고, `git diff --numstat <시작 커밋>`은 네 파일에서 1 · 1이다
- step 2의 AC 가운데 `이 한 번은 다시 부르는 횟수에 넣지 않는다.`와 `공개 레포에서 가리는 조건이 새 자리에 없는 것도 든다`는 이 step의 새 글자로 바뀐다
- `bash scripts/syntax-check.sh`: 종료 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `bash scripts/syntax-check.sh`와 판정 스크립트를 돌리지 않는다. `git diff`와 `git grep`은 돌려도 된다
2. 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-rule-six/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 고치다 본 다른 빈칸은 채우지 않고 끝 메시지에 적는다
