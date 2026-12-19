# Step 3: ask-list-and-brief

## 읽어야 할 파일

- CLAUDE.md · docs/ask-2026-12-19/{PRD,ARCHITECTURE,ADR}.md
- dotfiles/claude/settings.json · plugins/claude-harness/templates/.claude/references/track-brief.md

## 의도

- 채우는 수용 조건: AC-6 — 거절당한 트랙이 지휘에 보내게 한다

## 작업

- `dotfiles/claude/settings.json`의 `permissions.ask`에서 `Bash(rm -rf:*)` · `Bash(rm -fr:*)` 두 줄만 뺀다
- 트랙 지시문 틀 「진행 방식」에 한 줄을 더한다. 담을 뜻: 훅이나 권한 설정에 거절당하면 같은 일을 다른 명령으로 돌려 하지 않는다. 거절문에 고쳐 쓸 꼴이 있으면 그 꼴로 한 번 다시 부른다. 아니면 무엇을 왜 하려 했는지 지휘에 보내고, 그 일에 기대지 않는 일을 계속한다
- 버전 파일은 고치지 않는다(검증 세션이 한다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 · `git diff --numstat`에서 settings.json은 더함 0 · 뺌 2
- `tdd: false` 사유: 글과 설정만 바뀐다(ADR-072)

## 검증 절차

1. 검증 세션이 diff를 읽고 결과를 `phases/ask/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 금지. `~/.claude` 아래의 실제 설정을 고치지 않는다
- 쌓기만 하는 기록(`docs/`의 지난 설계 · 회고 · 다른 `phases/`)을 고치지 않는다
