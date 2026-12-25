# Step 7: fix-answer-and-reasons

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-10
- 아래 「작업」의 두 파일

## 의도

- 채우는 수용 조건: AC-10 · AC-3. 답을 고른 뒤 두 장부에 쓸 글을 정하고, 빠진 까닭과 범위를 되살린다

## 작업

- 아래 글자만 바꾼다. 새 글자는 그대로 옮긴다
- 「지금」 글자가 파일에 없으면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/skills/harness-init/SKILL.md` 92줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
어느 것을 남길지 묻는다. 답을 받기 전에는
````

새 글자:

````text
어느 것을 남길지 묻는다. 고른 답은 이유 · 주체와 함께 운영 장부 칸에 쓰고, 백엔드 행은 「규칙 따름」 한 줄로 바꾼다. 사용자가 고른 이 칸만 채운 칸을 바꾸지 않는다는 규칙의 예외다. 답을 받기 전에는
````

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` 56줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
react-vite에서 `entities/<도메인>/api/`를 고칠 때는 `hooks.md`가, 폼 스키마 파일을 고칠 때는 `react-components.md`가 저절로 실리지 않으니 먼저 열어 읽는다
````

새 글자:

````text
react-vite에서 `entities/<도메인>/api/`를 고칠 때는 `hooks.md`가 저절로 실리지 않으니 먼저 열어 읽는다. 폼 스키마 파일을 고칠 때는 react-vite와 nextjs 모두 `react-components.md`를 먼저 열어 읽는다
````

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` 115줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
「운영」에서 센다
````

새 글자:

````text
「운영」에서 센다. 둘 다 세면 숫자가 두 배가 된다
````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`verify.test`)
- `git diff --name-only`에 위 두 파일만 나온다

## 검증 절차

1. 구현 세션은 `scripts/syntax-check.sh`를 돌리지 않고 커밋한다. 검증 세션이 판정한다
2. 결과는 검증 세션이 `phases/tmp-ledgers/index.json`에 적는다

`tdd: false` 사유: 이 레포에는 테스트가 없다(ADR-072).

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다
