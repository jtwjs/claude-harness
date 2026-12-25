# Step 3: one-danger-body

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-hook-slim-2026-12-26/PRD.md: 「무엇을」 · 「수용 조건」의 AC-1 · AC-2 · AC-3 · AC-17 · AC-18 · 「결정」
- docs/plans/plugin-hook-slim-2026-12-26/ARCHITECTURE.md: 「불변 규칙」의 R-1 · R-2 · R-3 · R-4 · R-8 · 「상세 설계」의 「위험한 명령 막기의 본체」 · 「코드 지도」의 이 step의 파일
- docs/plans/plugin-hook-slim-2026-12-26/ADR.md: 훅의 구조
- plugins/claude-harness/hooks/block-dangerous-bash.sh
- plugins/claude-harness/hooks/lib/bash_danger.py (새로)
- plugins/claude-harness/hooks/deny-patterns.yaml
- plugins/claude-harness/hooks/lib/shell_parse.py
- plugins/claude-harness/hooks/lib/conductor.py · plugins/claude-harness/hooks/lib/verify_busy.py (함수를 불러 쓴다. 고치지 않는다)
- plugins/claude-harness/hooks/lib/pr_merge_ok.py · plugins/claude-harness/hooks/lib/prod_db.py (지금처럼 따로 띄운다. 고치지 않는다)
- plugins/claude-harness/scripts/rule_index.py (`deny-patterns.yaml`을 읽는다. 새 칸이 있어도 읽히는지 본다)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-17 · AC-18 — 프로그램을 여러 번 띄우던 확인을 줄이고, 글 속 글자로 막지 않는다

## 작업

