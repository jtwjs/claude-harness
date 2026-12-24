# Step 2: session-lib-and-guard

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-6 ~ AC-10 · AC-22 ~ AC-25 · AC-32 ~ AC-34 · AC-46 ~ AC-49 · AC-54
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-4 · R-7 · R-10 · 「코드 지도」의 `hooks/lib/worktree_session.py` · `hooks/lib/worktree_guard.py` 행 · 「상세 설계」의 「워크트리의 종류를 가리는 법」 · 「밖에 쓰기(`worktree-guard`)」 · 「요청 하나 따라가기」
- docs/plans/wkt-2026-12-24/ADR.md: ADR-117 「결정할 것」의 1 · 2행과 「결정」
- 하네스 레포 docs/hook-authoring.md (통째로. 훅을 만들거나 고치기 전에 읽는다)
- plugins/claude-harness/hooks/hooks.json
- plugins/claude-harness/hooks/worktree-guard.sh
- plugins/claude-harness/hooks/lib/worktree_guard.py
- plugins/claude-harness/hooks/lib/worktree_session.py
- plugins/claude-harness/skills/conductor/scripts/tracks_status.py: `overlaps` 함수와 파일 머리글
- plugins/claude-harness/hooks/commit-sweep.sh 와 그것이 부르는 `hooks/lib/` 파일(안 폴더 함수를 같이 쓴다)

## 의도

- 채우는 수용 조건: AC-6 · 7 · 8 · 9 · 22 · 23 · 24 · 25 · 32 · 33 · 34 · 46 · 47 · 48 · 49 · 54. 가드의 안 폴더를 좁히고 변수를 푼다. AC-10(표본)은 step 6이 잰다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- `hooks/lib/worktree_session.py`
  - 안 폴더(`inside_roots`가 내는 것)를 자기 워크트리와 자기 phase 워크트리로 좁힌다. phase 워크트리는 브랜치가 세션 워크트리의 브랜치 `B`에 대해 `B--`로 시작하는 워크트리다. `-`가 하나만 붙은 브랜치(같은 역할의 다른 PR 브랜치 `…-<PR 주제>`)의 워크트리는 밖이다. 세션 워크트리에 브랜치가 없으면 자기 워크트리만이다. 이 함수를 쓰는 쓰기 도구 판정과 통째 담기 훅은 따로 고치지 않아도 같이 좁아져야 한다. 부르는 곳을 grep으로 다 찾아 깨지는 곳이 없는지 본다
  - 예외 폴더: 홈의 `.claude/jobs/<작업>/tmp` 아래는 밖이어도 통과시킨다(셸 명령과 쓰기 도구 둘 다). `.claude`의 다른 자리는 예외가 아니다
  - 워크트리 종류와 `shared` 판정 함수를 둔다(step 4의 훅이 쓴다). 규칙은 ARCHITECTURE 「워크트리의 종류를 가리는 법」 그대로다
  - 변수 풀기: ARCHITECTURE 「밖에 쓰기」의 「변수 풀기」와 `HOME` 줄 그대로다. 대입으로 보는 것은 명령 조각 하나가 통째로 `이름=값`인 것뿐이다. 그 밖의 꼴로 값을 받은 이름은 호출 끝까지 「모름」이고, 「모름」인 변수가 든 낱말은 지금처럼 판정하지 않는다
- `hooks/lib/worktree_guard.py`
  - `git stash`의 하위 명령 `list` · `show`는 쓰기로 보지 않는다. `push` · `pop` · `apply` · `drop` · 하위 명령 없는 `git stash`는 지금처럼 쓰기다
  - 거절문: `[worktree-guard]`로 시작한다. 여전히 되는 것(밖 폴더 읽기 · 자기 phase 워크트리 쓰기)을 쓴다. `shared`나 다른 트랙의 워크트리에 쓰려다 막힌 때에는 「공유 파일은 `shared`에서 고친다. 남의 폴더는 지휘에 부탁한다」를, 한 호출에서 워크트리를 만들고 거기에 쓴 때에는 「만들기와 쓰기를 호출 둘로 나눠 다시 부른다」를 더한다
- `skills/conductor/scripts/tracks_status.py`: 겹침 판정에서 phase worktree를 그 트랙에 묶는 한 줄을 `--`로 고친다(`b.startswith(o + "-")`가 든 줄). 그 함수의 설명 글과 파일 머리글의 `<트랙 브랜치>-<phase>`도 새 꼴로 맞춘다. 이 파일의 다른 줄은 고치지 않는다
- `worktree-guard.sh`는 본 클론에서 python3을 띄우지 않는 지금 동작을 그대로 둔다(R-4)
- 막는 범위를 ADR-117 「결정」보다 넓히지 않는다(R-1). 넓어지는 곳이 보이면 구현하지 않고 검증 세션에 알린다
- 고정할 규칙(이 레포 `.claude/rules/non-obvious-patterns.md`에서 그대로)
  - 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.」 대신 `awk`를 쓴다
  - 「경로를 판정하는 가드에서 지금 폴더를 풀 수 없으면 앞 값을 이어 쓰지 않고 「모름」으로 둔다.」
  - 「「이 명령이 push인가」처럼 명령이 하는 일로 막는 훅은 셸 명령을 풀어 읽어 맞히지 않는다. 정해진 글자가 보이는지만 본다.」
- 훅 기록에는 결과와 걸린 종류만 남긴다. 명령 원문 · 파일 내용은 남기지 않는다. 훅 기록을 쓰는 법은 `worktree-guard.sh`가 쓰는 법을 따른다
- 거절문은 `[훅 이름]`으로 시작하고 「여전히 되는 것」을 쓴다(하네스 레포 `docs/hook-authoring.md`)
- 훅은 표준 라이브러리만 쓰고, 훅 자신이 오류를 내면 통과시킨다(R-2 · R-3)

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
