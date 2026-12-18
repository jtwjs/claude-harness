# Step 4: measure-after-real

`kind: "measure"` · `tdd: false` — 바꿀 파일이 없다. 실제 환경 step을 겸한다(리뷰 앞 마지막 step). 검증 세션이 돈다.

## 읽어야 할 파일

- docs/tsh-2026-12-18/DESIGN-DOC.md 「가설」(before 값과 재는 법) · PRD.md 「왜」

## 의도

- 채우는 수용 조건: AC-9 — after를 before와 같은 꼴로 재 나란히 보고한다. 끝 기준 1 · 2를 실제 레포에서 한 번 더 본다

## 작업

1. 전체 1회: 트랙 worktree에서 `bash hooks/test.sh`를 `/usr/bin/time -p`로 1회 잰다. before: 174.7초 · 586 통과
2. 단계 판정 1회(표 줄 하나 고침): before와 같은 꼴(브랜치 시작점 다음 커밋이 표 줄 하나만 고침)로 잰다. 트랙 머리를 스크래치 폴더에 `git clone`하고, 그 clone 안에서만 `origin/main`을 트랙 머리로 옮긴다(`git update-ref refs/remotes/origin/main HEAD`). 표의 `plugins/claude-harness/hooks/lib/identifier_check.py` 줄 묶음에 테스트 파일 하나(`tests/hook-log-all.sh`, before와 같음)를 더해 커밋한 뒤 `python3 plugins/claude-harness/skills/sdd/scripts/tests_pass.py`를 `/usr/bin/time -p`로 1회 잰다. 고른 묶음 줄(`[부분 실행] … →`)을 같이 남긴다. before: 177.1초(전부). clone은 지운다
   - 트랙 worktree에서 분리한 임시 worktree로 재지 않는다. 그 브랜치 시작점은 지금 main이라 이 트랙이 바꾼 `test_pick.py`가 범위에 들어 전부를 고른다
3. 같은 커밋 두 번째 판정(실제 환경): 깨끗한 트랙 worktree에서 `tests_pass.py`를 두 번 부르고, 두 번째의 출력 첫 줄과 걸린 시간을 남긴다
4. 결과를 `summary`에 명령(백틱)과 숫자로 적는다. 각 1회 잼이라고 적는다

## Acceptance Criteria

- 2의 고른 묶음이 고친 줄의 묶음뿐이다(끝 기준 1의 실제 확인)
- 3의 두 번째 판정이 「이미 통과」 한 줄로 끝난다(끝 기준 2의 실제 확인)

## 검증 절차

1. 검증 세션이 위 명령을 돌린다.
2. 결과는 `phases/tsh/index.json`의 이 step `summary`에 적는다.

## 금지사항

- 레포 파일을 고치지 않는다(임시 worktree의 커밋은 지운다).
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다.
