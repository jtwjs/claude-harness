# Step 4: point-smell-condition

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/skills/sdd/references/plan.md

## 의도

- 채우는 수용 조건: AC-15. 예상 냄새를 적는 조건이 두 줄에 있고 서로 다르다. 「1. 가드레일 로드」는 글 · 설정 · 테스트만 고치는 step을 빼는데, step 틀의 줄에는 그 말이 없다(맞대기에서 나옴). 조건은 한 곳에만 둔다

## 작업

`tdd: false`. 사유: 플러그인에 테스트를 두지 않는다(하네스 레포 ADR-072).

`plugins/claude-harness/skills/sdd/references/plan.md` step 파일 틀의 「예상 냄새」 줄

지금

```text
- (소스 코드 파일을 만들거나 고치고 레포에 냄새 목록이 있을 때만) 예상 냄새:
```

바꾼 뒤

```text
- (「1. 가드레일 로드」의 냄새 목록 줄에 걸릴 때만. 아니면 이 줄을 지운다) 예상 냄새:
```

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 실패 0
- 새 글자가 그대로 있고 옛 글자는 0곳이다. `git diff --numstat`에서 1줄 더함 · 1줄 지움

## 금지사항

- 훅 우회 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
