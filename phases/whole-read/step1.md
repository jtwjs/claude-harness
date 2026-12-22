# Step 1: read-default-on

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (하네스 레포의 훅 작성 기준. 통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-10 · AC-11 · AC-12 · AC-15 · AC-21 · AC-22 · AC-23 · AC-25
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-7 · R-8 · 「코드 지도」의 「셋째 PR」 표 · 「통째 읽기 훅」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「프롬프트 글은 기본으로 통째로 읽게 한다」
- .claude/rules/non-obvious-patterns.md 의 「명령이 하는 일로 막는 훅은」 · 「막거나 세는 규칙에 예외를 더하면」 · 「경로를 판정하는 가드에서」 줄

## 의도

- 채우는 수용 조건: AC-10 · 11 · 12 · 15 · 21 · 22 · 23 · 25. 통째 읽기 훅을 켠 프로젝트가 0곳이었다. 설정 없이도 돌게 하고, 크기 예외를 없앤다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 고칠 파일: `plugins/claude-harness/hooks/lib/whole_read.py`(판정) · `plugins/claude-harness/hooks/whole-read.sh`(껍데기와 머리 주석). 이 step은 읽기 도구 입구만 고친다. `hooks.json`은 건드리지 않는다
- 판정은 `whole_read.py` 한 곳에 둔다. 뒤 step의 검색 도구 · 셸 입구가 같은 「이 경로가 통째로 읽을 글인가」 함수를 부르게, 그 판정을 함수 하나로 뗀다: 받은 절대 경로와 지금 폴더로 `(걸리는가, 보여 줄 경로, 파일 크기)`를 낸다
- 설정 값의 뜻(`.claude/harness.json`의 `hooks.wholeRead`)
  - 키 없음 · 빈 목록 `[]`: 프로젝트 자리는 기본 패턴으로 본다
  - 목록: 프로젝트 자리는 그 목록만 쓴다
  - `false`: 끈 것이다. 훅이 지나가고 기록은 `skip` · `off`다. 설치된 플러그인 글도 보지 않는다
  - 그 밖의 꼴(글자 · 숫자 · `true` · 글자가 아닌 것이 든 목록) · 설정이 JSON이 아님: 지나간다(`skip` · `error`). 지금 동작 그대로다
  - 설정 파일이 없는 레포 · git 밖 폴더: 프로젝트 자리는 보지 않는다. 설치된 플러그인 글은 본다
- 기본 패턴(상수로 파일 위에 모은다)
  - 프로젝트 자리: git 최상위 기준 `.claude/references/**/*.md`
  - 설치된 플러그인 글: 실제 경로가 `…/plugins/cache/<마켓>/claude-harness/<버전>/` 아래이고, 그 아래 상대 경로가 `skills/**/*.md` · `agents/*.md` · `docs/**/*.md` 가운데 하나다. 프로젝트의 목록과 상관없이 본다(`false`만 끈다). 플러그인을 만드는 레포의 원본 경로(`plugins/claude-harness/…`)는 이 꼴이 아니라 지나간다. 다른 플러그인의 글은 보지 않는다
- 읽기 도구의 판정
  - `limit`이 없으면 지나간다. `offset`만 준 호출(끝까지 이어 읽기)도 지나간다
  - `limit`이 있고 경로가 위 패턴에 걸리면 막는다. 파일 크기와 상관없다(30KB 예외와 `MAX_BYTES`를 지운다)
  - 지금 있는 예외 하나는 남긴다: `offset`이 1 이하이고 `limit`이 파일의 줄 수 이상이면(정한 범위가 파일 전체를 덮는다) 지나간다
  - 링크는 실제 경로로 풀어 판정한다. 없는 파일 · 폴더는 지나간다
- 막는 알림(표준 오류, 세 줄. 훅 작성 기준 3번)
  - 막힌 것: `[whole-read] 막음: <보여 줄 경로> 를 offset=<값> · limit=<값> 으로 잘라 읽으려 했다. 이 글은 통째로 읽는 프롬프트 글이다.`
  - 대신 할 일: `대신 할 일: 읽기 도구로 같은 경로를 limit 없이 읽는다. 한 번에 다 안 나오면 offset만 주고 이어 읽는다. 줄 번호는 통째로 읽은 결과에 이미 있다.`
  - 여전히 되는 것: `여전히 되는 것: 이 글의 이름 · 있는지 · 줄 수를 보는 것, 고치는 것, 패턴 밖 파일을 잘라 읽는 것. 끄려면 프로젝트 설정의 hooks.wholeRead 를 false 로 둔다.`
  - 보여 줄 경로는 프로젝트 자리면 레포 기준 상대 경로, 설치된 글이면 받은 절대 경로다
- 기록: 표준 출력 한 줄의 「상세」 칸을 막을 때 `partial:<파일 바이트 수>`로 낸다. 껍데기(`whole-read.sh`)는 막을 때 `HOOK_DETAIL`을 덮어쓰지 말고 판정이 낸 상세를 그대로 쓴다. `skip`의 상세는 `off` · `error` 그대로다
- 머리 주석: `whole-read.sh`의 머리 주석과 `whole_read.py`의 문서 글을 새 동작에 맞게 고친다. 칸 이름(배경 사고 · 경계 · 판정 · 예외(이유) · 오탐 방지 · 틀리는 방향 · 오류 처리)은 그대로 두고, 이 step에서 바뀐 것만 고친다. 틀리는 방향은 그대로 「덜 막기」다
- 문제가 생기면 지나가는 것(fail-open)과 표준 라이브러리만 쓰는 것은 그대로다
- 가린 샘플(훅이 표준 입력으로 받는 JSON. 값은 가짜다):
  - 읽기 도구: `{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"/tmp/repo/.claude/references/a.md","offset":10,"limit":40},"cwd":"/tmp/repo"}`. `offset` · `limit`은 없을 수 있다
  - 검색 도구: `{"hook_event_name":"PreToolUse","tool_name":"Grep","tool_input":{"pattern":"낱말","path":"/tmp/repo/.claude/references/a.md","output_mode":"content","-n":true},"cwd":"/tmp/repo"}`. `output_mode`는 `content` · `files_with_matches` · `count` 가운데 하나이고 없으면 `files_with_matches`다. `path`는 파일 · 폴더이거나 없을 수 있고, `glob` 칸이 따로 올 수 있다
  - 셸: `{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"sed -n '1,40p' .claude/references/a.md"},"cwd":"/tmp/repo"}`
  - 설치된 플러그인 글의 경로 꼴: `/tmp/home/.claude/plugins/cache/some-market/claude-harness/0.0.1/skills/sdd/references/plan.md`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- 아래 장면을 임시 폴더에서 돌린 명령과 종료 코드 · 표준 오류 · 기록 줄을 끝 메시지에 싣는다. 임시 레포는 `git init`만 한 폴더다
  - AC-10: `hooks` 키가 없는 설정 + `.claude/references/a.md`(50줄)를 `limit` 10으로 읽는 입력 → 종료 2, 표준 오류에 「통째로」
  - AC-11: `"wholeRead": []` → 같은 입력에 종료 2
  - AC-12: 40KB 참조 글을 `limit` 10으로 → 종료 2
  - AC-22: `"wholeRead": false` → 종료 0, 기록 결과 `skip`
  - AC-23 · AC-21: `offset` 20만 준 입력 → 종료 0. 같은 입력에 `limit`을 더하면 종료 2이고 기록 상세에 파일 바이트 수가 있다
  - AC-15: 설치된 플러그인 폴더 꼴의 경로에 둔 스킬 글을 `limit` 10으로 → 종료 2. `plugins/claude-harness/skills/…` 꼴의 원본 경로면 종료 0
  - AC-25: `"wholeRead": ["prompts/**"]` + 설치된 꼴의 스킬 글 → 종료 2. 같은 설정에서 `.claude/references/a.md`는 종료 0, `prompts/x.md`는 종료 2
  - 지나가는 장면: `limit` 없는 읽기 · 패턴 밖 파일의 `limit` 읽기 · `limit`이 줄 수 이상인 읽기 · 설정이 깨진 JSON · 표준 입력이 빈 글 → 모두 종료 0
- `grep -c 'MAX_BYTES\|30KB' plugins/claude-harness/hooks/lib/whole_read.py plugins/claude-harness/hooks/whole-read.sh` 가 파일마다 0이다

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
