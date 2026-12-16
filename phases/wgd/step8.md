# Step 8: control-keywords (셸 제어 구조 뒤 명령)

## 읽어야 할 파일

- docs/wgd-2026-12-17/ADR.md (ADR-064 결정 5가 이 step의 계약)
- `plugins/claude-harness/hooks/lib/worktree_session.py` `pieces` · `worktree_guard.py` `write_targets`
- 이 step 테스트: `hooks/tests/worktree-guard.sh`(검증 세션이 커밋한다)

## 의도

step 7 판정 뒤 검증 세션이 찾은 샘(지휘가 전한 강의 가드의 제어 구조 처리에서 착안). 조각 첫 낱말이 셸 예약어면 그 뒤 명령을 못 골라, 결정 5의 쓰기 꼴이 통과한다.

- `if true; then rm <본 클론>/x; fi` → 지금 종료 0 (`then` 뒤)
- `for f in a b; do cp $f <본 클론>/; done` → 지금 종료 0 (`do` 뒤)
- `! rm <본 클론>/x` → 지금 종료 0
- `case x in x) rm <본 클론>/z ;; esac` → 지금 종료 0 (패턴 뒤)

리다이렉트는 첫 낱말과 상관없이 이미 판정된다.

## 작업

- 조각 낱말에서 쓰기 명령을 고르기 전에 앞의 셸 예약어를 뗀다: `if` · `then` · `else` · `elif` · `do` · `while` · `until` · `!` · `{`. 뗀 뒤 남은 낱말이 명령이다(`if rm x` 꼴도 `rm`이 명령)
- `for` · `select`로 시작하는 조각은 쓰기 명령을 판정하지 않는다(변수 · 목록이다). 리다이렉트는 그대로 판정한다
- `case`로 시작하는 조각은 `in` 뒤 첫 `)`로 끝나는 낱말(패턴)까지 떼고 남은 낱말을 명령으로 본다. `;;` 뒤 조각의 첫 낱말이 `)`로 끝나면(다음 패턴) 그 낱말을 뗀다
- `cd` 추적도 예약어를 뗀 낱말로 한다(`then cd <밖>` 뒤 조각의 기준 폴더)
- 떼는 곳은 `pieces`(Piece.words) 또는 `write_targets` 앞 중 구현 세션이 고른다. `git_sub`에 넘기는 낱말도 뗀 낱말이어야 한다

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 새 입력 경계 없음
  - 비정상 입력: `wg-bash-for-list-pass`(`for f in <본 클론>/a <본 클론>/b; do echo $f; done` → 종료 0, 목록은 쓰기가 아님)
  - 실패 경로: `wg-bash-control-keywords-block`(`then` · `do` · `!` · `case` 패턴 뒤 쓰기 명령 네 꼴 → 종료 2)
  - 상태 전이: `wg-bash-then-cd-block`(`if true; then cd <본 클론>; fi; echo x > a.txt` 꼴은 기준 폴더를 따른다 → 종료 2)
  - 동시성: 해당 없음: 상태를 쓰지 않는다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. `identifier_check.py` 무변경 · 명령을 실행하지 않는다.
3. 결과는 검증 세션이 `phases/wgd/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- `~/.claude` 아래를 읽지 않는다. 실제 사람 이름 · 개인 컴퓨터 경로를 코드 · 주석 · 커밋 메시지에 쓰지 않는다.
