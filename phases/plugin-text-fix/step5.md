# Step 5: rule-files

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-text-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-9
- docs/plans/plugin-text-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-5 · 「코드 지도」

## 의도

- 채우는 수용 조건: AC-1의 후보 1 · 2 · 3 · 4 · 7 · 20 · 27(`CLAUDE.md`) · 28, AC-9. 규칙 파일은 사용자가 허락한 줄만 바뀐다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

- 시작 조건: 검증 세션의 넘김 메시지에 사용자의 허락이 적혀 있다. 없으면 시작하지 않는다

줄 전체를 바꾸지 않는다. 그 줄에서 「지금」 글자만 「새 글자」로 바꾼다. 줄 번호는 시작 커밋 기준이다.

### `plugins/claude-harness/templates/stacks/ops/ledger/operations.md:87`

지금:

```text
지킬 데이터가 없다는 줄이 `CLAUDE.md`에 없거나 운영 흔적이 있으면 추가형으로 바꾸고 두 번 배포한다
```

새 글자:

```text
지킬 데이터가 없다는 줄이 `CLAUDE.md`에 없으면 추가형으로 바꾸고 두 번 배포한다. 그 줄이 있는데 운영 흔적이 있으면 멈추고 묻는다
```

### `plugins/claude-harness/templates/stacks/be/ledger/backend-data.md:48`

지금:

```text
DB 시각의 시간대와 타입(어느 시간대로 저장하나. 타입은 규칙대로 시간대 있는 타입)
```

새 글자:

```text
DB 시각의 시간대와 칼럼 타입(어느 시간대로 저장하나. 코드의 타입은 규칙 `db-zoned-time`대로)
```

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md:56`

지금:

```text
react-vite에서 `entities/<도메인>/api/`를 고칠 때는 `hooks.md`가 저절로 실리지 않으니 먼저 열어 읽는다. 폼 스키마 파일을 고칠 때는 react-vite와 nextjs 모두 `react-components.md`를 먼저 열어 읽는다
```

새 글자:

```text
`entities/<도메인>/api/`를 고칠 때는 `hooks.md`가, 폼 스키마 파일을 고칠 때는 `react-components.md`가 저절로 실리지 않으니 먼저 열어 읽는다
```

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md:130`

지금:

```text
핵심 사용자 흐름마다 실제 백엔드로 도는 E2E 하나(목록 자리)
```

새 글자:

```text
핵심 사용자 흐름마다 E2E 하나(목록 자리. 실제 백엔드로 돌지는 `e2e.md`의 방식대로)
```

### `plugins/claude-harness/templates/stacks/fe/nextjs/rules/nextjs.md:20`

지금:

```text
무엇을 어느 방식으로 다루는지는 장부 「서버 상태 도구와 키 규칙」에 적는다
```

새 글자:

```text
무엇을 어느 방식으로 다루는지는 아래 `next-read-on-server`가 정한다
```

### `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md:17`

지금:

```text
조건은 분명한데 새 장치를 만들거나 여러 파일을 고쳐야 하면 규칙 후보로 적고 장치 이슈를 연다. 장치가 들어오면 그 줄을 지운다
```

새 글자:

```text
조건은 분명한데 새 장치를 만들거나 여러 파일을 고쳐야 하면 회고의 「다음 후보」에 장치를 적는다. 이슈는 사용자가 승인한 뒤에 연다
```

### `.claude/rules/dotfiles-non-obvious-patterns.md:21`

지금:

```text
조건은 분명한데 새 장치를 만들거나 여러 파일을 고쳐야 하면 규칙 후보로 적고 장치 이슈를 연다. 장치가 들어오면 그 줄을 지운다
```

새 글자:

```text
조건은 분명한데 새 장치를 만들거나 여러 파일을 고쳐야 하면 회고의 「다음 후보」에 장치를 적는다. 이슈는 사용자가 승인한 뒤에 연다
```

### `CLAUDE.md:28`

지금:

```text
시스템 문서와 프로젝트 용어집은 두지 않는다. 플러그인 낱말의 뜻은 `plugins/claude-harness/docs/terms.md` 한 장에만 둔다
```

새 글자:

```text
시스템 문서는 두지 않는다. 낱말의 뜻은 플러그인은 `plugins/claude-harness/docs/terms.md`, `dotfiles/`는 `dotfiles/docs/glossary.md` 한 장에만 둔다
```

### `dotfiles/CLAUDE.md:9`

지금:

```text
sync.sh가 키 모양을 보면 멈춘다(`sync.sh:192-193`)
```

새 글자:

```text
sync.sh가 키 모양을 보면 멈춘다(`sync.sh`의 `secret-scan` 표시)
```

### `dotfiles/CLAUDE.md:12`

지금:

```text
`--no-verify`는 deny가 막는다
```

새 글자:

```text
`--no-verify`는 플러그인 훅이 막는다(`plugins/claude-harness/hooks/deny-patterns.yaml`)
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
- 허락한 열 곳 말고 규칙 파일의 다른 줄이 바뀌면 멈춘다
