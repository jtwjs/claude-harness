# Step 11: fix-retro-pointer-in-claude-md-template

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/templates/CLAUDE.md.tmpl 의 「결정 기록」 절

## 의도

- 채우는 수용 조건: AC-16 — 깔아 주는 CLAUDE.md 틀이 회고 전체가 PR 본문에 있다고 말한다. 줄인 뒤에는 배운 것만 PR 본문에 있어, 그 레포의 세션이 막힌 지점을 PR 본문에서 찾다가 없는 줄 안다(구현 세션이 짚음)

## 작업

고칠 파일은 `plugins/claude-harness/templates/CLAUDE.md.tmpl` 하나, 30줄(「- **설계 세트**」)의 한 문장이다. 다른 글자는 고치지 않는다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

- 지금: `회고는 PR 본문에 있다.`
- 새: `회고에서 배운 것은 PR 본문에 있고, 회고 전체는 그 PR의 커밋에 있다.`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat`로 그 파일 하나, 더한 줄 1 · 지운 줄 1

## 검증 절차

1. 검증 세션이 판정하고 `phases/pr-body/index.json`에 적는다.

## 금지사항

- 요청 범위 밖 수정 금지. 커밋만 하고 push하지 않는다.
