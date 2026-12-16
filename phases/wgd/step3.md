# Step 3: whole-read-tool

## 읽어야 할 파일

- CLAUDE.md, docs/wgd-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-064 결정 1 · 2 · 6 · 7 · 8 · 9가 이 step의 계약)
- docs/wgd-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」 통째 읽기 줄
- step 1이 만든 `plugins/claude-harness/hooks/worktree-guard.sh`(입구 꼴을 그대로 따른다) · `lib/worktree_session.py`(`session_root` · `resolve`)
- `plugins/claude-harness/hooks/hooks.json`, `README.md` 훅 표 · 개수 줄, `hooks/tests/readme-index.sh`
- 이 step 테스트: `hooks/tests/whole-read.sh`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-10 · AC-11 · AC-12 · AC-14 · AC-15 · AC-16(통째 읽기 쪽) — Read 도구의 첫 일부 읽기 막기 · 통째 읽기 기록 · 크기 상한

## 작업

- 새 파일 `plugins/claude-harness/hooks/whole-read.sh` (PreToolUse 훅, `Read` · `Bash`). step 1 `worktree-guard.sh`와 같은 꼴: `hook_log_on_exit whole-read` · 워크트리 판별(아니면 `notworktree` · 종료 0 · 출력 없음) · python3 없음(`⚠️ whole-read: python3 없음 — 통째 읽기 훅이 꺼져 있습니다`) · 본체 `lib/whole_read.py` 호출 · 결과 기록
- 새 파일 `plugins/claude-harness/hooks/lib/whole_read.py`
  - 프롬프트 파일: `is_prompt_file(real_path) -> bool` — ADR-064 결정 6(이름 `SKILL.md`이고 두 단계 위 폴더 이름이 `skills`, 또는 `.md`이고 바로 위 폴더 이름이 `agents`). 실제 경로로 본다
  - 기록 파일: `${TMPDIR:-/tmp}/claude-harness-whole-read/<session_id>`. `session_id`가 `^[A-Za-z0-9_-]{1,128}$`가 아니면 기록을 읽지도 쓰지도 않고 통과(종료 0). 폴더가 없으면 만든다. 한 줄에 실제 경로 하나, 덧붙이기만 한다
  - Read: `tool_input.file_path`를 실제 경로로 푼다. 프롬프트 파일이 아니면 종료 0
    - `offset` · `limit`가 둘 다 없으면(값이 `null`이면 없는 것) 기록에 적고 종료 0
    - 있으면: 기록에 그 경로가 있거나 파일 크기가 ADR-064 결정 7의 바이트 값보다 크면 종료 0. 아니면 stderr 알림(ADR-064 결정 8의 통째 읽기 문구. 첫 줄 `🚫 차단됨: <파일 실제 경로>을 이 세션에서 통째로 읽기 전에 일부만 읽으려 한다`, 둘째 줄 안내) · stdout `read-partial` · 종료 2
    - 파일이 없으면 종료 0(Read가 알아서 실패한다)
  - `Bash`는 이 step에서는 통과(종료 0). step 4가 더한다
  - 바이트 값은 모듈 상수 하나로 둔다(실제 환경 step 실측으로 맞출 수 있게)
  - 예외는 잡아서 stderr 한 줄(`⚠️ whole-read 오류(<예외 종류>) — 통과시킨다`) · 종료 0
- `plugins/claude-harness/hooks/hooks.json`: PreToolUse `"matcher": "Bash"`의 `hooks` 끝에 `whole-read.sh`, 새 항목 `{"matcher": "Read", "hooks": [{"type": "command", "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/whole-read.sh\""}]}`
- `README.md`: 훅 표에 `whole-read` 한 줄(Read · Bash 전 · 막는 것 — 워크트리 세션이 스킬 · 에이전트 글을 그 세션에서 통째로 읽기 전에 줄 범위 · grep 등으로 일부만 읽기, 워크트리 세션에서만), 훅 개수 줄들, 36행 python3 안내, 131행 「모든 레포에서 도는 훅」
- 가린 샘플:

  ```json
  {"session_id":"00000000-0000-0000-0000-000000000000","cwd":"/tmp/fake/repo-wt","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"/tmp/fake/plugin/skills/demo/SKILL.md","offset":10,"limit":40}}
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `wr-whole-read-pass` · `wr-large-file-partial-pass` · `wr-notworktree-partial-pass`
  - 비정상 입력: `wr-non-prompt-partial-pass` · `wr-bad-session-id-pass`
  - 실패 경로: `wr-first-partial-block` · `wr-agent-file-partial-block`
  - 상태 전이: `wr-partial-after-whole-pass` · `wr-other-session-still-block`
  - 동시성: 해당 없음: 세션마다 기록 파일이 따로이고 덧붙이기만 한다
- `wr-hooks-json-registered`: hooks.json PreToolUse `Read` · `Bash`에 등록
- 기존 `readme-index` 테스트 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — 쓰는 곳은 기록 파일 · 훅 기록뿐 · 기록 경로가 임시 폴더 밖으로 못 나간다 · 애매하면 통과.
3. 결과는 검증 세션이 `phases/wgd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- 셸 스크립트의 `$(...)` 안에서 `case`를 쓰지 않는다.
- 대화 기록(`transcript_path`)을 읽지 않는다(ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」).
