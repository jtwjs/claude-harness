# Step 5: drop-phrase-and-version

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/conductor/references/dispatch.md

## 의도

- 글 시험에서 세 번 걸린 구절을 지우고 버전을 0.153.0으로 올린다(정함: 지휘(트랙 추천 수용) · 2026-12-25 · 범위: 아래 구절 하나. 버전도 지휘가 정했다)

## 작업

- 「지금」 글자가 파일에 정확히 1번 나오지 않으면 고치지 않고 검증 세션에 알린다
- 「까닭」은 설명이다. 파일에 옮기지 않는다

### 1. 여는 법
자리: `plugins/claude-harness/skills/conductor/references/dispatch.md` 「도는 트랙을 멈추고 다시 열기」
지금: `다시 시작: 기준 브랜치를 받고 <멈춘 자리>부터`
새로: `다시 시작: <멈춘 자리>부터`
까닭: step 중간에 기준 브랜치를 받으면 남이 머지한 테스트 파일 때문에 테스트 무변경 판정이 실패한다. 받는 때는 PR 앞의 기존 절차가 맡는다. 새 문장을 더하지 않는다.

### 2. 버전
세 파일의 `0.152.0`을 `0.153.0`으로 바꾼다: `plugins/claude-harness/.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `.claude/harness.json`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 새 글자가 1번 나온다. 세 파일에 `0.152.0`은 0줄, `0.153.0`은 1줄씩이다
- 바뀐 파일이 위 넷뿐이다. 커밋은 둘로 나눈다(글 · 버전)
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 다른 줄 다듬기 금지
