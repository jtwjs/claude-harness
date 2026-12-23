# Step 3: hook-record-marker

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-5 · 「코드 지도」의 `hooks/block-dangerous-bash.sh` · 「상세 설계」의 「판정기의 이유 글」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 가드 이유 글의 꼴 · 리뷰 기록 셈 지키기
- plugins/claude-harness/hooks/block-dangerous-bash.sh: 통째로
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-4 — 훅 기록의 `-record` 셈을 글자 대신 판정기의 표시로 센다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/block-dangerous-bash.sh` 하나. PR 머지 절만 고친다
- `record`를 정하는 줄을 바꾼다. 지금: 이유 글에 「리뷰 기록」이 있으면 `-record`. 새로: 종류가 `report`이고 셋째 줄이 정확히 `record`일 때만 `-record`
- 셋째 줄은 지금처럼 `fixcmd`로 읽되, 다시 부를 명령으로 쓰는 곳은 종류가 `fix`일 때뿐인 것을 그대로 둔다(R-5). 표시 판정은 `$(...)` 안에서 `case`를 쓰지 않는다(non-obvious-patterns.md 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다」)
- 그 절의 주석(「리뷰 기록이 없어 멈춘 머지를 훅 기록에서 따로 센다」)을 새 법에 맞춘다
- 자르는 길이 600과 나머지 절은 건드리지 않는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0 — `log_detail`이 `pr-merge-record` · `pr-merge-report-record`인 옛 장면이 그대로 통과한다

## 검증 절차

1. 이 세션(하나 모드)이 위 AC 명령을 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」, `.claude/rules/non-obvious-patterns.md`.
3. 결과는 판정 뒤 `phases/rec-guard-reasons/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 컴퓨터의 실제 리뷰 장부(git 공용 폴더의 `claude-review.json` · `claude-doc-review.json`)와 규칙 기록은 읽기만 한다. 시험 줄은 임시 폴더에 쓴다.
- 머지를 통과 · 멈춤으로 가르는 기준을 바꾸지 않는다. 가드가 놓치는 길을 새로 찾으면 레포 글에는 개수만 적고 내용은 지휘에 메시지로 보낸다.
