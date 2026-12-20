# Step 3: ledger-audit-rules

`tdd: false`: 이 레포에는 테스트를 새로 쓰지 않는다(ADR-072).

## 읽어야 할 파일

- CLAUDE.md
- docs/plans/rul-2026-12-20/DESIGN-DOC.md: 「## 4.」의 「읽기만 해 보기」 문단
- `plugins/claude-harness/skills/ledger-audit/SKILL.md` 전체
- `plugins/claude-harness/skills/harness-init/references/existing-rules.md`: step 2가 만든 견주는 절차

## 의도

- 채우는 수용 조건: AC-13의 읽기만 하는 길. 하네스를 깔기 전에 이 레포가 표준 규칙과 얼마나 다른지 먼저 본다

## 작업

`ledger-audit/SKILL.md`만 고친다.

- 범위에 「규칙」을 더한다(`argument-hint` · `description` · 「범위를 확인한다」). 「규칙」이면 규칙만 읽는다. 「전체」에는 넣지 않는다. 규칙을 견주는 일은 장부를 읽는 일만큼 크다. 끝 보고에 「규칙은 안 읽음: `규칙` 범위로 따로 부른다」 한 줄을 낸다
- 읽을 규칙: 팩은 `${CLAUDE_PLUGIN_ROOT}/templates/stacks/README.md` 「판정」 표로 정하고, 템플릿의 규칙 파일을 직접 읽는다. 초안을 만들지 않는다(이 스킬이 쓰는 파일은 결과 문서 하나다). 모노레포면 `paths:` 앞에 앱 폴더를 붙인 것으로 보고 찾는다
- 견주는 법은 `existing-rules.md`를 읽고 따른다. 여기에 다시 쓰지 않는다
- 장치는 모두 「모름」으로 적는다. 이 스킬은 레포의 명령을 돌리지 않는다
- 결과 문서: 「규칙」 범위면 꼴이 `# <레포> 규칙 견줌` · 날짜 · 시작 커밋 · 팩 · 걸린 시간 → `## 요약`(가른 것마다 규칙 수) → `## 견준 표` → `## 초안`(`local-` 규칙) → `## 물을 것`(섞인 것 · 보안 · 데이터) → `## 개선할 것`(지금 꼴의 표 그대로) → `## 안 읽은 곳`이다
- `ledger-reviewer`는 부르지 않는다. 그 에이전트는 장부만 본다
- 「지키는 것」의 코드 원문 금지 · 비밀값 금지 · 상대 경로는 이 범위에도 그대로다
- 끝 보고 세 줄의 셋째 줄은 「규칙」 범위면 가른 것 넷의 수와 걸린 시간이다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `grep -n '규칙' plugins/claude-harness/skills/ledger-audit/SKILL.md`로 찾은 줄마다, 장부의 「규칙 따름」과 새 범위 「규칙」이 헷갈리지 않는다
- 장부 범위(전체 · 프론트 · 백엔드 · 운영 · 묶음)의 동작을 적은 글은 뜻이 안 바뀐다(끝 보고 한 줄 말고는)

## 검증 절차

1. 검증 세션이 diff를 본다
2. step 4에서 실제 레포에 한 번 돌린다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 새로 쓰기 금지
- 쌓기만 하는 기록(로그 · 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
