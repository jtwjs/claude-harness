# Step 13: fix-exception-lines-left

## 읽어야 할 파일

- CLAUDE.md
- phases/pr-body/step12.md

## 의도

- 채우는 수용 조건: AC-16 — step 12가 메운 예외가 빠진 줄이 둘 남았다(구현 세션이 짚음). 마무리 글의 한 줄만 따르면 「감사 못 함」 같은 줄이 다시 빠지고, 회고 절차 글의 새 문장은 원문 줄을 두지 않는 PR에서 막힌 지점까지 빼게 읽힌다

## 작업

고칠 파일은 둘이다. 적힌 글자만 바꾼다. tdd: false — 사유: 이 레포에는 테스트가 없다(하네스 레포 ADR-072).

### 1. `plugins/claude-harness/skills/sdd/references/ship.md`

22줄의 한 문장.

- 지금: `PR 본문 「회고」에는 배운 것 · 규칙 후보 줄 · `REFLECT 건너뜀` 줄을 쓴다.`
- 새: `PR 본문 「회고」에는 배운 것 · 규칙 후보 줄 · `REFLECT 건너뜀` 줄과, 회고 절차 글이 회고에 적으라고 한 줄을 쓴다.`

### 2. `plugins/claude-harness/skills/sdd/references/reflect.md` (규칙 글)

11줄의 한 문장.

- 지금: `막힌 지점 · 원인 축 · 남긴 자산 · 다음 후보는 옮기지 않는다.`
- 새: `원문 줄을 두는 PR이면 막힌 지점 · 원인 축 · 남긴 자산 · 다음 후보는 옮기지 않는다. 원문 줄을 두지 않는 PR은 막힌 지점도 한 줄씩 쓴다.`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git diff --numstat`로 두 파일만 바뀌었다(파일마다 더한 줄 1 · 지운 줄 1)

## 검증 절차

1. 검증 세션이 판정한다.

## 금지사항

- 요청 범위 밖 수정 금지. 커밋 하나만 하고 push하지 않는다.
