# Step 6: fix-upgrade-move

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-ledgers-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-3 · AC-10
- 아래 「작업」의 두 파일

## 의도

- 채우는 수용 조건: AC-10 · AC-3. 받을 칸이 이미 찬 레포에서 채운 답이 덮이지 않게 하고, 저절로 안 실리는 규칙을 정확히 말한다

## 작업

- 아래 글자만 바꾼다. 새 글자는 그대로 옮긴다
- 「지금」 글자가 파일에 없으면 고치지 않고 검증 세션에 알린다

### `plugins/claude-harness/skills/harness-init/SKILL.md` 92줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
거절하면 옛 행을 그대로 둔다. 옛 이름은
````

새 글자:

````text
거절하면 옛 행을 그대로 두고 새 행도 더하지 않는다. 옛 이름은
````

지금:

````text
거절하면 두 곳에 그대로 둔다. 이미 깐
````

새 글자:

````text
거절하면 두 곳에 그대로 둔다. 백엔드 「비밀 값 보관 자리」의 받을 칸은 운영 장부 「비밀값 넣는 길」이다. 받을 칸이 이미 차 있으면 두 답을 보이고 어느 것을 남길지 묻는다. 답을 받기 전에는 두 곳을 그대로 둔다. 이미 깐
````

### `plugins/claude-harness/templates/stacks/fe/ledger/frontend.md` 56줄

이 줄 안에서 아래 글자만 바꾼다. 나머지는 그대로 둔다.

지금:

````text
react-vite에서 `entities/<도메인>/api/`나 폼 스키마 파일을 고칠 때는 이 두 파일이 저절로 실리지 않으니 먼저 열어 읽는다
````

새 글자:

````text
react-vite에서 `entities/<도메인>/api/`를 고칠 때는 `hooks.md`가, 폼 스키마 파일을 고칠 때는 `react-components.md`가 저절로 실리지 않으니 먼저 열어 읽는다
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
