# Step 6: fix-after-review

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/docs/merge-conditions.md

## 의도

- 채우는 수용 조건: AC-8 · AC-10. 글 리뷰 1회차의 지적 둘을 고친다

## 작업

- `tdd: false`. 까닭: 이 레포는 플러그인에 새 테스트를 두지 않는다(하네스 레포 ADR-072)
- 머지 조건 자체는 바꾸지 않는다. `merge-conditions.md`는 가드가 이미 하는 일을 적는다(`hooks/block-dangerous-bash.sh`의 머리 주석)
- 아래 「지금 글자」를 「새 글자」로 바꾼다. 찾은 곳이 하나가 아니면 고치지 않고 알린다

### 6-1. `plugins/claude-harness/skills/conductor/references/decisions.md`

지금 글자:

`````text
자동 머지 조건을 못 채웠거나 🟡 이상(확인 필요 포함) 지적이 남은 PR은 지휘가 채팅에서 묻는다.
`````

새 글자:

`````text
자동 머지 조건을 못 채웠거나(PR 본문의 판정이 「충족」이 아닌 것도 든다) 🟡 이상(확인 필요 포함) 지적이 남은 PR은 지휘가 채팅에서 묻는다.
`````

### 6-2. `plugins/claude-harness/skills/conductor/references/decisions.md`

지금 글자:

`````text
  3. 리뷰 체크리스트나 새 세션 리뷰에 🟡 이상(확인 필요 포함) 지적이 남았으면(`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」) PR 본문의 안 고친 지적 줄도 붙이고, 머지 명령을 부르기 전에 채팅 답을 먼저 받는다. 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다. 그때는 채팅 답이 사용자의 결정이다. 머지하라는 답이 아니면 머지 명령을 부르지 않고 그 답을 트랙에 넘긴다
`````

새 글자:

`````text
  3. 아래 가운데 하나면 머지 명령을 부르기 전에 채팅 답을 먼저 받는다. 머지 가드가 못 보는 것이라, 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다. 그때는 채팅 답이 사용자의 결정이다. 머지하라는 답이 아니면 머지 명령을 부르지 않고 그 답을 트랙에 넘긴다
     - 리뷰 체크리스트나 새 세션 리뷰에 🟡 이상(확인 필요 포함) 지적이 남았다(`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」). PR 본문의 안 고친 지적 줄도 붙인다
     - 체크리스트나 필요한 새 세션 리뷰를 안 돌렸거나, PR 본문 「못 본 것」에 확인 필요가 남았다. 그 사실을 한 줄로 붙인다
`````

### 6-3. `plugins/claude-harness/docs/merge-conditions.md`

지금 글자:

`````text
- 지휘 자리에서는 가드가 확인 창을 띄우고, 사용자가 한 번 정한다
`````

새 글자:

`````text
- 지휘 자리와 지휘 설정이 없는 컴퓨터에서는 가드가 확인 창을 띄우고, 사용자가 한 번 정한다
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 장면 모음의 머지 조건 글 검사 어긋남 0. 검증 세션이 돌린다
- `git diff --name-only`에 위 두 파일만 있다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘과 머지 조건 글 검사를 돌린다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 규칙 파일 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록은 고치지 않는다
