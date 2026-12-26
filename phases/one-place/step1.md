# Step 1: ask-merge-in-one-place

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-10
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-5 · 「한 곳에만 두는 규칙」
- plugins/claude-harness/skills/conductor/references/decisions.md
- plugins/claude-harness/skills/conductor/SKILL.md
- plugins/claude-harness/docs/track-common.md
- plugins/claude-harness/skills/conductor/references/seat.md
- plugins/claude-harness/skills/sdd/references/human-card.md
- plugins/claude-harness/skills/pr-write/SKILL.md

## 의도

- 채우는 수용 조건: AC-8 · AC-10. 머지를 묻는 법을 풀어 쓴 글이 여섯 자리라 한쪽만 고치면 어긋난다. 정본은 `decisions.md` §1에 새로 두는 「머지를 묻는 법」이다

## 작업

- `tdd: false`. 까닭: 이 레포는 플러그인에 새 테스트를 두지 않는다(하네스 레포 ADR-072)
- `docs/merge-conditions.md`는 고치지 않는다. 조건과 예외의 정본이다. 장면 모음(`scripts/hook-scenes.py`의 `MERGE_DOCS`)이 글자로 찾는 문장은 아래에서 바꾸지 않았다. 그 문장이 든 줄에는 `docs/merge-conditions.md`가 남아야 한다
- 아래 「지금 글자」를 그 파일에서 찾아 「새 글자」로 바꾼다. 줄 안의 일부면 나머지는 그대로 둔다. 찾은 곳이 하나가 아니면 고치지 않고 멈춰 알린다
- 새 글자를 다듬지 않는다. 이상하면 멈춰 알린다

### 1-1. `plugins/claude-harness/skills/conductor/references/decisions.md`

지금 글자:

`````text
 하나라도 못 채우면 트랙은 머지하지 않고 머지 질문 재료를 지휘에 보낸다. 그러면 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 불러, 확인 창에서 사용자가 한 번 정한다. 남은 항목이 있으면 트랙은 머지하지 않고 보고한다. 지휘는 머지 질문 줄 아래에 검증 카드(카드가 없는 PR이면 그 항목)를 보이고 머지 명령을 부른다. 사용자는 줄마다 체크하지 않아도 확인 창에서 정할 수 있다. 리뷰 체크리스트나 새 세션 리뷰에 지적이 남았으면 머지 명령을 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」를 따른다. 채팅 답을 먼저 받는 까닭은, 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다. 그때는 채팅 답이 사용자의 결정이다.(`SKILL.md` 「사용자에게 올리는 현황」)
`````

새 글자:

