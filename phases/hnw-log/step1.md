# Step 1: probe-hook-input

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/hnw-2026-12-22/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4 · AC-11
- docs/plans/hnw-2026-12-22/ARCHITECTURE.md: 「상세 설계」의 「규칙 기록」 · 「결과물 게이트」

## 의도

- 채우는 수용 조건: AC-4 · AC-11 — 뒤 step이 기대는 훅 입력의 칸 둘이 실제로 오는지 먼저 잰다
- `tdd: false` — 이 레포에는 테스트가 없다(하네스 레포 ADR-072). 장면의 실행 출력으로 확인한다.

## 작업

- 측정 전용 step이다. 레포 파일을 바꾸지 않는다. 검증 세션이 돌린다.
- 잴 것 둘: ① PreToolUse(Bash) 입력에 `tool_use_id` 칸이 오는가 ② Stop 입력에 `stop_hook_active` 칸이 오고, 훅이 한 번 막은 뒤 이어 간 차례에서 `true`인가
- 재는 법: 임시 폴더에 훅 둘만 든 작은 플러그인을 만든다. 훅은 받은 입력 JSON의 키 이름과 위 두 칸의 값만 임시 파일에 덧붙인다(명령 글 · 프롬프트 글은 쓰지 않는다). Stop 훅은 처음 한 번만 `{"decision":"block","reason":"probe"}`를 낸다. 원격 없는 임시 레포에서 그 플러그인을 붙여 새 세션을 한 번 돌린다(유료 실측. 사용자가 쓰는 모델로 돌리고, 횟수는 지휘가 전한 사용자 답을 따른다. 답이 없으면 멈추고 지휘에 알린다)
- `summary`에 남길 것: 돌린 명령 · 두 칸이 왔는지 · Stop이 두 번째에 `true`였는지 · 돌린 횟수와 비용
- `stop_hook_active`가 없으면 `blocked`로 두고 지휘에 알린다. 결과물 게이트의 「한 번만 막는다」를 다른 법으로 내야 한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 문법만 본다)
- 변경 0이 정상이다(`git status --short`가 비어 있다)
- `summary`에 두 칸의 결과가 「왔다 · 안 왔다」로 적혀 있다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 문법 검사는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/hnw-2026-12-22/ARCHITECTURE.md`의 「불변 규칙」 · 「경계·의존 방향」, `docs/hook-authoring.md`의 기준 7줄.
3. 결과는 검증 세션이 `phases/hnw-log/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step의 「작업」에 없는 훅 파일은 고치지 않는다. 다른 트랙이 기존 훅을 고치고 있다. 고쳐야 하면 멈추고 검증 세션에 알린다.
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 개인 기록의 글을 코드 · 주석 · 커밋에 쓰지 않는다.
