# Step 4: whole-read-bash

## 읽어야 할 파일

- CLAUDE.md, docs/wgd-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-064 결정 6 · 7 · 8 · 9가 이 step의 계약)
- docs/wgd-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」 Bash 일부 읽기 줄
- step 2가 만든 `worktree_session.pieces` · step 3이 만든 `whole_read.py`
- 이 step 테스트: `hooks/tests/whole-read.sh`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-13 — Bash 일부 읽기 명령의 첫 일부 읽기 막기 · `cat` 통째 읽기 기록

## 작업

- `whole_read.py`에 Bash 판정을 더한다
  - `worktree_session.pieces(command, cwd)`가 None이면 종료 0
  - 조각마다 첫 낱말(앞말 뗀 뒤)로 가른다
    - `grep` · `egrep` · `fgrep` · `rg` · `head` · `tail`, 또는 `sed`이고 `-n`(묶은 꼴 `-ne` 등 포함)이 있으면: 일부 읽기 조각
    - `cat`: 뒤 구분자가 `|`면 일부 읽기 조각, 아니면 통째 읽기 조각
    - 그 밖: 판정하지 않는다
  - 조각의 비옵션 낱말마다 `resolve(낱말, 조각 기준 폴더)`로 풀어, 있는 파일이고 프롬프트 파일인 것을 모은다(패턴 낱말은 파일이 아니라서 저절로 빠진다)
  - 통째 읽기 조각의 프롬프트 파일은 기록에 적는다
  - 일부 읽기 조각의 프롬프트 파일 중 기록에 없고 ADR-064 결정 7의 바이트 값 이하인 것이 있으면 step 3과 같은 알림(첫 파일) · stdout `bash-partial` · 종료 2. 같은 명령의 앞 조각이 통째 읽기로 적은 파일은 기록에 있는 것으로 본다
  - 폴더 통째 `grep -r`처럼 프롬프트 파일을 낱말로 가리키지 않으면 판정하지 않는다
- 가린 샘플:

  ```json
  {"session_id":"00000000-0000-0000-0000-000000000000","cwd":"/tmp/fake/repo-wt","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"grep -n '멈출 조건' /tmp/fake/plugin/skills/demo/SKILL.md","description":"x"}}
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `wr-bash-grep-dir-pass`
  - 비정상 입력: `wr-bash-mention-in-text-pass`
  - 실패 경로: `wr-bash-grep-first-block` · `wr-bash-cat-pipe-head-block`
  - 상태 전이: `wr-bash-cat-then-grep-pass`
  - 동시성: 해당 없음: step 3과 같다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다.
2. 아키텍처 체크리스트 대조 — 명령을 실행하지 않는다 · 애매하면 통과.
3. 결과는 검증 세션이 `phases/wgd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- `identifier_check.py`를 고치지 않는다. 훅 안에서 명령을 실행하지 않는다.
