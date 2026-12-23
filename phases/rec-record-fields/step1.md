# Step 1: review-row-rule-names

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-5 · AC-6 · AC-7 · AC-8
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-6 · R-8 · R-9 · 「코드 지도」의 `hooks/lib/review_status.py` · 「상세 설계」의 「리뷰 줄의 새 칸」 · 「경계 · 의존 방향」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 리뷰 지적의 규칙 이름 남기기 · 캐시에서 읽은 토큰 칸
- plugins/claude-harness/hooks/lib/review_status.py: 통째로
- plugins/claude-harness/scripts/rule_index.py: `load_rule_file` · `LEDGER` · `new_rule`만
- plugins/claude-harness/skills/sdd/scripts/review_call.py: `rule_index`를 불러오는 머리 줄(같은 법으로 불러온다)
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-5 · AC-6 · AC-7 · AC-8 — 끝 훅이 번호 지적의 규칙 표시를 읽어 리뷰 줄에 남긴다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/lib/review_status.py` 하나
- `rule_tag(text) -> list[str] | None`: 장부에 적는 지적 글(`<등급> <글>`)에서 등급 뒤 맨 앞의 규칙 표시를 읽는다. 냄새 표시가 있으면 그 뒤다. `규칙 없음` → `[]`, `규칙 a · b` → `["a","b"]`, 표시 없음 → `None`. id 꼴은 `[a-z0-9-]{1,80}`
- `known_rule_ids(top) -> set | None`: `<top>/.claude/rules` 아래 `*.md`(장부 이름 `rule_index.LEDGER` 제외)를 `rule_index.load_rule_file`로 읽어 id를 모은다. 폴더가 없으면 빈 집합. 읽다 오류가 나거나 5초를 넘으면 `None`. 프로젝트 설정 코드는 돌리지 않는다. 링크 파일은 읽지 않는다(non-obvious-patterns.md 「저장 폴더 안 링크」 줄)
- `main()`: `settle` 뒤 새 번호(`new`)마다 `opened[n]`에서 표시를 읽어 리뷰 줄에 `rules`를 더한다. `known`이 `None`이 아니면 `unknown`(정렬한 번호 목록)과 `ruleIds`(정수)를 더한다. `None`이면 두 칸을 넣지 않는다
- 리뷰 줄의 있는 칸과 `open` · `verified` · 올리는 체크(`verdict`)는 건드리지 않는다(R-6 · R-8). 규칙 읽기에서 난 예외는 삼키고 장부 저장과 체크 올리기로 간다(R-9)
- 파일 머리 docstring에 새 칸 세 줄을 더한다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0 — 이미 있는 `rvw-` 장면이 그대로 통과한다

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
