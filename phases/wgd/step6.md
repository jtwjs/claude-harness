# Step 6: review-fix-1 (새 맥락 리뷰 1회차 수정)

## 읽어야 할 파일

- CLAUDE.md, docs/wgd-2026-12-17/ADR.md (ADR-064 결정 4 · 5 · 7이 이 step의 계약)
- step 1 · 2가 만든 `plugins/claude-harness/hooks/lib/worktree_guard.py` · `worktree_session.py`
- 이 step 테스트: `hooks/tests/worktree-guard.sh`(검증 세션이 커밋한다)

## 의도

새 맥락 `code-reviewer` 1회차가 재현한 실제 사용 오탐 두 종류를 고친다. 둘 다 정상 일을 막는 쪽이라 결정 7(애매하면 통과)과 반대다.

1. 🔴 플랜 모드 플랜 파일: Claude Code 플랜 모드는 `~/.claude/plans/<이름>.md`에 Write · Edit로 플랜을 쓴다. 지금은 예외 폴더에 없어 워크트리 세션에서 막힌다
2. 🟡 풀 수 없는 `cd`: 앞 조각에서 밖으로 `cd`한 뒤 `cd -` · `cd ~-` · `cd "$OLDPWD"` · `cd "$CLAUDE_PROJECT_DIR"`로 돌아오면, 지금은 기준 폴더를 밖 그대로 둬서 뒤의 상대 경로 쓰기를 막는다

## 작업

- `worktree_guard.py` `exempt_roots`: `HOME`이 있으면 `~/.claude/plans`를 예외 폴더에 더한다. `~/.claude`의 다른 곳(설정 · 플러그인 사본)은 그대로 막는다. `plansDirectory` 설정은 읽지 않는다(알려진 한계)
- `worktree_session.py` `pieces`: 조각 낱말이 `cd`인데 대상이 `-`이거나 `~-`이거나 `resolve()`가 None이면, 뒤 조각의 기준 폴더를 「모름」(None)으로 둔다
  - 기준 폴더가 「모름」인 조각에서는 상대 경로 대상(리다이렉트 · 쓰기 명령 인자 · `-C` 없는 git 쓰기)을 판정하지 않고 통과시킨다. 절대 경로 · `~/` 대상은 그대로 판정한다
  - 「모름」 뒤에 풀 수 있는 `cd <절대 경로>`가 오면 그 폴더가 다시 기준이 된다. 서브셸 괄호의 쌓기 · 되돌리기는 지금처럼 한다
  - `cd` 인자 없음(홈으로 감)은 지금처럼 따르지 않는다
- 구현 방법은 자유다. `Piece.base`가 None일 수 있게 하면 `worktree_guard.check_bash`의 `outside()`가 그 경우를 다뤄야 한다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 새 입력 경계 없음
  - 비정상 입력: `wg-bash-unresolvable-cd-pass`(풀 수 없는 `cd` 네 꼴 뒤 상대 경로 쓰기 → 종료 0)
  - 실패 경로: `wg-bash-unresolvable-cd-abs-block`(풀 수 없는 `cd` 뒤라도 본 클론 절대 경로 쓰기 → 종료 2)
  - 상태 전이: `wg-plan-file-pass`(Write · Edit `~/.claude/plans/x.md` → 종료 0, 같은 세션 `~/.claude/settings.json`은 여전히 2)
  - 동시성: 해당 없음: 상태를 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `identifier_check.py` 무변경 · 애매하면 통과 · 명령을 실행하지 않는다.
3. 결과는 검증 세션이 `phases/wgd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다.
- 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다(공개 레포).
- `identifier_check.py`를 고치지 않는다.
- 리뷰의 🟢 제안(주석 해석 · `touch -r` · `perl -I` · `sudo` · 링크 지우기)은 고치지 않는다. PR에 알려진 한계로 적는다.
- 지나가며 보인 `worktree_session.py` 1행 docstring의 `whole_read.py` 언급(통째 읽기 보류로 없는 파일)은 지운다.
