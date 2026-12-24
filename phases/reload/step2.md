# Step 2: stage-reread-hook

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/reload-2026-12-24/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 ~ AC-13 · AC-26
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「불변 규칙」의 R-1 ~ R-5 · R-9 · 「코드 지도」의 `stage_reread.py` · `stage-reread.sh` · `hooks.json` · 「상세 설계」의 「새 훅 본체 (`stage_reread.py`)」 · 「막힘 글」 · 「껍데기 (`stage-reread.sh`)」
- docs/plans/reload-2026-12-24/ADR.md: ADR-119 지금 단계를 무엇으로 아나
- docs/plans/reload-2026-12-24/ARCHITECTURE.md: 「ADR 문턱을 넘지 않은 기술 결정」의 「압축 뒤에 단계가 바뀌었을 때」 · 「구현 세션」 · 「서브에이전트」 · 「`sdd` 밖 세션과 지휘」 · 「막힘 글」 줄
- docs/hook-authoring.md (통째로)
- plugins/claude-harness/hooks/worktree-read-first.sh · plugins/claude-harness/hooks/lib/worktree_read_first.py (껍데기와 본체의 틀. 같은 꼴로 쓴다)
- plugins/claude-harness/hooks/lib/transcript_reads.py (step 1이 만든 것)
- plugins/claude-harness/hooks/lib/whole_read.py 의 `git_top` (작업 폴더의 git 최상위 찾기)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-13 · AC-26 — 마지막 압축 뒤에 지금 단계의 글을 통째로 읽지 않은 세션의 파일 수정과 커밋을 막는다
- tdd: false — 이 레포에는 테스트가 없다(ADR-072). 확인은 검증 세션이 먼저 커밋한 장면(`scripts/hook-scenes.py`)의 실행 출력으로 한다.

## 작업

- 새 파일 `plugins/claude-harness/hooks/lib/stage_reread.py`: 상수(`STAGE_DOCS` · `DOC_PATH` · `STAGE_LINE` · `IMPL_MARK`)와 `open_stage(path)` · `needed(path)` · `changes(tool, tool_input, cwd)` · `block(...)` · `main()`. 계약은 ARCHITECTURE 「새 훅 본체」 그대로다
- 판정은 하나다: 마지막 압축 뒤에 지금 단계의 글을 모두 통째로 읽었나. 압축이 없으면 통과다. 압축 때 어느 단계였는지는 보지 않는다
- `main`은 싼 것부터 본다: 서브에이전트 표시(`agent_id`) → 막을 호출인가 → 작업 폴더의 git 최상위에 `.claude/harness.json`이 있나 → 기록 → 판정. 하나라도 못 보면 종료 0이다(R-1)
- 막힘 글은 ARCHITECTURE 「막힘 글」의 다섯 줄을 글자대로 쓴다. 읽을 글의 절대 경로는 이 파일의 자리에서 푼다(`../../skills/sdd/references/<글>`의 realpath). 빠진 글만 낸다
- 읽은 기록이 늦게 적힐 수 있다. `worktree_read_first.unread`와 같은 다시 읽기(`transcript_reads`의 `RETRIES` · `WAIT`)를 쓴다
- 새 파일 `plugins/claude-harness/hooks/stage-reread.sh`: 머리 주석 여덟 줄(`docs/hook-authoring.md` 틀. ADR 번호는 ADR-119, 틀리는 방향은 덜 막기). 배경 사고 줄은 「단계 도중 압축된 세션이 단계 글을 다시 읽지 않고 고치고 커밋했다(지난 기록에서 35번 가운데 32번)」로 쓴다. 빠른 길 · 훅 기록 결과는 ARCHITECTURE 「껍데기」 그대로다. 훅 기록 상세는 본체 stdout 첫 줄이다
- `plugins/claude-harness/hooks/hooks.json`: PreToolUse의 `Bash` 묶음 끝과 `Write|Edit` 묶음 끝에 새 훅을 더한다
- 가린 샘플(대화 기록 한 줄씩. 값 · 경로는 가짜다):
  - 압축 줄: `{"type":"system","subtype":"compact_boundary","compactMetadata":{"trigger":"auto"}}`
  - 읽기 호출: `{"type":"assistant","message":{"role":"assistant","content":[{"type":"tool_use","id":"t1","name":"Read","input":{"file_path":"/x/plugins/cache/m/claude-harness/0.1.0/skills/sdd/references/review.md"}}]}}`
  - 읽기 결과: `{"type":"user","message":{"role":"user","content":[{"type":"tool_result","tool_use_id":"t1","content":"..."}]}}` (실패면 `"is_error":true`가 있다)
  - 단계 줄: `{"type":"assistant","message":{"role":"assistant","content":[{"type":"text","text":"단계 시작: 리뷰 · x"}]}}`
  - 첫 입력: `{"type":"user","message":{"role":"user","content":"/x/brief.md를 읽고 세션 역할: 구현으로 실행"}}` (content가 글자이거나 `[{"type":"text","text":…}]` 목록이다)
  - 세지 않는 줄: `{"type":"api-request-blob","message":{"role":"assistant","content":[…tool_use…]}}` · `"isSidechain":true`가 있는 줄
  - 훅 입력: `{"tool_name":"Edit","tool_input":{"file_path":"/r/a.py"},"cwd":"/r","session_id":"s-0001","transcript_path":"/t/s.jsonl"}` · 서브에이전트면 `"agent_id":"a1","agent_type":"general-purpose"`가 더 있다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0 — 검증 세션이 돌린다. 검증 세션이 더한 `srr-` 장면이 모두 통과한다. 단계 끝 줄이 압축 앞에 있는 기록과 압축 뒤에 있는 기록의 장면이 둘 다 있다
- 압축이 없는 큰 기록(검증 세션이 장면에서 만든다)에서 0.3초 안에 끝난다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/plans/reload-2026-12-24/ARCHITECTURE.md`의 「경계·의존 방향」과 「불변 규칙」.
3. 결과는 검증 세션이 `phases/reload/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지. 이 레포에서 테스트 파일에 해당하는 것은 `scripts/hook-scenes.py`다. 구현 세션은 이 파일을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 커밋하기 전에 더한 줄에 사람 이름 · 개인 컴퓨터의 실제 경로가 없는지 본다. 이 레포는 공개돼 있다.
- 이 step만의 멈춤 조건: 명령 꼴 판정에 `worktree_session.pieces` · `identifier_check.git_sub` · `shared_commit.commands_only` 밖의 새 셸 해석이 필요해지면 만들지 않고 blocked로 알린다
