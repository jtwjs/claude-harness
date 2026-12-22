# Step 2: grep-entry

## 읽어야 할 파일

- CLAUDE.md
- docs/hook-authoring.md (하네스 레포의 훅 작성 기준. 통째로. 훅을 고치기 전에 읽는다)
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/pmt-handoff-2026-12-23/PRD.md: 「무엇을」 · 「수용 조건」의 AC-24
- docs/plans/pmt-handoff-2026-12-23/ARCHITECTURE.md: 「불변 규칙」의 R-7 · R-8 · 「코드 지도」의 「셋째 PR」 표 · 「통째 읽기 훅」
- docs/plans/pmt-handoff-2026-12-23/ADR.md: 「프롬프트 글은 기본으로 통째로 읽게 한다」
- .claude/rules/non-obvious-patterns.md 의 「명령이 하는 일로 막는 훅은」 · 「막거나 세는 규칙에 예외를 더하면」 · 「경로를 판정하는 가드에서」 줄

## 의도

- 채우는 수용 조건: AC-24. 읽기 도구를 막아도 검색 도구로 한 대목만 읽고 일하는 길이 남는다
- `tdd: false` — 이 레포는 테스트를 두지 않는다(하네스 레포 ADR-072)

## 작업

- 고칠 파일: `plugins/claude-harness/hooks/lib/whole_read.py` · `plugins/claude-harness/hooks/whole-read.sh`(머리 주석의 경계 줄) · `plugins/claude-harness/hooks/hooks.json`
- `hooks.json`: `PreToolUse`의 `"matcher": "Read"` 묶음을 `"matcher": "Read|Grep"`으로 바꾼다. 새 훅을 만들지 않는다(훅 하나에 규칙 하나, 읽기 · 검색 · 셸이 같은 규칙이다)
- 검색 도구의 판정
  - `tool_name`이 `Grep`이고, `output_mode`가 `content`이고, `path`가 있는 파일 하나를 가리키고, 그 파일이 step 1의 「통째로 읽을 글」 판정에 걸리면 막는다
  - 지나가는 것: `output_mode`가 없거나 `files_with_matches` · `count`인 것 · `path`가 없거나 폴더인 것 · `path` 칸이 글자가 아닌 것
- 막는 알림(세 줄)
  - `[whole-read] 막음: <보여 줄 경로> 의 내용을 검색 도구로 잘라 내려 했다. 이 글은 통째로 읽는 프롬프트 글이다.`
  - `대신 할 일: 읽기 도구로 이 경로를 limit 없이 읽는다. 줄 번호는 통째로 읽은 결과에 이미 있다.`
  - `여전히 되는 것: 파일 이름만 찾기(output_mode files_with_matches) · 개수 세기(count) · 폴더를 대상으로 한 검색.`
- 기록의 상세는 막을 때 `grep:<파일 바이트 수>`다
- 가린 샘플(훅이 표준 입력으로 받는 JSON. 값은 가짜다):
  - 읽기 도구: `{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"/tmp/repo/.claude/references/a.md","offset":10,"limit":40},"cwd":"/tmp/repo"}`. `offset` · `limit`은 없을 수 있다
  - 검색 도구: `{"hook_event_name":"PreToolUse","tool_name":"Grep","tool_input":{"pattern":"낱말","path":"/tmp/repo/.claude/references/a.md","output_mode":"content","-n":true},"cwd":"/tmp/repo"}`. `output_mode`는 `content` · `files_with_matches` · `count` 가운데 하나이고 없으면 `files_with_matches`다. `path`는 파일 · 폴더이거나 없을 수 있고, `glob` 칸이 따로 올 수 있다
  - 셸: `{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"sed -n '1,40p' .claude/references/a.md"},"cwd":"/tmp/repo"}`
  - 설치된 플러그인 글의 경로 꼴: `/tmp/home/.claude/plugins/cache/some-market/claude-harness/0.0.1/skills/sdd/references/plan.md`

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0(JSON이 읽힌다)
- 장면(AC-24, step 1의 임시 레포): `output_mode` `content` + 참조 글 하나 → 종료 2, 표준 오류에 「줄 번호는」. 같은 입력에서 `output_mode`를 `files_with_matches`로 바꾸면 종료 0 · 빼면 종료 0 · `path`를 `.claude/references` 폴더로 바꾸면 종료 0 · 패턴 밖 파일이면 종료 0
- step 1의 장면을 다시 돌려 종료 코드가 그대로다(끝 메시지에 한 줄)
- `grep -c '"matcher": "Read|Grep"' plugins/claude-harness/hooks/hooks.json` 가 1이다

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
