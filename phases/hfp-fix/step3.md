# Step 3: hidden-runners

## 읽어야 할 파일

- docs/hfp-2026-12-18/ADR.md 결정 2 · 결정 4
- plugins/claude-harness/hooks/block-dangerous-bash.sh 인라인 파이썬(`only_data_commands` · `CMD_SPLIT` · `HOOK_DIRS`)
- plugins/claude-harness/hooks/lib/identifier_check.py `no_table` 판정 · `PRINTF_V`

## 의도

- 새 맥락 리뷰 2회차(e1b39f4)의 🟡 넷. 모두 고치기 전 훅은 막던 위험 입력이 지금 통과한다. 결정 4 「목록 밖은 막는다」 · 결정 2 「못 풀면 막는다」 안에서 막는 쪽으로 고친다. 리뷰 3회차가 마지막이다

## 작업

- e1b39f4-1: 명령 자리를 나눌 때 백틱도 구분자로 본다(`$(`처럼). 인자 자리 `` "`. f`" `` 안 명령도 목록에 있어야 한다
- e1b39f4-2: 훅 자리 검사를 글자 `.git/`에서 경로 조각으로 넓힌다. 판단용 글 어디든 경로 조각 `.git` · `.githooks` · `.husky`(앞이 줄 처음 · 공백 · `/` · `=` · 따옴표, 뒤가 끝 · `/` · 공백 · 따옴표)이 있거나 `hooksPath` 글자가 있으면 비우지 않는다
- e1b39f4-3:
  - 명령 앞에 붙은 대입(`NAME=값 명령`)이 있으면 비우지 않는다. 대입만 있는 조각(`B=1 &&` · `B=1;`)은 그대로 허용한다
  - `gh`도 `git`처럼 하위 명령(옵션 아닌 첫 낱말)이 `pr` · `issue` · `api` · `release` · `repo` · `run` · `label` · `search`일 때만 목록이다. `alias` · `extension` 등은 목록 밖
- e1b39f4-4: 식별자 훅의 본문 변수 표를 안 푸는 조건(`no_table`)을 넓힌다. 원문 어디든 `source` · `.` 낱말이 명령으로 쓰일 수 있는 꼴(앞이 줄 처음 · 공백 · `;&|(){}` · 백틱 · 따옴표 · 역슬래시, 뒤가 공백 · 따옴표)로 있으면 표를 안 푼다(`then` · `do` · `builtin` 뒤 포함). `printf -vNAME`(붙은 꼴)도 못 푸는 이름으로 센다. 더 막는 쪽으로 틀린다
- yaml 「놓치는 꼴」 주석에 남는 꼴을 한 줄 적는다: 레포 설정으로 바꾼 다른 이름의 훅 폴더 · 목록 명령의 설정 파일(`~/.gitconfig` 등)이 이미 가진 실행 경로

## Acceptance Criteria

- `hd-backtick-arg-still-block` · `hd-hook-dir-still-block` · `hd-self-runner-still-block` · `hd-gh-data-sub-pass` · `idc-bodyvar-hidden-runner-block` 통과, 기존 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 `tests_unchanged.py e71b0bfe242a0e67f5f609132a5777b69e1cbc09` · `tests_pass.py`로 판정하고 리뷰 2회차 재현 스크립트로 main/new를 다시 본다

## 금지사항

- 테스트 파일을 고치지 않는다
- 목록을 넓히지 않는다(덜 막는 쪽 변경 금지)
