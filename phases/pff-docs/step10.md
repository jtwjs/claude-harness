# Step 10: claude-md-shell-notice-fix

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- plugins/claude-harness/docs/principles/write-for-agents.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-five-fix-2026-12-27/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13
- plugins/claude-harness/templates/CLAUDE.md.tmpl

## 의도

- 채우는 수용 조건: AC-13. step 4가 넣은 글의 「셸로 읽고 쓰면」이 Claude Code 공식 문서와 달라 고친다

## 작업

- 아래 고침을 글자 그대로 한다. 「지금 글자」는 그 파일에 한 번만 나온다. 앞뒤의 다른 글자는 바꾸지 않는다. 지금 글자가 없거나 두 번 나오면 고치지 않고 알린다
- 글이 다른 글과 부딪히거나 뜻이 두 갈래로 읽히면 고치지 않고 까닭을 보낸다
- 이 파일은 규칙 파일이다. 사용자가 아래 글자를 허락한 뒤에만 넘긴다

### 고침 1: plugins/claude-harness/templates/CLAUDE.md.tmpl

지금 글자

````text
거기 걸리는 파일을 읽기 · 편집 도구로 만질 때 들어온다. 셸로 읽고 쓰면 저절로 실리지 않는다. 코드를
````

새 글자

````text
거기 걸리는 파일을 읽기 · 편집 도구로 만질 때 들어온다. 셸로 고치면 실리지 않는다. 셸로 읽으면 파이프 없이 파일 하나만 볼 때 실린다(예: `cat <파일>`). 코드를
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat -- plugins/claude-harness/templates/CLAUDE.md.tmpl`가 1줄 더함 · 1줄 지움
- 테스트를 쓰지 않는다. `tdd: false`(사유: ADR-072(플러그인에 테스트를 두지 않는다))

## 검증 절차

1. 검증 세션이 위 명령을 돌리고, 바뀐 글자가 「새 글자」와 같은지 견준다. 구현 세션도 위 명령을 돌려도 된다
2. 결과는 검증 세션이 `phases/pff-docs/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `docs/absorb-log.md`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다
- 다른 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `templates/.claude/rules/**`)은 고치지 않는다
