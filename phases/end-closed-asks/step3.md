# Step 3: docs-and-version

## 읽어야 할 파일

- dotfiles/herdr/seat/HERDR-CHECK.md: 15 · 16번의 꼴
- dotfiles/README.md: 「아래 칸의 키」 줄과 그 아래
- 버전 파일 셋: plugins/claude-harness/.claude-plugin/plugin.json · .claude-plugin/marketplace.json · .claude/harness.json

## 의도

- 새 화면을 사람이 확인하는 법과 키를 글에 남기고 버전을 올린다.

## 작업

- HERDR-CHECK.md에 끝난 것 화면 확인 항목 하나. README 키 줄에 `d`, 지휘 대기 설명에 끝난 것.
- 버전 셋을 0.135.0으로.
- tdd: false — ADR-072 · 글과 설정만 바뀐다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과 (`verify.test`)

## 검증 절차

1. `bash scripts/syntax-check.sh`를 돌린다.
2. 결과는 `phases/end-closed-asks/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 새 테스트 파일 쓰기(ADR-072) 금지.
- 쌓기만 하는 기록은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 지휘 폴더의 장부와 실수 기록에 쓰지 않는다. 화면 자료와 시험 장부는 지어낸 글만 쓴다.
