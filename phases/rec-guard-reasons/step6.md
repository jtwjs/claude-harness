# Step 6: guard-real-run

## 읽어야 할 파일

- CLAUDE.md
- .claude/rules/non-obvious-patterns.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/rec-review-record-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2
- docs/plans/rec-review-record-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-1 · 「코드 지도」의 `hooks/block-dangerous-bash.sh` · 「요청 하나 따라가기」
- docs/plans/rec-review-record-2026-12-23/ADR.md: 가드 이유 글의 꼴 · 리뷰 기록 셈 지키기

## 의도

- 채우는 수용 조건: AC-1 · AC-2 — 리뷰 앞에 설치본과 같은 경로 꼴의 훅을 실제 입력 꼴로 돌려 사람이 볼 글 한 장을 뜬다

## 작업

- 측정 전용 step이다. 레포 파일을 바꾸지 않는다
- 워크트리의 `plugins/claude-harness/hooks/block-dangerous-bash.sh`에 PreToolUse 입력 꼴(가린 샘플: `{"tool_input":{"command":"gh pr merge 123 -R owner/repo --squash --match-head-commit <40자>"},"cwd":"<임시 레포>"}`)을 표준입력으로 흘린다. gh는 가짜(장면 도구의 준비 함수)다. 트랙 쪽과 지휘 자리 두 길을 한 번씩 돌린다
- 조건 셋을 못 채운 장면에서 훅이 실제로 낸 글(트랙 쪽 stderr · 지휘 자리 확인 창 글)을 그대로 떠서 PR 본문 「사람이 볼 것」의 볼 것으로 싣는다: 「읽고 무엇을 해야 하는지 알 수 있는가」
- `bash scripts/syntax-check.sh`와 `python3 scripts/hook-scenes.py`를 돌려 출력 끝부분을 `summary`에 적는다

## Acceptance Criteria

- `.claude/harness.json`의 `verify.test`(`bash scripts/syntax-check.sh`) 통과. typecheck · build는 비어 있다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 장면은 scripts/hook-scenes.py 표로 확인한다
- 훅이 낸 글 두 장(트랙 쪽 · 지휘 자리)이 스크래치에 있고 600바이트 안이다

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
