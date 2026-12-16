# Step 1: push-check

## 읽어야 할 파일

- CLAUDE.md, docs/idc-2026-12-16/{PRD,ARCHITECTURE,ADR}.md (ADR-061 결정 1 · 2 · 3 · 4 · 6 · 7 · 8이 이 step의 계약)
- docs/idc-2026-12-16/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」
- `plugins/claude-harness/hooks/block-dangerous-bash.sh` 1-25행(훅 입력 읽기 · python3 없음 처리 · `hook_log_on_exit` 꼴), 97-133행(레포 밖 사용자 파일 `gh-accounts.txt`를 환경 변수로 바꾸는 꼴)
- `plugins/claude-harness/hooks/lib/hook-log.sh`(`hook_log_on_exit` · `HOOK_RESULT` · `HOOK_DETAIL`)
- `plugins/claude-harness/hooks/hooks.json`
- `README.md` 36행 · 95-100행(훅 표) · 131-133행, `hooks/tests/readme-index.sh` 18-22행(README 훅 개수 = hooks.json 고유 스크립트 수를 단언)
- 이 step 테스트: `hooks/tests/identifier-check.sh`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-6 · AC-7 · AC-8 · AC-9 · AC-10 · AC-12(push 알림) · AC-13 — git push 출구와 훅 등록. gh 쓰기 출구는 step 2

## 작업

- 새 파일 `plugins/claude-harness/hooks/identifier-check.sh` (PreToolUse Bash 훅)
  - `set -uo pipefail`, `lib/hook-log.sh`를 source하고 `hook_log_on_exit identifier-check`
  - 목록 파일 경로 = `${CLAUDE_PRIVATE_WORDS:-$HOME/.claude/private-words.txt}`. 그 경로에 아무것도 없으면(`[ -e ]` 거짓) python을 띄우지 않고 `HOOK_RESULT=nolist; exit 0`, 출력 없음
  - python3이 없으면 stderr 한 줄(`⚠️ identifier-check: python3 없음 — 내보내기 전 식별자 검사가 꺼져 있습니다`) · `HOOK_RESULT=nopython; exit 0`
  - 그 밖에는 표준 입력을 그대로 `python3 "$(dirname "${BASH_SOURCE[0]}")/lib/identifier_check.py"`에 넘기고 종료 코드를 그대로 돌려준다. 결과: 0이면 `pass`, 2면 `blocked`. `HOOK_DETAIL`에는 걸린 개수만(낱말 원문 금지)
- 새 파일 `plugins/claude-harness/hooks/lib/identifier_check.py` (표준 라이브러리만, 다른 `hooks/lib/` 모듈을 import하지 않는다)
  - 입력: 표준 입력 JSON `{"tool_input": {"command": "<명령>"}, "cwd": "<폴더>"}`. `cwd`가 없으면 프로세스 현재 폴더
  - 목록 읽기: ADR-061 결정 2. 파일을 읽지 못하면(권한 · 디렉터리 · UTF-8 아님) stderr `🚫 차단됨: 목록 파일을 읽지 못했다(<경로>)` · 종료 2
  - 나가는 명령 고르기: ADR-061 결정 3. 이 step은 push 조각만 처리한다(step 2가 gh 쓰기를 더한다). 따옴표(`'…'` · `"…"`) 안 글자는 고르기에서 뺀다
  - push 범위 · 글 읽기: ADR-061 결정 4 · 설계서 「10. 상세 설계」 push 두 줄. `git -c core.quotePath=false log --no-renames --no-color -p` 를 쓴다(레포 규칙: 경로 판정에 `git diff` 기본값을 쓰지 않는다). 새 파일 경로는 `--- /dev/null` 다음 `+++ b/<경로>`. 더한 줄 번호는 hunk 머리 `@@ -a,b +N,M @@`의 N부터 센다(지운 줄 `-`는 세지 않는다)
  - 비교: ADR-061 결정 6(NFC · `casefold()` · 글자 포함, 홈 경로 뒤 글자 규칙)
  - 알림 · 종료: ADR-061 결정 7 · 8. 걸린 곳 한 줄 꼴 `- <커밋 7자> <자리> — <종류>`. 자리는 `<파일>:<줄>` · `<파일> (파일 경로)` · `커밋 메시지`. 종류는 `목록 <N>째 줄` · `홈 경로`. 20개까지, 넘으면 `… 외 K개`. 낱말 원문을 stderr에 쓰지 않는다
  - 예외는 잡아서 stderr 한 줄 · 종료 2
- `plugins/claude-harness/hooks/hooks.json`: PreToolUse `"matcher": "Bash"`의 `hooks` 배열 끝(기존 `block-dangerous-bash.sh` 뒤)에 `{"type": "command", "command": "bash \"${CLAUDE_PLUGIN_ROOT}/hooks/identifier-check.sh\""}`
- `README.md`(지휘 승인 2026-12-16, 소유 경로 밖): 훅 표에 `identifier-check` 한 줄(Bash 전 · 막는 것 — 내보낼 글(push할 커밋 · `gh` PR/이슈 본문)의 목록 낱말 · 홈 경로, `~/.claude/private-words.txt`가 있을 때만), `<summary>`의 훅 개수 +1, 36행 python3 안내의 훅 수 · 경고를 내는 훅 목록, 131행 「모든 레포에서 도는 훅」에 `identifier-check`(목록 파일이 있을 때만)
- `hooks/test-map.tsv`는 검증 세션이 테스트 커밋에 넣는다. 고치지 않는다
- 가린 샘플(훅 입력 꼴):

  ```json
  {"session_id":"00000000-0000-0000-0000-000000000000","transcript_path":"/tmp/fake/transcript.jsonl","cwd":"/tmp/fake/repo","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"git push -u origin HEAD","description":"Push branch"}}
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다. 이 레포 `verify`에 typecheck · lint · build는 없다
- 엣지 5축:
  - 빈 값·경계: `idc-list-missing-pass` · `idc-list-comment-only-home` · `idc-home-prefix-other-pass` · `idc-push-nothing-new`
  - 비정상 입력: `idc-list-unreadable-block` · `idc-not-outbound-pass` · `idc-push-quoted-not-selected`
  - 실패 경로: `idc-push-added-line` · `idc-push-commit-message` · `idc-push-no-word-in-stderr` · `idc-push-new-path` · `idc-nfd-word-block` · `idc-push-cd-dir`
  - 상태 전이: `idc-push-added-then-removed` · `idc-push-removed-line-pass`
  - 동시성: 해당 없음: 훅은 상태를 쓰지 않고 호출마다 새로 읽는다
- `idc-hooks-json-registered`: hooks.json PreToolUse Bash에 등록
- 기존 `readme-index` 테스트 통과(README 훅 개수)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. 타입 검사 · 린트 · 빌드는 돌려도 된다(`bash -n` · `python3 -m py_compile` 정도).
2. 아키텍처 체크리스트 대조 — `docs/idc-2026-12-16/ARCHITECTURE.md` 경계 규칙(개발 쪽 파일을 부르지 않는다 · 다른 lib 모듈 import 없음 · 쓰는 곳은 훅 기록뿐), 불변 규칙(목록 파일이 없으면 0.73.0과 같다 · 알림에 낱말 원문 없음 · 우회 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/idc/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 실제 목록 파일)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 회사 이름 · 홈 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포). 예시는 지어낸 낱말만.
- 셸 스크립트의 `$(...)` 안에서 `case`를 쓰지 않는다(레포 규칙, macOS bash 3.2).
- 명령 안 우회 접두어(환경 변수 · 주석 표시 등)를 만들지 않는다(ADR-061 결정 7).
