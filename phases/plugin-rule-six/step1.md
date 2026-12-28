# Step 1: drop-retro-asset-field

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-rule-six-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-2 · AC-3
- docs/plans/plugin-rule-six-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-3 · R-4 · 「코드 지도」
- plugins/claude-harness/skills/sdd/references/reflect.md: 통째로
- plugins/claude-harness/skills/sdd/references/ship.md: 「마무리 멈춤」 · 「올릴 것」

## 의도

- 채우는 수용 조건: AC-2 · AC-3. 쓰지 않는 칸을 빼도 회고와 마무리가 끊기지 않게 한다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

- 이 step의 글자는 승인된 설계서에 있다
- `지금` 글자를 `새 글자`로 바꾼다. 그 줄의 나머지 글자는 그대로 둔다. `지금` 글자는 그 파일에 정확히 한 번 있다. 한 번이 아니면 고치지 않고 검증 세션에 알린다
- 글자를 다듬지 않는다. 틀렸다고 보면 고치지 않고 검증 세션에 알린다
- 「종착지에 놓은 것」은 `reflect.md` 「2. 하네스 되돌림 ≥1」의 「종류별 종착지」 목록 가운데 한 줄대로 실제로 한 것이다
- 찾은 글자: `남긴 자산`. 고칠 곳은 일곱 줄이다(`reflect.md` 다섯 · `ship.md` 둘). `retro` 재료를 말하는 줄 하나를 더 고친다. `dotfiles/docs/retro/`의 한 줄은 지난 기록이라 두었다
- `하던 확인: 막힌 지점이 있으면 무엇을 남길지 정한다 → 「2. 하네스 되돌림 ≥1」의 첫 줄`
- `하던 확인: 회고를 끝내도 되는지 가른다 → 출구 조건 ②`
- `하던 확인: 승인받지 못한 뒤 남긴 것을 맞춘다 → ship.md 「마무리 멈춤」`

### 1. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금:

```text
 승인을 기다리는 규칙 후보도 「남긴 자산」으로 센다.
```

새 글자:

(지운다. 앞에 붙은 빈칸도 같이 지운다. 목록 줄이면 줄째 지운다)

### 2. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금:

```text
- 남긴 자산: <파일·훅·스킬·규칙 경로> — 막힌 지점이 있으면 비울 수 없다
```

새 글자:

(지운다. 앞에 붙은 빈칸도 같이 지운다. 목록 줄이면 줄째 지운다)

### 3. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금:

```text
회고의 「남긴 자산」을 실제로 놓는다. 먼저
```

새 글자:

```text
막힌 지점과 흘린 것에서 무엇을 남길지 정해 실제로 놓는다. 먼저
```

### 4. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금:

```text
 「불발」로 센 줄도 「남긴 자산」이다.
```

새 글자:

(지운다. 앞에 붙은 빈칸도 같이 지운다. 목록 줄이면 줄째 지운다)

### 5. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금:

```text
② 막힌 지점이 있으면 남긴 자산이 1개 이상이다(없으면 "안 남긴 이유" 한 줄이 있어야 통과)
```

새 글자:

```text
② 막힌 지점이 있으면 「2. 하네스 되돌림 ≥1」의 종착지에 놓은 것이 1개 이상이다. 승인을 기다리는 규칙 후보와 장치 제안, `.claude/observations.md`에 센 줄도 든다(없으면 "안 남긴 이유" 한 줄이 있어야 통과)
```

### 6. `plugins/claude-harness/skills/sdd/references/reflect.md`

지금:

```text
회고 때는 재료(막힌 지점 · 더한 규칙 줄 · 확정된 버그 원인)만 남기고, `retro` 카드는
```

새 글자:

```text
회고 때는 재료(막힌 지점 · 확정된 버그 원인)만 남긴다. 더한 규칙 줄은 이 PR의 diff에서 읽는다. `retro` 카드는
```

### 7. `plugins/claude-harness/skills/sdd/references/ship.md`

지금:

```text
승인받지 못한 규칙은 적용하지 않고 회고의 「남긴 자산」을 고친다.
```

새 글자:

```text
승인받지 못한 규칙은 적용하지 않는다. 그래서 남긴 것이 하나도 없게 되면 「안 남긴 이유」를 적는다.
```

### 8. `plugins/claude-harness/skills/sdd/references/ship.md`

지금:

```text
초안에 남긴 자산이나 다음 후보(장치 제안 포함)가 있으면 ` · 남긴 자산 …` · ` · 다음 후보 …`로 뒤에 잇는다.
```

새 글자:

```text
초안에 다음 후보(장치 제안 포함)가 있으면 ` · 다음 후보 …`로 뒤에 잇는다.
```

## Acceptance Criteria

- `git grep -c "남긴 자산" -- plugins docs .claude scripts evals ":!docs/plans"`: 출력 0줄(시작 커밋에서는 `reflect.md` 5 · `ship.md` 2)
- `git diff --numstat <시작 커밋>`: `reflect.md` 5줄 더함 · 6줄 뺌, `ship.md` 2 · 2. 다른 파일은 없다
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
