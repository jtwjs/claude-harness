# Step 15: kotlin-checked-date

`tdd: false` — 사유: 이 레포에는 테스트가 없다(ADR-072). 고칠 시험 파일도 없다. 규칙 감사가 짚은 것 가운데 지휘가 이번에 고치기로 한 하나다.

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md (고칠 파일)

## 의도

- 머리의 `checked` 날짜를 이번 작업 전 값으로 되돌린다. 이번에는 `kotlin-logger` 줄만 확인했고 같은 파일의 다른 기술 줄은 확인하지 않았다. 새 날짜가 붙으면 다음 감사가 안 본 줄을 건너뛴다

## 작업

고칠 파일은 `plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md` 하나, 머리의 한 줄이다.

- 지금: `checked: 2026-12-24`
- 새 글자: `checked: 2026-12-20`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`는 비어 있다: 이 레포에는 테스트가 없다)
- `grep -c '^checked: 2026-12-20$' plugins/claude-harness/templates/stacks/be/kotlin-spring/rules/kotlin.md`가 1이다
- `git diff --numstat`의 이 파일 줄이 `1	1`이고, `git diff --numstat origin/main -- <이 파일>`이 `1	1`이다(남는 변경은 `kotlin-logger` 줄 하나)

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다.
2. 결과는 검증 세션이 `phases/ops-owner-questions/index.json`의 이 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 설치본의 글은 고치지 않는다.
- 이 한 줄 밖의 글은 고치지 않는다.
