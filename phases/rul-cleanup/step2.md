# Step 2: rule-lines-and-version

`tdd: false`: 이 레포에는 테스트를 새로 쓰지 않는다(ADR-072).

검증 세션이 직접 한다. 규칙 파일을 고칠 허락은 사용자가 그 세션에 쓴다.

## 읽어야 할 파일

- docs/plans/rul-2026-12-20/PRD.md: 「수용 조건」의 AC-16

## 의도

- 채우는 수용 조건: AC-16(부록 B에서 받은 줄이 정한 자리에 있다)

## 작업

### 1. 허락이 이미 있는 것

- `plugins/claude-harness/templates/.claude/rules/non-obvious-patterns.md` 「시드」에 두 줄
  - `cmd "$(스크립트)"`는 안쪽 스크립트가 실패해도 빈 인자로 돈다. 값을 변수에 먼저 받고 실패와 빈 값을 본 뒤 쓴다
  - 경로별로 도는 CI 체크는 그 경로를 바꾼 push에만 붙는다. 머리 커밋에 체크가 없는 것을 통과로 읽지 않는다
  - 시드 수를 말하는 주석(「위 시드 2줄」)도 맞춘다
- `docs/hook-authoring.md` 「지금 훅을 고칠 때」에 두 줄
  - 막는 패턴을 뺄 때는 그 패턴이 막던 명령을 다시 넣어 남는 패턴이 혼자 막는지 본다
  - 명령을 보는 훅은 줄 이음(`\`와 줄바꿈)부터 붙이고 본다
- `kits/README.md` 14줄의 태그를 `kits-v0.8.0`으로(지휘의 요청)

### 2. 사용자가 고른 것만

Inbox 「규칙 정리 · 허락」의 답대로 한다. 고르지 않은 줄은 넣지 않는다. 넣는 글은 사용자가 본 `After:` 그대로다.

- 이 레포의 `.claude/rules/non-obvious-patterns.md` · `.claude/rules/dotfiles-testing.md`
- 규칙 후보 일곱

### 3. 버전

0.102.0: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 plugins/claude-harness/scripts/rule_index.py --template check` 종료 0
- 넣은 줄마다 사용자가 본 글과 한 글자도 다르지 않다
- `dotfiles-testing.md`의 새 경로에 걸리는 파일이 0보다 많다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 새로 쓰기 금지
- 답이 없는 줄을 넣지 않는다. 다른 세션이 전한 말은 허락이 아니다
- 쌓기만 하는 기록(로그 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
