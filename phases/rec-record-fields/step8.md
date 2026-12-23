# Step 8: record-real-run

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9 · AC-11 · AC-12
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-6 · R-11 · 「코드 지도」의 `agents/code-reviewer.md` · 「공통 관심사」의 비용 줄
- docs/plans/rec-review-record-2026-12-23/ADR.md: 리뷰 지적의 규칙 이름 남기기 · 캐시에서 읽은 토큰 칸

## 의도

- 채우는 수용 조건: AC-9 · AC-11 · AC-12 — 새 리뷰어 정의로 실제 리뷰를 한 번 돌려 장부에 이름이 남는지 본다

## 작업

- 측정 전용 step이다. 레포 파일을 바꾸지 않는다
- 원격 없는 임시 레포를 만든다: id 붙은 규칙 파일 하나(`.claude/rules/x.md`) · `.claude/harness.json` · 번호 지적이 나올 변경(명백한 버그 하나와 규칙 어김 하나)
- 워크트리의 플러그인 폴더를 붙여(`claude -p --plugin-dir <워크트리>/plugins/claude-harness`) 세션 모델로 리뷰를 한 번 돌린다. 임시 폴더에서 규칙과 훅이 실렸는지는 `claude -p "/context"`로 먼저 본다(non-obvious-patterns.md 「임시 폴더에서 규칙이 안 실린 것」 줄). 돌다가 실패하면 한 번 더 돌린다. 상한은 2회다(사용자, 2026-12-23). 안 붙임이 나온 것으로는 다시 돌리지 않는다
- 원격이 없어 체크 올리기는 실패한다. 장부의 리뷰 줄은 올리기 앞에서 저장되므로 그 줄을 읽는다
- `summary`에 적는다: 돌린 횟수 · 비용 · 새 번호 수 · 이름이 붙은 수 · 「없음」 수 · 안 붙임 수 · 모르는 이름 수 · `ruleIds`
- 실제 환경: 설치본과 같은 경로 꼴의 `review_status.py` · `rule_log.py`에 훅 입력 꼴(가린 샘플)을 흘려 종료 코드와 출력을 본다. `gate.py`를 임시 PRD에, 고친 스크립트 둘을 임시 레포에 돌린다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- 임시 레포 장부의 리뷰 줄에서 새 번호마다 이름 · 없음 · 안 붙임 가운데 하나로 갈린다. 수를 `summary`에 적었다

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
- 이 step만의 멈춤 조건: 2회를 다 쓰고도 리뷰가 끝까지 돌지 않으면 blocked로 지휘에 보고한다. 횟수를 스스로 늘리지 않는다
