# Step 8: version-0-141-0

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다.

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/ops-log-2026-12-24/PRD.md: 「무엇을」 · 「제약」 · 「수용 조건」의 AC-8 (제목을 grep으로 찾아 그 칸만 연다)

## 의도

- 채우는 수용 조건: AC-8 — 버전 파일 셋이 모두 0.141.0이다

## 작업

파일 셋에서 버전 글자 `0.140.0`을 `0.141.0`으로 바꾼다. 줄마다 그 글자만 바꾼다.

- `plugins/claude-harness/.claude-plugin/plugin.json`의 `"version"`
- `.claude-plugin/marketplace.json`에서 이름이 `claude-harness`인 플러그인의 `"version"`(맨 위 `metadata`의 `"version": "0.1.0"`은 바꾸지 않는다)
- `.claude/harness.json`의 `harness.version`. 이 파일의 다른 줄(`review` · `verify` 등)은 건드리지 않는다

릴리스(태그 · 배포)는 하지 않는다. 지휘가 한다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -rn '0\.140\.0' plugins/claude-harness/.claude-plugin/plugin.json .claude-plugin/marketplace.json .claude/harness.json | wc -l`이 0이다
- `grep -c '"version": "0.141.0"' plugins/claude-harness/.claude-plugin/plugin.json .claude-plugin/marketplace.json .claude/harness.json`이 파일마다 1이다
- `git diff --numstat`이 세 파일 모두 `1	1`이다

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 설치본과 깔린 훅은 고치지 않는다.
- `scripts/release.sh`를 돌리지 않는다. 태그를 만들거나 push하지 않는다.
