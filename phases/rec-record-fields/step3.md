# Step 3: reviewer-docs-rule-tag

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-11 · 「코드 지도」의 `agents/code-reviewer.md` · `agents/design-reviewer.md` · `skills/sdd/references/review-criteria.md` · 「상세 설계」의 「리뷰 줄의 새 칸」 · 「부르는 글의 RULES 줄」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 리뷰 지적의 규칙 이름 남기기 · 캐시에서 읽은 토큰 칸
- plugins/claude-harness/agents/code-reviewer.md · plugins/claude-harness/agents/design-reviewer.md: 통째로
- plugins/claude-harness/skills/sdd/references/review-criteria.md: 「구조와 성능」 절
- plugins/claude-harness/docs/principles/write-for-agents.md

## 의도

- 채우는 수용 조건: AC-9 — 리뷰어가 번호 지적마다 규칙 이름이나 「없음」을 쓰게 한다

## 작업

- 규칙 · 기준 글을 고치는 step이다. 판정 낱말을 먼저 정의한다
  - 「번호 지적」: 줄 머리에 `- [<커밋 7자>-<n>]`이 달린 지적(🔴 · 🟡 · 확인 필요). 🟢는 아니다
  - 「규칙 표시」: 등급 기호 바로 뒤(냄새 표시가 있으면 그 뒤)의 `규칙 <id>( · <id>)*` 또는 `규칙 없음`
  - 「없음」: `RULES`에 실린 id와 자기가 읽은 글(함정 목록 · 테스트 관례 · 냄새)의 규칙 id 가운데 맞는 것이 없음
- `code-reviewer.md` 새 글자(줄째로)
  - 「입력」 표에 한 줄을 더한다: `| \`RULES\` | 바뀐 파일에 걸리는 규칙 id. 「없음」이면 걸리는 규칙이 없고, 「못 읽음」이면 목록을 못 받은 것이다 |`
  - 「출력 형식」 3의 냄새 줄. 지금: 「냄새 지적은 등급 바로 뒤에 `냄새 <id>`, 이어 `규칙 <스택판 규칙 id>`(없으면 쓰지 않는다)를 쓰고, …」 → 새로: 「냄새 지적은 등급 바로 뒤에 `냄새 <id>`, 이어 규칙 표시를 쓰고, …」(뒤 글자는 그대로)
  - 「출력 형식」 3의 번호 줄 바로 앞에 한 줄을 더한다: 「- 🔴 · 🟡 · 확인 필요 항목은 등급 바로 뒤에 규칙 표시를 쓴다. 어긴 규칙의 id가 `RULES`나 읽은 글(함정 목록 · 테스트 관례 · 냄새)에 있으면 `규칙 <id>`(여럿이면 ` · `로 잇는다), 맞는 것이 없으면 `규칙 없음`이다(예: `- [abc1234-1] 🟡 규칙 없음 a.py:3 — …`). id를 지어내지 않는다. 끝 훅이 레포의 규칙 파일과 견줘 없는 id를 따로 적는다. 이 표시는 지적을 낼지와 등급을 바꾸지 않는다」
  - 「자세」의 「그 밖의 글로 된 규칙을 어긴 것은 `rule-judge`가 보니 내지 않는다」 줄은 고치지 않는다(R-11)
- `design-reviewer.md` 「글 리뷰」 새 글자
  - 출력 2. 지금: 「`- [<리뷰한 커밋 7자>-<n>] <등급> 파일:줄 — …`」 → 새로: 「`- [<리뷰한 커밋 7자>-<n>] <등급> <규칙 표시> 파일:줄 — …`」와 그 뒤에 「규칙 표시는 `RULES`에 맞는 id가 있으면 `규칙 <id>`, 없으면 `규칙 없음`이다. id를 지어내지 않는다」
  - 「확정 전」 · 「세 장 뒤」 · 「맞대기」는 건드리지 않는다
- `review-criteria.md` 39줄(「지적마다 냄새 id · … · 그 냄새의 스택판 규칙 id(…)를 쓴다」)이 새 꼴과 어긋나면 「규칙 id가 없으면 `규칙 없음`」을 그 줄에 잇는다. 어긋나지 않으면 건드리지 않는다
- 올리기 전 글 시험은 리뷰 단계에서 한다(옛 글 · 새 글 맞대기, 새 맥락으로 한 번 돌려 보기)

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `grep -n '규칙 없음' plugins/claude-harness/agents/code-reviewer.md plugins/claude-harness/agents/design-reviewer.md`가 두 파일 모두에서 줄을 낸다
- 두 글의 예시 줄을 끝 훅의 `rule_tag`에 넣으면 표시가 읽힌다(step 1의 함수로 확인)

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-record-fields/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
