# Step 2: bump-version

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/read-first-2027-01-01/PRD.md: 「무엇을」 · 「상황별 동작」 · 「수용 조건」
- docs/plans/read-first-2027-01-01/ARCHITECTURE.md: 「불변 규칙」 · 「코드 지도」
- .claude/rules/non-obvious-patterns.md: local-docs-old-path-in-plugin, local-docs-report-frame-same-pr, local-git-no-private-lines. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: 없음. 지시문이 정한 판 번호를 올린다
- `tdd: false`. 까닭: 값만 바꾼다(ADR-072)

## 작업

- 판 번호 `1.34.1`을 `1.35.0`으로 바꾼다. 다른 번호를 쓰지 않는다
  - `plugins/claude-harness/.claude-plugin/plugin.json`의 `version`
  - `.claude-plugin/marketplace.json`의 플러그인 판 번호
  - `.claude/harness.json`의 `harness.version`
- 커밋은 step 1과 따로 한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat HEAD~1`이 위 세 파일을 한 줄씩만 낸다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 검사 · 스크립트 · 훅의 코드를 고치지 않는다. 고쳐야 할 것 같으면 멈추고 알린다.
- 적힌 새 글자를 다듬지 않는다. 이상하면 멈추고 알린다.
