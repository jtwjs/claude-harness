# Step 8: fix-exception-count

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10
- 아래 「작업」의 파일

## 의도

- 채우는 수용 조건: AC-10. 같은 줄에 예외가 둘인데 「하나」라고 적힌 어긋남을 없앤다. 뜻은 바꾸지 않는다

## 작업

- 아래 글자만 바꾼다. 새 글자는 그대로 옮긴다
- 「지금」 글자가 파일에 없으면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/skills/harness-init/SKILL.md` 92줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
예외는 하나다: 레포 장부에
````

새 글자:

````text
다만 레포 장부에
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`verify.test`)
- `git diff --name-only`에 위 파일만 나온다

## 검증 절차

1. 구현 세션은 `scripts/syntax-check.sh`를 돌리지 않고 커밋한다. 검증 세션이 판정한다
2. 결과는 검증 세션이 `phases/tmp-ledgers/index.json`에 적는다

`tdd: false` 사유: 이 레포에는 테스트가 없다(ADR-072).

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
