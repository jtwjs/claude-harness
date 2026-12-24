# Step 3: read-first-hook

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/wkt-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-5 · AC-29 · AC-30 · AC-35 · AC-36 · AC-50
- docs/plans/wkt-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-4 · R-10 · 「코드 지도」의 `hooks/worktree-read-first.sh` · `hooks/hooks.json` 행 · 「상세 설계」의 「읽지 않고 열기(`worktree-read-first`)」
- docs/plans/wkt-2026-12-24/ADR.md: ADR-116 「결정할 것」의 2행 · 「훅 작성 기준의 예외」
- phases/wkt-hooks/index.json 의 step 1 `summary`(다시 읽어 볼 횟수와 기다림의 값 · 기록 줄의 꼴)
- 하네스 레포 docs/hook-authoring.md (통째로. 훅을 만들거나 고치기 전에 읽는다)
- plugins/claude-harness/hooks/hooks.json
- plugins/claude-harness/hooks/worktree-guard.sh
- plugins/claude-harness/hooks/lib/worktree_guard.py
- plugins/claude-harness/hooks/lib/worktree_session.py
- plugins/claude-harness/hooks/whole-read.sh · plugins/claude-harness/hooks/lib/whole_read.py(「통째로 읽었나」의 판정을 같이 쓴다)
- plugins/claude-harness/hooks/lib/identifier_check.py(따옴표와 heredoc 안을 가리는 `mask_quotes`)

## 의도

- 채우는 수용 조건: AC-1 · 2 · 3 · 4 · 5 · 29 · 30 · 35 · 36 · 50. 한 장을 읽지 않은 세션의 워크트리 만들기를 막는다
- `tdd: false`: 이 레포는 테스트를 두지 않는다(ADR-072). 수용 조건은 검증 세션이 장면으로 돌려 확인한다

## 작업

- 새 파일 `hooks/worktree-read-first.sh`와 `hooks/lib/worktree_read_first.py`, `hooks/hooks.json`에 Bash의 PreToolUse로 등록한다. 본 클론과 지휘 세션에도 건다
- 셸 쪽은 명령에 `worktree`라는 글자가 없으면 python3을 띄우지 않고 끝낸다(R-4)
- 판정은 ARCHITECTURE 「읽지 않고 열기」의 줄 그대로다: 보는 명령 · 읽음으로 세는 것 · 압축 경계 · 못 읽음과 안 읽음 · 뒤늦게 적히는 기록 · 거절문 · 긴 기록은 끝에서부터 읽기
- 가린 샘플(값은 가짜다. 대화 기록은 한 줄에 JSON 하나다)
  - 압축 경계: `{"type":"system","subtype":"compact_boundary"}`
  - 읽기 도구 호출: `{"type":"assistant","message":{"content":[{"type":"tool_use","id":"toolu_x1","name":"Read","input":{"file_path":"/p/claude-harness/9.9.9/docs/worktrees.md"}}]}}`
  - 그 결과: `{"type":"user","message":{"content":[{"type":"tool_result","tool_use_id":"toolu_x1","is_error":false}]}}`
  - 일부만 읽은 호출은 `input`에 `offset`이나 `limit`이 있다. 실제 꼴이 이 샘플과 다르다고 step 1의 `summary`가 적었으면 그쪽을 따른다
  - step 1이 잰 것: 성공한 결과 줄에는 `is_error`가 없거나 null이다. `is_error`가 참일 때만 실패로 본다. 압축 앞의 읽기 줄은 파일에 그대로 남으니 마지막 압축 경계 뒤만 센다. 서브에이전트의 훅도 부모의 `transcript_path`를 받고, 서브에이전트의 읽기는 그 파일에 없다. 메시지가 아닌 줄 종류가 섞여 있으니 모르는 줄은 건너뛴다
  - 다시 읽어 보기는 2번, 기다림은 0.15초다(step 1)
- 거절문에 한 마디를 더한다(지휘, 2026-12-24): 「서브에이전트가 읽은 것은 세지 않는다. 부모 세션이 이 글을 읽은 뒤 다시 부른다」. 막는 범위는 그대로다. 부모 세션이 한 장을 통째로 읽었으면 서브에이전트의 만들기도 통과한다(같은 파일을 본다)
  - 훅 입력: `{"tool_name":"Bash","tool_input":{"command":"git worktree add ../r-be -b feature/be-x"},"cwd":"/p/r","transcript_path":"/p/t.jsonl"}`
- 훅 머리 주석의 배경 사고 칸에는 「사용자가 훅으로 막기로 정함(2026-12-24)」을 쓴다(ADR-116의 예외)
- 훅의 전체 시간 제한 안에서 기다린다. 기다림과 횟수는 step 1의 값이다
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
