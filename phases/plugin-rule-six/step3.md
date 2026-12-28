# Step 3: align-rule-templates

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-rule-six-2026-12-28/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4 · AC-5 · AC-6
- docs/plans/plugin-rule-six-2026-12-28/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · 「코드 지도」
- plugins/claude-harness/skills/harness-gaps/SKILL.md: 2절 · 8절의 첫 문단

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6. 규칙 줄의 꼴과 후보를 세는지를 두 글이 같게 말한다
- `tdd: false` 사유: ADR-072(이 레포에 새 테스트를 쓰지 않는다)

## 작업

- 허락: 사용자가 2026-12-28 Inbox에서 이 글자대로 바꾸는 것을 허락했다. 글자가 하나라도 달라지면 다시 허락받는다
- `지금` 글자를 `새 글자`로 바꾼다. 그 줄의 나머지 글자는 그대로 둔다. `지금` 글자는 그 파일에 정확히 한 번 있다. 한 번이 아니면 고치지 않고 검증 세션에 알린다
- 글자를 다듬지 않는다. 틀렸다고 보면 고치지 않고 검증 세션에 알린다
- 「함정 파일」은 이름이 `non-obvious-patterns.md`로 끝나는 규칙 파일이다
- 찾은 글자: `되풀이되면 \`harness-gaps\`가 센다`(두 파일). 두 곳을 같이 고친다

### 1. `plugins/claude-harness/templates/.claude/rules/rule-writing.md`

지금:

```text
지켰을 때의 일로 읽힐 수 있으면 「안 그러면」을 붙인다.
```

새 글자:

```text
지켰을 때의 일로 읽힐 수 있으면 「안 그러면」을 붙인다. 함정 파일(`non-obvious-patterns.md`)의 줄은 id 대신 그 파일 「형식」의 `[영역]` 꼴로 쓴다.
```

### 2. `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md`

지금:

```text
규칙 후보로 적고, 되풀이되면 `harness-gaps`가 센다.
```

새 글자:

```text
규칙 후보로 적는다. 후보는 세지 않는다. 같은 일이 되풀이되면 `harness-gaps`가 그 일을 센다.
```

### 3. `.claude/rules/dotfiles-non-obvious-patterns.md`

지금:

```text
규칙 후보로 적고, 되풀이되면 `harness-gaps`가 센다.
```

새 글자:

```text
규칙 후보로 적는다. 후보는 세지 않는다. 같은 일이 되풀이되면 `harness-gaps`가 그 일을 센다.
```

## Acceptance Criteria

- `git grep -cF "되풀이되면 \`harness-gaps\`가 센다" -- plugins .claude`: 출력 0줄
- `git grep -cF "후보는 세지 않는다." -- plugins .claude`: 두 파일에서 1씩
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
