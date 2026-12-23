# Step 3: bash-entry

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (하네스 레포의 훅 작성 기준. 통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-13 · AC-14 · AC-16
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-7 · R-8 · 「코드 지도」의 「셋째 PR」 표 · 「통째 읽기 훅」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「프롬프트 글은 기본으로 통째로 읽게 한다」
- .claude/rules/non-obvious-patterns.md 의 「명령이 하는 일로 막는 훅은」 · 「막거나 세는 규칙에 예외를 더하면」 · 「경로를 판정하는 가드에서」 줄

## 의도

- 채우는 수용 조건: AC-13 · 14 · 16. 설계 때 잰 값으로 셸 호출의 1.22%가 프롬프트 글을 셸로 읽었다. 읽기 도구만 막으면 그 길이 남는다
- 이 step이 끝나면 검증 세션이 지휘에 알려 실제 명령으로 한 번 잰다(step 4). 그 결과로 고칠 것이 돌아올 수 있다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 고칠 파일: `plugins/claude-harness/hooks/lib/whole_read.py` · `plugins/claude-harness/hooks/whole-read.sh`(머리 주석) · `plugins/claude-harness/hooks/hooks.json`
- `hooks.json`: `PreToolUse`의 `"matcher": "Bash"` 묶음의 훅 목록 끝에 `whole-read.sh` 한 줄을 더한다(같은 명령 글자). `"matcher": "Read|Grep"` 묶음은 그대로 둔다
- 틀리는 방향은 「덜 막기」다. 셸 꼴은 끝이 없어서, 아래에 적은 꼴만 막고 나머지는 지나간다(R-7: 명령을 풀어 실행 결과를 맞히지 않는다. 정해진 글자가 보이는지만 본다)
- 공통 함수를 쓴다(훅 작성 기준 5번): `plugins/claude-harness/hooks/lib/identifier_check.py`의 `segments`(조각 나누기 · 따옴표와 heredoc 가림) · `words_of` · `strip_prefix`. 새로 짜지 않는다. 줄 이음(`\`와 줄바꿈)은 판정 전에 붙인다
- 판정(조각마다)
  1. 조각의 첫 낱말(환경 변수 대입과 `command` 따위를 뗀 뒤)이 「읽는 명령」 목록에 있다. 목록은 상수다: `cat` · `head` · `tail` · `less` · `more` · `bat` · `nl` · `sed` · `awk` · `grep` · `egrep` · `fgrep` · `rg`
  2. 그 조각의 인자 가운데 경로 하나가 step 1의 「통째로 읽을 글」 판정에 걸린다. 경로는 지금 폴더(`cwd`) 기준으로 푼다. 조각 앞에 `cd`가 있으면 그 조각의 지금 폴더를 「모름」으로 두고 절대 경로 인자만 본다
  3. 둘 다 맞으면 막는다
- 지나가는 것(같은 조각에서 아래 가운데 하나면 지나간다. 상수로 모은다)
  - `sed`에 `-i`(붙은 꼴 `-i.bak` · `--in-place` 포함)가 있다: 고쳐 쓰는 명령이다
  - `grep` · `egrep` · `fgrep` · `rg`에 `-l` · `-L` · `-c` · `-q` · `--files-with-matches` · `--files-without-match` · `--count` · `--quiet`가 있다(묶은 짧은 옵션 `-rl` · `-qF` 포함): 자리나 수만 낸다
  - 그 조각의 출력이 바로 다음 조각 `wc`로 이어진다(`<읽는 명령> … | wc …`): 수를 세는 것이다
  - 폴더이거나 별표(`*` · `?` · `[`)가 든 경로 인자. 그 인자만 판정에서 빼고, 같은 조각의 나머지 인자는 판정한다(별표 하나를 붙여 막을 읽기가 빠져나가지 않게)
  - 경로가 `>` · `>>` 뒤의 쓰는 자리다
  - 읽는 명령 목록에 없는 명령(`ls` · `wc` · `diff` · `git` · `test` · `stat` · `cp` · `mv` · 편집기 등)은 경로가 걸려도 지나간다
  - 따옴표 안 · heredoc 본문 · 커밋 메시지 안에 든 경로 글자(공통 함수가 가린다)
- 변수로 시작하는 경로(AC-16)
  - 인자가 `$` · `"$` · `${`로 시작하고 뒤가 `/skills/…/*.md` · `/agents/*.md` · `/docs/…/*.md` 꼴로 끝나며, 같은 명령 전체에 플러그인 폴더를 뜻하는 글자(`claude-harness root` · `CLAUDE_PLUGIN_ROOT` · `plugins/cache`) 가운데 하나가 있으면 막는다. 그 글자가 없으면 지나간다
  - `$(claude-harness root)/skills/…` 처럼 명령 치환으로 시작하는 경로도 같은 꼴로 본다
  - 이때는 경로를 풀 수 없으므로 파일의 있음과 크기를 보지 않는다
- 막는 알림(세 줄)
  - `[whole-read] 막음: <읽는 명령> 으로 <보여 줄 경로> 를 셸에서 읽으려 했다. 이 글은 통째로 읽는 프롬프트 글이다. 셸 출력은 길면 앞부분만 보여서, cat 으로 다 읽은 것처럼 보여도 뒤가 빠진다.`
  - 까닭 구절(「셸 출력은 길면 …」)은 읽는 명령이 무엇이든 넣는다. 까닭이 없으면 받은 세션이 잘못 막혔다고 보고 다른 명령으로 돌아간다(지휘)
  - `대신 할 일: 읽기 도구로 <읽을 경로> 를 limit 없이 통째로 읽는다. 줄 번호는 읽은 결과에 이미 있다.` 변수 경로라 풀 수 없으면 이 줄을 `대신 할 일: 경로를 먼저 본 뒤(예: 그 변수를 echo) 읽기 도구로 통째로 읽는다. 줄 번호는 읽은 결과에 이미 있다.`로 쓴다
  - `여전히 되는 것: 파일 이름만 찾기(grep -l) · 수 세기(grep -c · wc) · 견주기(diff) · 옛 글 꺼내기(git show) · 고치기(sed -i) · 패턴 밖 파일 읽기.`
- 기록의 상세는 막을 때 `bash:<읽는 명령>:<파일 바이트 수 또는 ->`다
- 빠른 길(지휘): 거의 모든 셸 호출은 프롬프트 글과 상관없다. 껍데기(`whole-read.sh`)가 받은 입력에 읽는 명령 목록의 낱말이 하나도 없으면 파이썬을 띄우지 않고 지나가게 한다(기록은 `pass`). 프로세스를 새로 띄우지 않는 셸 내장 글자 견주기로 한다(`$(...)` 안에서 `case`를 쓰지 않는다. 이 레포의 함정 규칙). 이 빠른 길은 판정이 막을 것을 하나도 지나가게 하면 안 된다: 읽는 명령 목록의 낱말이 글자로 들어 있으면 무조건 파이썬으로 넘긴다. 목록은 한 곳에만 두는 것이 좋지만, 껍데기와 판정 두 곳에 두게 되면 둘이 같은지 보는 줄을 장면에 넣는다. 재 본 뒤 빠른 길이 얻는 것이 없으면(차이가 잰 값의 흔들림 안) 넣지 않고 수치를 보고한다
- 머리 주석의 「오탐 방지」 줄을 새 동작으로 고친다(지금은 「셸 명령을 읽지 않는다」다)
- 가린 샘플(훅이 표준 입력으로 받는 JSON. 값은 가짜다):
  - 읽기 도구: `{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"/tmp/repo/.claude/references/a.md","offset":10,"limit":40},"cwd":"/tmp/repo"}`. `offset` · `limit`은 없을 수 있다
  - 검색 도구: `{"hook_event_name":"PreToolUse","tool_name":"Grep","tool_input":{"pattern":"낱말","path":"/tmp/repo/.claude/references/a.md","output_mode":"content","-n":true},"cwd":"/tmp/repo"}`. `output_mode`는 `content` · `files_with_matches` · `count` 가운데 하나이고 없으면 `files_with_matches`다. `path`는 파일 · 폴더이거나 없을 수 있고, `glob` 칸이 따로 올 수 있다
  - 셸: `{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"sed -n '1,40p' .claude/references/a.md"},"cwd":"/tmp/repo"}`
  - 설치된 플러그인 글의 경로 꼴: `/tmp/home/.claude/plugins/cache/some-market/claude-harness/0.0.1/skills/sdd/references/plan.md`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 장면(step 1의 임시 레포, 참조 글 `.claude/references/a.md`). 돌린 명령 · 종료 코드 · 표준 오류를 끝 메시지에 싣는다
  - AC-13(종료 2이고 알림에 읽을 경로): `cat .claude/references/a.md` · `head -20 .claude/references/a.md` · `sed -n '1,40p' .claude/references/a.md` · `grep -n 낱말 .claude/references/a.md`
  - AC-14(종료 0): `grep -l 낱말 .claude/references/a.md` · `ls .claude/references` · `diff .claude/references/a.md /tmp/b.md` · `wc -c .claude/references/a.md` · `printf x >> .claude/references/a.md`
  - AC-16: `cat "$(claude-harness root)/skills/sdd/references/plan.md"` → 종료 2이고 알림에 「경로를 먼저 본 뒤」. `cat "$X/skills/sdd/references/plan.md"`(플러그인 글자 없음) → 종료 0
  - 예외 옆 장면(예외와 막을 것이 한 줄에 같이 있는 것 · 예외와 비슷하지만 빼면 안 되는 것. 예외마다 둘씩)
    - `sed -i '' 's/a/b/' .claude/references/a.md` → 0 / `sed -n '1p' .claude/references/a.md && sed -i '' 's/a/b/' x.txt` → 2
    - `grep -c 낱말 .claude/references/a.md` → 0 / `grep -n -c 낱말 x.txt; grep -n 낱말 .claude/references/a.md` → 2
    - `cat .claude/references/a.md | wc -l` → 0 / `cat .claude/references/a.md | head -5 | wc -l` → 2 · `cat .claude/references/a.md; wc -l x.txt` → 2
    - `cat .claude/references/*.md` → 0 / `cat .claude/references/a.md .claude/references/*.md` → 2
    - `echo hi > .claude/references/a.md` → 0 / `cat .claude/references/a.md > /tmp/out` → 2
  - 가린 글자(종료 0): `git commit -m "cat .claude/references/a.md 를 고침"` · heredoc 본문에 `cat .claude/references/a.md`가 든 `cat <<'EOF' > /tmp/x` 꼴
  - 줄 이음: `cat \` + 줄바꿈 + `.claude/references/a.md` → 2
  - `cd` 뒤: `cd /tmp && cat .claude/references/a.md` → 0(지금 폴더 모름) · `cd /tmp && cat <임시 레포의 절대 경로>/.claude/references/a.md` → 2
  - `"wholeRead": false`에서 `cat .claude/references/a.md` → 0
  - 빠른 길을 넣었으면: 읽는 명령이 없는 명령(`git status` · `ls .claude/references`) → 0이고 기록 한 줄이 남는다. `command cat .claude/references/a.md` · `FOO=1 cat .claude/references/a.md` → 2(빠른 길로 새지 않는다)
- step 1 · 2의 장면을 다시 돌려 종료 코드가 그대로다(끝 메시지에 한 줄)
- 걸린 시간(모든 셸 호출에 걸리는 훅이다): 프롬프트 글과 상관없는 명령(`git status`) 하나와 막히는 명령 하나를 각각 20번 돌린 평균을 끝 메시지에 싣는다. 견줄 「전」은 이 훅이 셸 묶음에 없을 때이므로 0이고, 함께 같은 묶음의 다른 훅 하나(`block-dangerous-bash.sh`)를 같은 명령으로 20번 돌린 평균을 나란히 적는다. 상한은 호출마다 0.2초다. 넘으면 수치를 보고하고 멈춘다

## 검증 절차

1. 검증 세션이 위 AC의 장면을 임시 폴더에서 다시 돌린다. 이 레포에는 테스트가 없다(`tdd: false`, 사유: 하네스 레포 ADR-072).
2. 결과는 검증 세션이 `phases/whole-read/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정 · 훅 기록)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 훅을 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG=<임시 파일>`을 주어 기록이 임시 파일로 가게 한다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리나 세컨드브레인의 내용을 코드 · 주석 · 커밋에 쓰지 않는다.
- 새 테스트 파일을 만들지 않는다(하네스 레포 ADR-072). 장면은 임시 폴더에서 손으로 돌리고 출력을 끝 메시지에 싣는다.
- 훅은 명령을 실행하지 않는다. 입력의 글자와 파일의 있음 · 크기만 본다.
