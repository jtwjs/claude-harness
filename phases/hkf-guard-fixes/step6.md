# Step 6: version-bump

`tdd: false`(사유: 버전 글자만 바꾼다. 이 레포는 테스트를 두지 않는다, ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/hkf-guard-fixes-2026-12-23/PRD.md: 「무엇을」
- docs/plans/hkf-guard-fixes-2026-12-23/ARCHITECTURE.md: 「코드 지도」의 버전 파일 셋 · 「배포와 롤백」

## 의도

- 채우는 수용 조건: 없음(배포 준비). 훅 동작이 바뀌므로 플러그인 버전을 올린다

## 작업

- 버전 파일 셋의 버전 값을 같은 값으로 올린다: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`
- 올릴 번호는 넘김 메시지에 검증 세션이 적는다. 번호를 스스로 정하지 않는다. 다른 PR이 먼저 머지돼 번호가 겹치면 검증 세션이 다음 번호를 다시 넘긴다
- 세 파일에서 버전 값 밖의 글자는 바꾸지 않는다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git diff --numstat <넘김 sha>`가 세 파일뿐이고, 파일마다 더한 줄 1 · 지운 줄 1이다
- 세 파일의 버전 값이 넘김 메시지의 번호와 같다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다.
2. 결과는 검증 세션이 `phases/hkf-guard-fixes/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 금지. 릴리스 스크립트(`scripts/release.sh`)를 돌리지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
