# Step 1: guard-write-tool

## 읽어야 할 파일

- CLAUDE.md, docs/wgd-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-064 결정 1 · 2 · 3 · 4 · 8 · 9가 이 step의 계약)
- docs/wgd-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- `plugins/claude-harness/hooks/identifier-check.sh`(입구 꼴: `hook_log_on_exit` · python3 없음 처리 · 표준 입력을 본체에 넘기고 종료 코드 돌려주기)
- `plugins/claude-harness/hooks/lib/hook-log.sh`(`HOOK_RESULT` · `HOOK_DETAIL`)
- `plugins/claude-harness/hooks/hooks.json`
- `README.md` 36행 · 48행 · 93-100행(훅 표) · 131-134행, `hooks/tests/readme-index.sh`(README 훅 개수 = hooks.json 고유 스크립트 수를 단언)
- 이 step 테스트: `hooks/tests/worktree-guard.sh`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-6 · AC-7 · AC-9(Write 쪽) · AC-16(가드 쪽) — 워크트리 세션 판별과 Write · Edit 대상 판정. Bash 쓰기 꼴은 step 2

## 작업

- 새 파일 `plugins/claude-harness/hooks/worktree-guard.sh` (PreToolUse 훅, `Write|Edit` · `Bash`)
  - `set -uo pipefail`, `lib/hook-log.sh`를 source하고 `hook_log_on_exit worktree-guard`
  - 기준 폴더 = `${CLAUDE_PROJECT_DIR:-$PWD}`. `git -C <기준> rev-parse --path-format=absolute --git-dir --git-common-dir`가 실패하거나 두 줄이 같으면 python을 띄우지 않고 `HOOK_RESULT=notworktree; exit 0`, 출력 없음(ADR-064 결정 2)
  - 워크트리 세션인데 python3이 없으면 stderr 한 줄(`⚠️ worktree-guard: python3 없음 — 워크트리 경계 가드가 꺼져 있습니다`) · `HOOK_RESULT=nopython; exit 0`
  - 그 밖에는 표준 입력을 그대로 `python3 "$(dirname "${BASH_SOURCE[0]}")/lib/worktree_guard.py"`에 넘긴다. 본체 stdout 첫 줄은 걸린 종류(기록용), 종료 코드는 그대로 돌려준다. 0이면 `pass`, 2면 `blocked` · `HOOK_DETAIL=<종류>`, 그 밖이면 `error` · 종료 0(ADR-064 결정 9)
- 새 파일 `plugins/claude-harness/hooks/lib/worktree_session.py` (표준 라이브러리만. step 2 · 3 · 4가 더 쓴다)
  - `session_root(data) -> str | None`: 기준 폴더(`CLAUDE_PROJECT_DIR` 환경 변수, 없으면 입력 `cwd`, 없으면 현재 폴더)가 링크된 워크트리면 그 워크트리 꼭대기 실제 경로, 아니면 None
  - `inside_roots(root) -> list[str]`: `root` + `git -C root worktree list --porcelain`의 둘째 `worktree` 항목부터(첫 항목 = 본 클론은 뺀다), 모두 실제 경로(ADR-064 결정 3)
  - `resolve(path, base) -> str | None`: `~` 펼침 → `base` 기준 이음 → `os.path.normpath` → `os.path.realpath`. 낱말에 `$` · 백틱이 있으면 None
  - `under(path, roots) -> bool`: 실제 경로가 roots 중 하나와 같거나 그 아래(`root + os.sep`로 시작)