- `bash_danger.py`는 표준 입력으로 훅 입력 JSON을 받는다. 정상으로 끝나면 표준 출력 첫 줄이 `danger<탭><결과><탭><상세>`다. 결과는 `pass` · `blocked` · `ask` · `noinput` · `noyaml`이다. `ask`면 둘째 줄부터 지금의 확인 JSON이다. 막는 알림은 표준 오류에 쓴다. 종료 코드는 막음이면 2, 나머지는 0이다
- 껍데기는 첫 줄이 이 꼴이 아니면 본체가 죽은 것으로 본다. 종료 코드만 보지 않는다. 파일을 못 찾은 파이썬도 종료 2를 낸다
- 확인 차례 · 알림 글 · 훅 기록의 상세 글자는 지금과 같게 둔다. 머지 조건을 적은 주석(「# PR 머지」로 시작하는 줄부터)은 껍데기에 남긴다. `scripts/hook-scenes.py`가 그 줄을 찾는다
- 금지 패턴은 이렇게 본다
  1. 모든 패턴을 `grep -qE` 한 번에 넣어, 원문과 따옴표를 비운 글을 이어 붙인 것에 대 본다. 안 걸리면 끝이다
  2. 걸리면 지금 규칙(`ignore_quoted` · `exclude` · `match_all`) 그대로 패턴마다 본다. 정규식은 `grep -E`로만 읽는다
  3. 여섯(강제 push · 되돌리기 · 브랜치 지우기 · 검사 건너뛰기 둘 · 홈 지우기)은 걸리면 바로 막는다. 옛 훅과 답이 같다. 조각으로 가르지 않는다
  4. `secret-file-read`는 `deny-patterns.yaml`에 둔 표시(예: `skip_text: true`)를 보고 `runnable`의 조각마다 같은 규칙으로 다시 댄다. 조각에서도 걸리거나 `None`이면 막는다. 조각에서 안 걸리면 아래 「안전한 낱말」 줄로 가른다
- 안전한 낱말: 걸린 글자가 글 속(여러 줄 본문 · 셸 주석)에만 있을 때, 같은 명령의 모든 조각이 아래 목록에 있을 때만 푼다. 하나라도 모르면 막는다. 비밀 파일과 리뷰 스크립트가 같은 함수를 쓴다
  - 목록: `cat` `tee` `printf` `echo` `cd` `ls` `grep` `head` `tail` `cut` `wc` `mkdir` `mktemp` `date` `read` `[` `set` `exit` `wait` `ps` · 묶음을 여닫는 낱말(`for` `done` `fi` `esac` `}`) · 파이썬 · git의 `status` `diff` `log` `show` `add` `rev-parse` `ls-remote`(`-C <폴더>`는 건너뛴다) · gh의 `pr` `issue` `api` · 변수 대입뿐인 조각
  - 명령 없는 `sudo -s` · `-i`는 변수 대입이 앞에 붙어도 막는다. 낱말 목록이 비었다는 것만으로 변수 대입이라고 보지 않는다
  - 경로로 부르면(`./cat`) 모르는 낱말로 본다. 시스템 폴더의 것(`/bin/cat`)도 같다. 폴더 목록을 두지 않으려는 것이다
  - 조각의 출력이 `>( )`로 나가면 그 안의 명령도 조각으로 나오므로 따로 보지 않는다
  - 목록 옆 주석에 늘리는 기준을 적는다: 지난 명령에서 본문 쓰기와 같이 나온 낱말만 지휘가 보고 더한다. 파일을 읽어 돌릴 수 있는 도구는 넣지 않는다. git commit과 push는 git 훅을 돌려서, `sed`는 명령을 돌리는 판이 있어서 뺐다
- 지울 것: `at` 칸과 그것을 읽는 코드 · printf 규칙(목록 · 함수) · 돌리는 꼴을 하나씩 막던 코드(`may_run_written` · 시스템 폴더 목록 · `chmod`) · 이 일 때문에 더한 `shell_parse.program`이 위 줄의 경로 보기에 안 쓰이면 그것도
- 리뷰 스크립트 막기도 조각마다 본다. 걸린 조각의 첫 낱말이 파이썬이면, 파이썬이 돌리는 스크립트가 그 파일일 때만 막는다. 그 파일이 다른 스크립트의 인자이거나 `-c`에 넘긴 글이면 지나간다. 변수 대입뿐인 조각이면, 그 경로를 담은 변수를 뒤의 조각이 명령 자리에서 쓰거나 파이썬 · 셸 · `source` · `eval`에 넘길 때만 막는다. 그 밖의 낱말이면 막는다(`printf`도). 이 셋으로 설명되지 않는 자리가 글 속에 남으면 「안전한 낱말」 줄로 가른다. 지금 안 걸리던 꼴은 새로 막지 않는다
- 지휘 자리의 `-R` · gh 계정 · 머지 글자 · 검사 상한 · 운영 DB의 판정은 지금과 같다. 지금 규칙을 옮기기만 한다. 글 속 글자를 푸는 일은 여기에 하지 않는다
- 머지와 운영 DB 판정기는 따로 띄운다
- 운영 DB 설정은 지금 훅과 같은 자리에서 찾는다. 차례도 지금과 같다
  1. 명령 앞의 `cd <경로>`나 `git -C <경로>`가 가리키는 레포의 최상위 폴더. 경로가 `~`로 시작하면 홈으로 바꾼다
  2. 그 폴더가 git이 아니거나 거기에 `.claude/harness.json`이 없으면, 지금 폴더의 레포 최상위 폴더
  3. 거기에도 `.claude/harness.json`이 없으면 띄우지 않는다
  - 정한 레포의 `.claude/harness.json`에 `guard.prodDb`가 있거나 그 파일을 못 읽을 때만 판정기를 띄운다. 레포 인자는 그 최상위 폴더다
  - 검사 상한은 1의 레포를 보고, 없으면 지금 폴더의 레포, 그것도 아니면 지금 폴더를 본다. 2의 되돌아가기는 하지 않는다. 지금 훅과 같다
- 본체가 죽으면 껍데기가 이렇게 한다. python3이 아예 없는 때는 지금 그대로다
  - 따옴표를 비운 글에 PR 머지 글자가 있으면 종료 2로 막는다. 알림은 「판정하지 못했다」이고, 기록 상세는 `danger-dead-merge`다
  - 운영 DB 판정기를 지금 규칙대로 부른다. 막는 답이 오거나 그것도 죽으면 막는다
  - 둘 다 아니면 `systemMessage`가 든 JSON으로 경고를 내고 종료 0이다. 기록 결과는 `error`다
  - 명령 글을 못 꺼내면 입력 원문에서 머지 글자를 찾는다
- 표준 모듈과 이름이 같은 파일이 작업 폴더에 있어도 그 파일을 부르지 않는다. 지금 장면 `hks-fake-bdb-*`가 본다
- `tdd: false` 사유: 하네스 레포 ADR-072(플러그인에는 테스트를 두지 않는다). 장면은 검증 세션이 `scripts/hook-scenes.py`에 먼저 쓴다. 구현 세션은 그 파일을 고치지 않는다
- 막는 훅이 놓치는 길을 찾으면 레포 글과 커밋에 쓰지 않는다. 개수만 쓰고, 내용은 검증 세션에 메시지로 보낸다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 앞에 다른 명령을 둔 꼴은 지금 막히는 것이 모두 그대로 막힌다: 앞에 붙는 낱말 여섯 · 절대 경로 · 변수 대입 · 셸에 글자로 넘김 · 다른 명령이 대신 돌림 · 함수와 갈래 안 · git 전역 옵션(AC-2 · R-1)
- 글을 쓴 명령에 모르는 낱말이 하나라도 있으면 막힌다(AC-2 · AC-3)
- 여섯은 글 속이든 주석이든 옛 훅과 답이 같다(AC-18)
- 운영 DB 설정은 하위 폴더 · 워크트리 · 옮긴 폴더에서 옛 훅과 같은 답을 낸다
- 검증 세션이 고른 장면이 모두 통과한다. 고르지 않은 장면의 결과는 바뀌지 않는다

## 검증 절차

1. 검증 세션이 장면과 판정 스크립트를 돌린다. 구현 세션은 `syntax-check.sh`만 돌린다
2. ARCHITECTURE.md의 의존 방향과 불변 규칙을 대 본다
3. 결과는 검증 세션이 `phases/hook-slim-danger/index.json`에 적는다

## 금지사항

- 비밀 파일과 리뷰 스크립트에서 새는 꼴이 더 나와도 꼴을 더하지 않는다. 개수를 `deny-patterns.yaml` 주석에 적고 내용은 메시지로 보낸다
- hook 우회 · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 규칙 파일과 `docs/hook-authoring.md`를 고치지 않는다. 고쳐야 하면 멈추고 알린다.
