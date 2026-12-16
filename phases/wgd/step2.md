# Step 2: guard-bash

## 읽어야 할 파일

- CLAUDE.md, docs/wgd-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-064 결정 5 · 8 · 9가 이 step의 계약)
- docs/wgd-2026-12-17/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」 명령 조각 줄
- step 1이 만든 `plugins/claude-harness/hooks/lib/worktree_session.py` · `worktree_guard.py`
- `plugins/claude-harness/hooks/lib/identifier_check.py` 100-325행(`mask_quotes` · `_heredoc_delim` · `segments` · `words_of` · `strip_prefix` · `git_sub`). 가져다 쓰기만 하고 고치지 않는다
- 이 step 테스트: `hooks/tests/worktree-guard.sh`(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-3 · AC-4 · AC-5 · AC-8 · AC-9(Bash 쪽) — Bash 쓰기 꼴의 대상 판정

## 작업

- `worktree_session.py`에 명령 조각 함수를 더한다(step 4도 쓴다)
  - `pieces(cmd, cwd) -> list[Piece] | None`: `identifier_check.mask_quotes`로 가린 글에서 `&&` · `||` · `;` · `|` · `&` · 줄바꿈 자리를 찾아 조각으로 나눈다. `Piece`는 (기준 폴더, 낱말 목록, 리다이렉트 대상 목록, 뒤 구분자)
  - 낱말과 리다이렉트 대상은 가린 조각에서 자리를 잡고(따옴표 안 · `$(…)` · heredoc 본문은 가려져 있다), 그 자리의 원문을 `shlex`로 따옴표를 풀어 얻는다. 리다이렉트 연산자는 `>` · `>>` · `>|` · `&>` · 앞에 숫자가 붙은 꼴이다. `>&<숫자>`는 대상이 아니다. `<` · `<<` · `<<<` 뒤 낱말은 낱말 목록에서 뺀다
  - 앞말은 `identifier_check.strip_prefix`로 뗀다
  - 조각 낱말이 `cd <폴더>`이고 폴더를 풀 수 있으면 뒤 조각의 기준 폴더를 바꾼다. 풀 수 없으면 바꾸지 않는다
  - 원문의 `<<끝표시`(`<<-` · 따옴표 끝표시 포함, `<<<` 아님)마다 끝표시만 있는 줄이 원문 뒤에 없으면 None(그 명령은 판정하지 않는다 — 가림이 heredoc 본문을 못 가린 꼴, ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」)
- `worktree_guard.py`에 Bash 판정을 더한다
  - `pieces`가 None이면 종료 0
  - 조각마다 쓰기 대상을 모은다(ADR-064 결정 5): 리다이렉트 대상 · `tee` 파일 · `cp` · `mv` · `install` · `rsync`의 마지막 비옵션 인자(`-t <폴더>` · `--target-directory=<폴더>`면 그 폴더) · `ln`의 마지막 비옵션 인자(비옵션 인자가 둘 이상일 때) · `rm` · `rmdir` · `mkdir` · `touch` · `chmod` · `chown` · `truncate`의 비옵션 인자(`chmod` · `chown`은 첫 비옵션 인자 = 모드 · 주인을 뺀다) · `sed`에 `-i`(붙은 꼴 `-i.bak` · `-i ''` 포함)가 있으면 스크립트를 뺀 파일 인자 · `perl`에 `-i`가 든 옵션이 있으면 `-e` 값을 뺀 파일 인자
  - git: `git` 낱말 뒤 `-C <폴더>`(여럿이면 이어서)와 하위 명령을 읽는다. 하위 명령이 ARCHITECTURE 「ADR 문턱을 못 넘은 기술 결정」의 git 쓰기 목록에 있고, `-C` 폴더(없으면 조각 기준 폴더)가 안 폴더 · 예외 폴더 밖이면 막는다. `git worktree …`는 판정하지 않는다
  - 대상은 `resolve(낱말, 조각 기준 폴더)`로 푼다. None(풀 수 없음)이면 그 대상은 건너뛴다. `/dev/` 아래 · 예외 폴더 · 안 폴더면 통과
  - 밖 대상이 하나라도 있으면 step 1과 같은 알림(첫 대상 경로) · stdout 종류(`redirect` · `tee` · `copy` · `remove` · `sed-i` · `git`) · 종료 2
  - 읽기 명령(`cat` · `grep` · `ls` · `git -C <밖> log` 등)은 판정하지 않는다
- 가린 샘플(Bash 훅 입력 꼴):

  ```json
  {"session_id":"00000000-0000-0000-0000-000000000000","cwd":"/tmp/fake/repo-wt","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"gh pr create --title t --body \"$(cat <<'EOF'\n본문 → /tmp/fake/repo/a.md\nEOF\n)\"","description":"x"}}
  ```

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `wg-bash-redirect-inside-pass`
  - 비정상 입력: `wg-bash-unresolvable-pass` · `wg-bash-heredoc-body-pass` · `wg-bash-unclosed-heredoc-pass`
  - 실패 경로: `wg-bash-redirect-outside-block` · `wg-bash-cp-outside-block` · `wg-bash-git-c-commit-block` · `wg-bash-cd-then-write-block`
  - 상태 전이: `wg-bash-read-outside-pass` · `wg-bash-worktree-add-pass` · `wg-bash-git-c-sibling-pass`
  - (강의 사례 통과 장면, 지휘 전달) `wg-bash-commit-message-path-pass`
  - (판정 때 재현한 오탐, 재판정) `wg-bash-subshell-cd-scoped`: `( … )` 안의 `cd`는 닫는 괄호 뒤 조각의 기준 폴더를 바꾸지 않는다. 괄호 안 조각에는 적용된다
  - 동시성: 해당 없음: 상태를 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `identifier_check.py` 무변경 · 애매하면 통과 · 명령을 실행하지 않는다(문자열로만 읽는다).
3. 결과는 검증 세션이 `phases/wgd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- `identifier_check.py`를 고치지 않는다.
- 훅 안에서 명령을 실행하거나 `eval`하지 않는다(git 읽기 명령 `rev-parse` · `worktree list`만).
