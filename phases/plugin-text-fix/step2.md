# Step 2: conductor-text

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-text-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1
- docs/plans/plugin-text-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-3 · R-5 · 「코드 지도」

## 의도

- 채우는 수용 조건: AC-1의 후보 11 · 12 · 22 · 23. 지휘 글이 짝이 되는 글과 같은 일을 시킨다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

줄 전체를 바꾸지 않는다. 그 줄에서 「지금」 글자만 「새 글자」로 바꾼다. 줄 번호는 시작 커밋 기준이다.

### `plugins/claude-harness/skills/conductor/references/ledger.md:62`

지금:

```text
남긴 끝 기준이 나중에 잴 것이면 `add 약속 --date --title "<한 줄 제목>"`로 적는다.
```

새 글자:

```text
남긴 끝 기준이 나중에 잴 것이면 위 「나중에 잴 것이 생겼다」 줄대로 적는다.
```

### `plugins/claude-harness/skills/conductor/references/seat.md:39`

지금:

```text
트랙 이름(`<트랙>`)은 `<영역>-<주제>`이고 작업 내내 같다.
```

새 글자:

```text
트랙 이름(`<트랙>`)은 `<영역>-<주제>`이고 작업 내내 같다. 예외는 `ledger.md` 「떠 있는 세션의 이름이 끝난 트랙과 같을 때」 하나다.
```

### `plugins/claude-harness/skills/conductor/references/dispatch.md:137`

지금:

```text
`<트랙>`은 `<영역>-<주제>`이고 작업 내내 같다(정본은 `seat.md` 「세션 종류」).
```

새 글자:

```text
`<트랙>`의 정본은 `seat.md` 「세션 종류」다.
```

### `plugins/claude-harness/skills/conductor/references/why.md:14`

지금:

```text
기록은 한 건 = 파일 하나(`sdd` ④-1).
```

새 글자:

```text
기록은 한 건 = 파일 하나(§5).
```

### `plugins/claude-harness/skills/conductor/references/doorbell.md:43`

지금:

```text
지휘 · 작업 세션 모두 `auto`로 맞춘다(§5 `--permission-mode auto`).
```

새 글자:

```text
지휘 세션과 작업 세션을 같은 권한 모드로 맞춘다.
```


## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 검증 세션이 판정한다). 타입 검사와 빌드는 이 레포에 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트 명령과 판정 스크립트를 돌리지 않는다
2. 바뀐 줄이 「작업」의 글자와 같은지 `git diff`로 본다
3. 결과는 검증 세션이 `phases/plugin-text-fix/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 읽기만 한다
- 「작업」에 없는 줄은 고치지 않는다. 어긋난 줄을 더 찾으면 고치지 말고 끝 메시지에 적는다
