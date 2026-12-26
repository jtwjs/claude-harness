# Step 2: change-contract-in-plan

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-docs-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-8 · AC-10
- docs/plans/plugin-tmp-docs-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-5 · 「한 곳에만 두는 규칙」
- plugins/claude-harness/skills/sdd/references/plan.md
- plugins/claude-harness/skills/sdd/references/implement.md

## 의도

- 채우는 수용 조건: AC-8 · AC-10. 나란히 도는 중에 계약을 바꾸는 법의 정본은 `plan.md`다. 멈추고 알리라는 말은 `implement.md`에도 남긴다

## 작업

- `tdd: false`. 까닭: 이 레포는 플러그인에 새 테스트를 두지 않는다(하네스 레포 ADR-072)
- `decisions.md` §2의 「계약 먼저」는 트랙이 둘일 때의 일이라 고치지 않는다. 「먼저 멈춘다」는 줄이 이미 `plan.md`를 가리킨다
- 아래 「지금 글자」를 그 파일에서 찾아 「새 글자」로 바꾼다. 줄 안의 일부면 나머지는 그대로 둔다. 찾은 곳이 하나가 아니면 고치지 않고 멈춰 알린다
- 새 글자를 다듬지 않는다. 이상하면 멈춰 알린다

### 2-1. `plugins/claude-harness/skills/sdd/references/plan.md`

지금 글자:

`````text
두 구현 세션이 멈춘 뒤 지휘가 이어 갈 차례를 정한다
`````

새 글자:

`````text
두 구현 세션이 멈춘 뒤 지휘가 이어 갈 차례를 정한다. phase worktree가 트랙 브랜치를 받는 차례는 정하지 않았다. 지휘가 그때 정한다
`````

### 2-2. `plugins/claude-harness/skills/sdd/references/implement.md`

지금 글자:

`````text
나란히 도는 중에 계약(요청 · 응답 · 에러 꼴)을 바꿔야 하면, 알아챈 구현 세션은 멈추고 검증 세션에 알린다. 다른 쪽 구현 세션은 지금 step의 판정까지 끝낸 뒤 다음 넘김을 보내지 않는 것으로 멈추고, 검증 세션은 지휘에 알린다. 두 구현 세션이 멈춘 뒤 지휘가 이어 갈 차례를 정한다(정본은 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/plan.md` §2). phase worktree가 트랙 브랜치를 받는 차례는 정하지 않았다.
`````

새 글자:

`````text
나란히 도는 중에 계약(요청 · 응답 · 에러 꼴)을 바꿔야 하면, 알아챈 구현 세션은 멈추고 검증 세션에 알린다. 검증 세션은 이어 가기 전에 `${CLAUDE_PLUGIN_ROOT}/skills/sdd/references/plan.md` 「2. 범위 정리」의 같은 말로 시작하는 줄을 읽고 따른다.
`````

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `git grep -n '다음 넘김을 보내지 않는 것으로' -- 'plugins/**/*.md'`: `plan.md` 한 줄
- `implement.md`에 「멈추고 검증 세션에 알린다」가 남아 있다
- `git diff --name-only`에 위 파일만 있다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 문법 검사와 찾기만 돌린다
2. 결과는 검증 세션이 `phases/one-place/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 규칙 파일(`.claude/rules/**` · `CLAUDE.md` · 규칙 틀) 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/plans/` · `phases/*/` · ADR 본문)은 고치지 않는다. 0줄을 셀 때도 뺀다
- `~/.claude` 아래를 읽지 않는다. 스킬이 시키는 플러그인 문서(`~/.claude/plugins/`)는 예외다