- 새 파일 `plugins/claude-harness/hooks/lib/worktree_guard.py`
  - 입력: 표준 입력 훅 JSON(아래 가린 샘플). `tool_name`이 `Write` · `Edit`면 `tool_input.file_path`를 판정한다. `Bash`는 이 step에서는 통과(종료 0)
  - 예외 폴더: ADR-064 결정 4. 비교는 실제 경로로 한다(`/tmp` → `/private/tmp` 같은 기호 링크를 푼다). `$TMPDIR`이 비었으면 그 줄은 뺀다. `~`는 `HOME` 환경 변수다
  - 테스트 자리: 고정 임시 폴더 넷(`/tmp` · `/private/tmp` · `/var/folders` · `/private/var/folders`)은 환경 변수 `CLAUDE_WORKTREE_GUARD_TEMP`가 있으면 그 값(`:`로 나눈 목록)으로 바꾼다. 테스트 픽스처가 macOS 임시 폴더 안에 생겨서 필요하다. `$TMPDIR` · `/dev` · `~` 두 폴더는 이 값과 상관없이 늘 예외다. 이 값은 훅 프로세스 환경이라 AI의 Bash 명령으로 바뀌지 않는다
  - 대상이 안 폴더 아래 또는 예외 폴더 아래면 종료 0. 아니면 stderr 알림(ADR-064 결정 8의 가드 문구. 첫 줄 `🚫 차단됨: 워크트리 밖에 쓰려 한다 — <대상 실제 경로>`, 둘째 줄에 세션 워크트리 경로, 셋째 줄 안내) · stdout `write-tool` · 종료 2
  - `file_path`가 없거나 비었으면 종료 0. 예외는 잡아서 stderr 한 줄(`⚠️ worktree-guard 오류(<예외 종류>) — 통과시킨다`) · 종료 0(ADR-064 결정 9)
- `plugins/claude-harness/hooks/hooks.json`: PreToolUse `"matcher": "Bash"`의 `hooks` 끝에, `"matcher": "Write|Edit"`의 `hooks` 끝에 각각 `{"type": "command", "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/worktree-guard.sh\""}`
- `README.md`: 훅 표에 `worktree-guard` 한 줄(Write · Edit · Bash 전 · 막는 것 — 워크트리 세션이 그 워크트리 밖(같은 레포 다른 워크트리 · 임시 폴더 · `~/.claude/projects` · 하네스 데이터 폴더는 안)에 쓰기, 워크트리 세션에서만), `<summary>`와 48행 훅 개수, 36행 python3 안내, 131행 「모든 레포에서 도는 훅」에 `worktree-guard`(워크트리 세션에서만). 개수는 `hooks/tests/readme-index.sh`가 세는 법에 맞춘다
- `hooks/test-map.tsv`는 검증 세션이 테스트 커밋에 넣는다. 고치지 않는다
- 가린 샘플(훅 입력 꼴):

  ```json
  {"session_id":"00000000-0000-0000-0000-000000000000","transcript_path":"/tmp/fake/transcript.jsonl","cwd":"/tmp/fake/repo-wt","permission_mode":"default","hook_event_name":"PreToolUse","tool_name":"Write","tool_input":{"file_path":"/tmp/fake/repo/a.txt","content":"x"}}
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 레포 `verify`에 typecheck · lint · build는 없다
- 엣지 5축:
  - 빈 값·경계: `wg-write-inside-pass` · `wg-notworktree-main-clone-pass` · `wg-notworktree-nogit-pass`
  - 비정상 입력: `wg-exempt-paths-pass` · `wg-claude-settings-block`
  - 실패 경로: `wg-write-main-clone-block` · `wg-dotdot-outside-block`
  - 상태 전이: `wg-sibling-worktree-pass`
  - 동시성: 해당 없음: 가드는 상태를 쓰지 않고 호출마다 git으로 새로 읽는다
- `wg-hooks-json-registered`: hooks.json PreToolUse `Bash` · `Write|Edit`에 등록
- 기존 `readme-index` 테스트 통과(README 훅 개수)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/wgd-2026-12-17/ARCHITECTURE.md` 경계(개발 쪽 파일을 부르지 않는다 · 쓰는 곳은 훅 기록뿐) · 불변 규칙(워크트리 세션이 아니면 python3을 띄우지 않는다 · 애매하면 통과 · 훅 기록에 경로 원문 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wgd/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- 셸 스크립트의 `$(...)` 안에서 `case`를 쓰지 않는다(레포 규칙, macOS bash 3.2).
- `identifier_check.py`를 고치지 않는다(ARCHITECTURE 「경계 · 의존 방향」).
- 명령 안 우회 접두어(환경 변수 · 주석 표시 등)를 만들지 않는다(ADR-064 결정 8).
