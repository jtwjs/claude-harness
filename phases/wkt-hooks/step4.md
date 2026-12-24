# Step 4: shared-commit-hook

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-11 · AC-12 · AC-19 · AC-26 ~ AC-28 · AC-37 · AC-38 · AC-43 ~ AC-45 · AC-53
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-4 · R-10 · 「코드 지도」의 `hooks/shared-commit.sh` · `skills/harness-init/SKILL.md` 행 · 「상세 설계」의 「공유 파일 커밋(`shared-commit`)」 · 「워크트리의 종류를 가리는 법」
- docs/plans/wkt-2026-12-24/ADR.md: ADR-116 「결정할 것」의 3행 · 「훅 작성 기준의 예외」
- 하네스 레포 docs/hook-authoring.md (통째로. 훅을 만들거나 고치기 전에 읽는다)
- plugins/claude-harness/hooks/hooks.json
- plugins/claude-harness/hooks/worktree-guard.sh
- plugins/claude-harness/hooks/lib/worktree_guard.py
- plugins/claude-harness/hooks/lib/worktree_session.py
- plugins/claude-harness/hooks/commit-sweep.sh 와 그 lib(커밋이 가는 폴더를 `cd` · `git -C`로 따라가는 법 · `git commit`을 가리는 법)
- plugins/claude-harness/hooks/lib/whole_read.py 86~105줄(무늬 `*` · `**` · `?`를 읽는 법)
- plugins/claude-harness/skills/harness-init/SKILL.md (통째로. 인터뷰 줄의 자리)

## 의도

- 채우는 수용 조건: AC-11 · 12 · 19 · 26 · 27 · 28 · 37 · 38 · 43 · 44 · 45 · 53. `shared`가 아닌 워크트리에서 공유 파일이 담긴 커밋을 막는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- 새 파일 `hooks/shared-commit.sh`와 `hooks/lib/shared_commit.py`, `hooks/hooks.json`에 Bash의 PreToolUse로 등록한다. 워크트리에서 연 세션에만 건다. 본 클론에서는 python3을 띄우지 않는다(R-4)
- 판정은 ARCHITECTURE 「공유 파일 커밋」의 줄 그대로다: 목록 · 보는 것 · 경로 인자는 git에 넘겨 풀기 · 어느 워크트리로 보나 · 통과시키는 때 · 지나치게 막는 꼴 · 거절문
- 무늬 읽기는 `whole_read.py`의 함수를 같이 쓴다. 다른 점은 하나다: 틀린 항목(절대 경로 · `..` · 문자열이 아닌 값)은 그 항목만 버리고, 버렸다고 표준 오류에 한 줄 알리고, 남은 항목으로 판정한다
- `shared` 판정은 step 2가 `worktree_session.py`에 둔 함수를 쓴다
- 가린 샘플
  - 설정: `{"worktree":{"sharedPaths":["packages/contracts/**","db/migrations/*.sql"]}}`
  - 훅 입력: `{"tool_name":"Bash","tool_input":{"command":"git add db/migrations && git commit -m x"},"cwd":"/p/r-be"}`
- `skills/harness-init/SKILL.md`: 인터뷰에 공유 파일 목록을 묻는 줄을 더한다. 답은 `.claude/harness.json`의 `worktree.sharedPaths`에 적는다. DB가 있는 레포에서는 마이그레이션 경로를 목록에 넣자고 제안하고, 넣을지는 사용자가 정한다. 자리는 트랙 표를 채우는 인터뷰 단계다
- 훅 머리 주석의 배경 사고 칸에는 「사용자가 훅으로 막기로 정함(2026-12-24)」을 쓴다
- 고정할 규칙(이 레포 `.claude/rules/non-obvious-patterns.md`에서 그대로)
  - 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.」 대신 `awk`를 쓴다
  - 「경로를 판정하는 가드에서 지금 폴더를 풀 수 없으면 앞 값을 이어 쓰지 않고 「모름」으로 둔다.」
  - 「「이 명령이 push인가」처럼 명령이 하는 일로 막는 훅은 셸 명령을 풀어 읽어 맞히지 않는다. 정해진 글자가 보이는지만 본다.」
- 훅 기록에는 결과와 걸린 종류만 남긴다. 명령 원문 · 파일 내용은 남기지 않는다. 훅 기록을 쓰는 법은 `worktree-guard.sh`가 쓰는 법을 따른다
- 거절문은 `[훅 이름]`으로 시작하고 「여전히 되는 것」을 쓴다(하네스 레포 `docs/hook-authoring.md`)
- 훅은 표준 라이브러리만 쓰고, 훅 자신이 오류를 내면 통과시킨다(R-2 · R-3)
- `harness-init` 인터뷰에서 공유 파일 목록을 묻는 줄에 「API 계약 경로는 넣지 않는다(계약은 차례로 다룬다)」를 같이 적는다(사용자, 2026-12-24)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과(`.claude/harness.json`의 `verify.test`. 이 레포에는 타입 검사 · 빌드 명령이 없다)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다.
2. 아키텍처 체크리스트 대조: `docs/plans/wkt-2026-12-24/ARCHITECTURE.md`의 「경계와 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wkt-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일(`CLAUDE.md` · `.claude/rules/**` · `plugins/claude-harness/templates/.claude/rules/**` · 템플릿 스택 규칙 · 장부 틀 · `CLAUDE.md.tmpl`)은 고치지 않는다(R-8).
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지난 세션에서 본 명령의 원문을 파일과 커밋에 쓰지 않는다(R-7). 이 묶음이 어디서 온 생각인지도 쓰지 않는다. 우리 말로 이유만 쓴다.
- 테스트 파일을 새로 쓰지 않는다(R-6, 이 레포의 ADR-072).