`````text
 하나라도 못 채우면 트랙은 머지하지 않고 머지 질문 재료를 지휘에 보낸다. 지휘는 아래 「머지를 묻는 법」대로 묻는다
- **머지를 묻는 법** — 자동 머지 조건을 못 채웠거나 🟡 이상(확인 필요 포함) 지적이 남은 PR은 지휘가 채팅에서 묻는다. 🟢 제안만 남은 것은 지적으로 세지 않는다. 조건을 다 채운 PR은 묻지 않고 트랙이 머지한다. 이 질문은 한 곳으로 보내지 않는다. 다른 글은 이 줄을 가리킨다
  1. 머지 질문 줄을 PR마다 한 줄로 쓴다: `Risk n · 심각도 · 사람이 볼 것 n개 · 규칙 diff 있음/없음`(값은 PR 본문의 Risk Score · 리뷰 심각도 · 「사람이 볼 것」 절에서)
  2. 줄 아래에 PR의 글을 그대로 붙인다. 지휘가 고쳐 쓰지 않는다
     - 볼 것이 있으면 PR 본문의 검증 카드(카드가 없는 PR이면 그 항목). 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`에 있다. 사용자는 줄마다 체크하지 않아도 확인 창에서 정할 수 있다
     - 규칙 파일(범위는 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「조건」 1번)이 바뀌었으면 그 diff. PR에만 실린 규칙 diff는 사람이 실제로 보지 않는다
  3. 리뷰 체크리스트나 새 세션 리뷰에 🟡 이상(확인 필요 포함) 지적이 남았으면(`${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」) PR 본문의 안 고친 지적 줄도 붙이고, 머지 명령을 부르기 전에 채팅 답을 먼저 받는다. 다른 조건이 다 채워졌으면 확인 창 없이 머지되기 때문이다. 그때는 채팅 답이 사용자의 결정이다. 머지하라는 답이 아니면 머지 명령을 부르지 않고 그 답을 트랙에 넘긴다
  4. 머지 명령을 부른다. 확인 창에서 사용자가 한 번 정한다
`````

### 1-2. `plugins/claude-harness/skills/conductor/references/decisions.md`

지금 글자:

`````text
조건을 못 채운 머지는 한 곳으로 보내지 않는다. 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 불러, 지휘 탭의 머지 가드 확인 창에서 사용자가 한 번 정한다. 남은 지적이 있으면 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」대로 채팅 답을 먼저 받는다
`````

새 글자:

`````text
조건을 못 채운 머지는 한 곳으로 보내지 않고 위 「머지를 묻는 법」대로 묻는다
`````

### 1-3. `plugins/claude-harness/skills/conductor/SKILL.md`

지금 글자:

`````text
조건은 머지 가드가 기계로 본다. 그 조건 중 하나라도 못 채우면 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 부른다. 확인 창에서 사용자가 한 번 정한다. 리뷰 체크리스트나 새 세션 리뷰에 지적이 남았으면 머지 명령을 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」를 따른다. 머지 질문 줄은 PR마다 한 줄로 낸다: `Risk n · 심각도 · 사람이 볼 것 n개 · 규칙 diff 있음/없음`(값은 PR 본문의 Risk Score · 리뷰 심각도 · 「사람이 볼 것」 절에서). 볼 것이 있으면 머지를 묻기 직전에 PR 본문에서 검증 카드를 옮겨 줄 아래에 그대로 붙인다. 지휘가 고쳐 쓰지 않는다. 카드의 꼴은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/human-card.md`에 있다. 지적이 남아 채팅 답을 먼저 받을 때는 PR 본문의 안 고친 지적 줄도 붙인다. 머지하라는 답이 아니면 머지 명령을 부르지 않고 그 답을 트랙에 넘긴다. 규칙 파일(범위는 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「조건」 1번)이 바뀐 PR이면 그 diff를 줄 아래에 그대로 붙인다 — 머지는 「조건 맞으면 머지」 한 줄로 승인되므로, PR에만 실린 규칙 diff는 사람이 실제로 보지 않는다.
`````

새 글자:

`````text
못 채웠거나 🟡 이상(확인 필요 포함) 지적이 남은 PR은 지휘가 §1 「머지를 묻는 법」을 읽고 그대로 묻는다. 그런 지적이 남았으면 머지 명령을 부르기 전에 채팅 답을 먼저 받는다.
`````

### 1-4. `plugins/claude-harness/skills/conductor/SKILL.md`

지금 글자:

`````text
| 결정이 생겼다 · 사용자에게 물을지 거른다 · ADR 번호를 낸다 | §1 결정 흐름(관문 둘 · 판정 거르기) |
`````

새 글자:

`````text
| 결정이 생겼다 · 사용자에게 물을지 거른다 · 머지를 묻는다 · ADR 번호를 낸다 | §1 결정 흐름(관문 둘 · 머지를 묻는 법 · 판정 거르기) |
`````

### 1-5. `plugins/claude-harness/docs/track-common.md`

지금 글자:

`````text
 지휘는 채팅에 머지 질문 줄을 쓰고 머지 명령을 불러, 확인 창에서 사용자가 한 번 정하게 한다. 리뷰 체크리스트나 새 세션 리뷰에 지적이 남았으면 머지 명령을 부르기 전에 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」를 따른다.
`````

새 글자:

`````text
 머지는 지휘가 사용자에게 묻는다(`conductor` §1 「머지를 묻는 법」). 🟡 이상(확인 필요 포함) 지적이 남았으면 머지 명령을 부르기 전에 답을 먼저 받는다
`````

### 1-6. `plugins/claude-harness/docs/track-common.md`

지금 글자:

`````text
 트랙은 머지하지 않는다. 지휘가 채팅에 머지 질문 줄을 쓰고 머지 명령을 불러, 머지 가드 확인 창에서 사용자에게 한 번 정하게 한다. 남은 지적이 있으면 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」대로 채팅 답을 먼저 받는다 — 형식은 `${CLAUDE_PLUGIN_ROOT}/skills/conductor/SKILL.md` 「사용자에게 올리는 현황」의 머지 질문 줄이 정본이다. 여기 다시 적지 않는다. 검증 카드는 PR 본문에 있다. 지휘가 거기서 옮기니 보고에 다시 싣지 않는다. 이 칸에는
`````

새 글자:

`````text
 트랙은 머지하지 않는다. 묻는 것은 지휘가 한다(`conductor` §1 「머지를 묻는 법」). 검증 카드는 지휘가 PR 본문에서 옮기니 보고에 다시 싣지 않는다. 이 칸에는
`````

### 1-7. `plugins/claude-harness/docs/track-common.md`

지금 글자:

`````text
머지 질문 줄의 심각도는 마지막 리뷰만 보여서, 지휘는 이 줄로 위 예외를 가린다
`````

새 글자:

`````text
머지 질문 줄의 심각도는 마지막 리뷰만 보여서, 지휘는 이 줄로 답을 먼저 받을지 가린다
`````

### 1-8. `plugins/claude-harness/skills/conductor/references/seat.md`

지금 글자:

`````text
자동 머지 조건을 못 채운 PR의 머지 질문과 머지 명령 호출(채팅에 머지 질문 줄을 쓰고 머지 명령을 부르면, 사용자가 머지 가드 확인 창에서 한 번 정한다. 남은 지적이 있으면 `${CLAUDE_PLUGIN_ROOT}/docs/merge-conditions.md` 「예외」대로 채팅 답을 먼저 받는다)
`````

새 글자:

`````text
자동 머지 조건을 못 채웠거나 🟡 이상(확인 필요 포함) 지적이 남은 PR의 머지 질문과 머지 명령 호출(§1 「머지를 묻는 법」. 그런 지적이 남았으면 채팅 답을 먼저 받는다)
`````

### 1-9. `plugins/claude-harness/skills/sdd/references/human-card.md`

지금 글자:

`````text
- 지휘는 카드를 채팅에 보이고 머지 명령을 부른다. 볼 것이 남았으면 확인 창이 뜬다. 거기서 허락하면 「머지」, 거절하면 「고칠 것 있다」다. 리뷰에 🟡 이상이 남아 채팅 답을 먼저 받은 때만, 채팅의 「머지」 뒤에 명령을 부른다
`````

새 글자:

`````text
- 지휘가 묻는 차례는 `conductor` §1 「머지를 묻는 법」이다. 확인 창에서 허락하면 「머지」, 거절하면 「고칠 것 있다」다. 🟡 이상(확인 필요 포함) 지적이 남았으면 채팅 답을 먼저 받는다
`````

### 1-10. `plugins/claude-harness/skills/pr-write/SKILL.md`

지금 글자:

`````text
의 조건을 다 채웠을 때만 확인 없이 통과시키고, 아니면 사람 확인(ask)으로 돌린다(하네스 레포 ADR-026 D5). `--auto`
`````

새 글자:

`````text
의 조건으로 판정한다(하네스 레포 ADR-026 D5). 못 채웠을 때 누가 무엇을 하는지도 그 글에 있다. `--auto`
`````

### 1-11. `plugins/claude-harness/skills/pr-write/SKILL.md`

지금 글자:

`````text
 지휘 자리 밖(트랙 쪽)에서는 확인 창 대신 거절한다. 꼴만 틀리면 거절 문구가 다시 부를 명령 전체를 준다. 트랙은 그 명령을 그대로 다시 부른다. 조건을 못 채우거나 PR을 못 읽으면 머지하지 않고 지휘에 보고한다. 바른 꼴은
`````

새 글자:

`````text
 조건을 못 채우거나 PR을 못 읽으면 트랙은 머지하지 않고 지휘에 보고한다. 바른 꼴은
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git grep -nE '머지 질문 줄을 쓰고|확인 창에서 사용자가 한 번' -- 'plugins/claude-harness/**/*.md'`: `decisions.md`와 `merge-conditions.md`만 나온다
- `Risk n · 심각도`가 `decisions.md`에만 있다
- `git diff --name-only`에 위 파일만 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 문법 검사와 찾기만 돌린다
2. 결과는 검증 세션이 `phases/one-place/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 규칙 파일(`.claude/rules/**` · `CLAUDE.md` · 규칙 틀) 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/*/` · ADR 본문)은 고치지 않는다. 0줄을 셀 때도 뺀다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서(`~/.claude/plugins/`)는 예외다
