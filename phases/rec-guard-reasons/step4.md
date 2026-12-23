# Step 4: guard-scenes

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-4
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-4 · R-5 · 「코드 지도」의 `hooks/lib/pr_merge_ok.py` · `hooks/block-dangerous-bash.sh` · 「테스트 전략」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 가드 이유 글의 꼴 · 리뷰 기록 셈 지키기
- scripts/hook-scenes.py: 머리 주석 · `mrg` · `mrg_hook` · `setup_merge` · `SCENES`의 머지 장면 · `--self-check`

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 — 새 이유 글과 셈을 장면 표로 잠근다

## 작업

- 바꿀 파일: `scripts/hook-scenes.py` 하나(개발 쪽). 플러그인 파일은 고치지 않는다
- 장면을 더한다. 기대 값은 PRD 수용 조건의 Then 그대로 단언한다
  - AC-1: Risk 초과 + 사람이 볼 것 남음 + 리뷰 체크 없음 → 종료 1, 첫 줄 `report`, 둘째 줄에 세 이름
  - AC-2: 조건 다섯 + 긴 파일 이름 · 체크 이름 → 훅(트랙 쪽 · 지휘 자리 두 길)이 낸 글에 다섯 이름이 모두 있다. 글자 중간에서 끊기지 않았는지는 훅 출력이 UTF-8로 읽히는지로 본다
  - AC-4: 리뷰 기록만 / 리뷰 기록+CI / Risk+리뷰 기록 세 장면의 `log_detail`, 그리고 세 장면 모두 `err_lacks`·`out_lacks`에 「다시 부른다」
  - 본문을 못 가름 둘: 종료 1 · `report`, 다른 못 채운 조건 이름이 같이 나온다
- 예외를 더한 것이 아니라 글만 바뀌지만, non-obvious-patterns.md 「막거나 세는 규칙에 예외를 더하면 … 장면을 둘 더한다」를 `-record` 셈에 적용한다: 표시와 막을 것이 한 줄에 같이 있는 경우(리뷰 기록+CI) · 비슷하지만 세면 안 되는 경우(CI 체크 이름에 「리뷰 기록」 글자가 든 PR. 리뷰 기록은 채움)
- `setup_merge`에 필요한 인자만 더한다. 이미 있는 장면의 기대는 고치지 않는다
- step 1의 스크래치 표와 같은 장면 15개를 고친 뒤 코드로 다시 돌려 종료 코드 · 첫 줄 · (꼴만 틀림 장면의) 셋째 줄 · 훅 기록 상세 칸을 견준다. 견준 표는 스크래치에 두고 PR 본문에 싣는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- `python3 scripts/hook-scenes.py` 종료 0, `python3 scripts/hook-scenes.py --self-check` 종료 0
- 전후 표에서 장면 15개의 종료 코드와 첫 줄이 모두 같다. 다른 줄이 하나라도 있으면 실패다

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
