# Step 2: judge-collect-lacks

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-5 · 「코드 지도」의 `hooks/lib/pr_merge_ok.py` · 「상세 설계」의 「판정기의 이유 글」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 가드 이유 글의 꼴 · 리뷰 기록 셈 지키기
- plugins/claude-harness/hooks/lib/pr_merge_ok.py: 통째로
- docs/hook-authoring.md

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 — 판정기가 조건을 끝까지 모아 이유 글 하나로 낸다

## 작업

- 바꿀 파일: `plugins/claude-harness/hooks/lib/pr_merge_ok.py` 하나
- `main()`에서 조건 여섯을 `report()`로 바로 끝내지 않고 `lacks: list[(이름, 자세한 말)]`에 모은다. 차례와 이름은 ARCHITECTURE 「판정기의 이유 글」 그대로다
- 바로 `report()`로 끝나는 때는 그대로 둔다: 쓰는 법 · PR 못 읽음 · 시간 넘음 · 응답 못 읽음 · 머리 커밋 다름 · 파일 목록 못 읽음 · 다 못 받음 · 본문이 글이 아님
- 리뷰 기록(`record_lacks`)은 지금처럼 `need.checks`가 있고 리뷰 체크가 모자라지 않을 때만 본다(R-3)
- 새 함수 `reason(lacks) -> str`: 하나면 자세한 말 그대로, 둘 이상이면 이름 먼저 꼴. 훅이 지우는 글자(제어문자 · `"` · `\`)를 지운 뒤 UTF-8 600바이트 안으로 글자 경계에서 줄이고 `…`로 끝낸다. 상수 `REASON_MAX = 600`
- `report(reason, mark=None)`: `mark`가 있으면 셋째 줄로 낸다. 리뷰 기록이 `lacks`에 있고 규칙 파일 · Risk Score · 사람이 볼 것이 없을 때 `mark="record"`(R-4)
- CI 체크: 실패한 첫 체크의 이름과 결과, 더 있으면 `외 N개`
- `lacks`가 비었을 때만 `shape_wrong` → `fix`로 간다(R-1)
- 파일 머리 docstring: 출력 설명에 「둘째 줄: 못 채운 조건이 여럿이면 이름을 먼저 쓴다」와 「셋째 줄: report 는 리뷰 기록 표시 `record`」를 더한다. 「조건:」 아래 번호 줄 1~6의 꼴은 바꾸지 않는다(`scripts/hook-scenes.py`의 사본 검사가 그 번호 줄을 읽는다)
- 고정할 규칙(non-obvious-patterns.md에서 그대로): 「머지 조건을 바꾸면 조건을 따로 적은 글도 같은 PR에서 고친다」 — 이번에는 조건이 아니라 이유 글만 바뀐다. 조건 이름 · 개수는 그대로 둔다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0 — 이미 있는 머지 장면의 기대(`err_has` · `log_detail` 등)가 그대로 통과한다. 통과하지 않는 옛 장면이 있으면 기대를 고치지 않고 멈춘다(글자만 바뀐 것인지 판정이 바뀐 것인지 가른 뒤 step 4에서 다룬다)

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
- 이 step만의 멈춤 조건: 옛 장면의 종료 코드나 훅 기록 결과 칸이 달라지면 blocked. 통과 · 멈춤이 바뀐 것이다
