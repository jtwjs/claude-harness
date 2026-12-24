# Step 15: add-rejected-option-to-shipped-pr-template

## 읽어야 할 파일

- CLAUDE.md
- phases/pr-body/step14.md

## 의도

- 채우는 수용 조건: AC-4 — 깔아 주는 PR 틀의 「결정 기록」 주석에 버린 대안을 쓸 곳이 없다(구현 세션이 짚음). `pr-write`는 틀에 있는 절을 틀이 시킨 대로 채워서, 두면 이 틀을 깐 레포의 PR에는 step 14의 고침이 닿지 않는다

## 작업

고칠 파일은 `plugins/claude-harness/templates/.github/PULL_REQUEST_TEMPLATE.md` 하나, 47줄 주석의 첫 문장이다. 다른 글자는 고치지 않는다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 이 틀에는 「규칙」과 「후보」를 붙여 쓴 글자를 쓰지 않는다.

- 지금: `결정마다 한 줄: 고른 안 — 이유 (누가).`
- 새: `결정마다 한 줄: 고른 안 — 이유 (누가). 버린 대안이 있으면 이유 뒤에 잇는다.`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat`로 그 파일 하나, 더한 줄 1 · 지운 줄 1

## 검증 절차

1. 검증 세션이 판정하고, 안 채운 깔아 주는 틀을 가드 함수와 머지 뒤 점검 함수에 다시 넣어 본다.

## 금지사항

- 요청 범위 밖 수정 금지. 커밋 하나만 하고 push하지 않는다.
