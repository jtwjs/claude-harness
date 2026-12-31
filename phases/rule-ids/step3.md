# Step 3: bump-version

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-70
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「코드 지도」의 `.claude/rules/` 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: D10

## 의도

- 까는 규칙 틀이 바뀌어 설치한 쪽에 새 판이 나가야 한다. 버전은 지휘가 냈다.

## 작업

- 세 파일의 하네스 버전 값만 `1.25.0`에서 `1.26.0`으로 바꾼다: `plugins/claude-harness/.claude-plugin/plugin.json`의 `version` · `.claude-plugin/marketplace.json`의 플러그인 항목 `version`(맨 위 `metadata`의 `0.1.0`은 그대로) · `.claude/harness.json`의 `harness.version`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat`에서 세 파일이 모두 `1	1`
- `tdd: false`(사유: ADR-072. 버전 값이다)

## 검증 절차

1. 검증 세션이 위 명령을 실행한다. 구현 세션은 테스트와 판정 스크립트를 돌리지 않는다. `verify.test`(문법 검사)와 `rule_index.py`는 돌려도 된다.
2. 결과는 검증 세션이 `phases/rule-ids/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정(`scripts/hook-scenes.py` 포함) 금지.
- 규칙 줄의 문장을 고치지 않는다. 띄어쓰기 · 낱말 · 날짜도 그대로다. 고치고 싶은 문장이 보이면 고치지 않고 검증 세션에 한 줄로 알린다.
- 쌓기만 하는 기록(`docs/plans/` · `docs/adr/` · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽지 않는다. 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
