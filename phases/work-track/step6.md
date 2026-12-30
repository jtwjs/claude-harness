# Step 6: flow-docs

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-45 · AC-49
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「코드 지도」의 PR 2 글 줄 · 「불변 규칙」의 R-9
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-138의 「할 일과 이유」 · 「트랙의 한 줄 이름」
- plugins/claude-harness/docs/principles/write-for-agents.md
- 고칠 글 넷: plugins/claude-harness/skills/sdd/SKILL.md · plugins/claude-harness/skills/sdd/references/flow.md · plugins/claude-harness/skills/conductor/references/dispatch.md · plugins/claude-harness/docs/terms.md

## 의도

- 채우는 수용 조건: AC-45와 AC-49를 세션이 실제로 하게 한다. 명령이 있어도 글이 안 시키면 할 일과 이유가 안 남는다

## 작업

- 아래 새 글자를 그대로 넣는다. 다른 줄은 고치지 않는다. 같은 명령을 시키는 글은 `stage.py` · `session_open.py`로 레포 전체에서 찾았고, 구현 세션을 여는 명령(`split-mode.md`)은 `--title`을 안 넘겨서 그대로 둔다
- `plugins/claude-harness/skills/sdd/SKILL.md` 「단계의 시작과 끝」
  - 지금: `python3 "$(claude-harness root)/skills/sdd/scripts/stage.py" <단계>`를 부른다.
  - 새 글자: `python3 "$(claude-harness root)/skills/sdd/scripts/stage.py" <단계> --do '<할 일>' --why '<이유>'`를 부른다.
  - 그 줄 바로 아래에 더한다: `- <할 일>에는 이 단계에서 할 일을, <이유>에는 그 일을 왜 하는지를 한 줄씩 쓴다. 사용자가 나중에 이 둘만 읽고 그때의 일을 떠올린다. 한 줄에 120자까지 남는다. 비밀값 · 사람 이름 · 회사 이름 · 대화 글 · 명령 원문은 쓰지 않는다. 작은따옴표도 쓰지 않는다. 쓸 말이 없으면 지어내지 않고 뺀다. 빼도 단계는 적힌다. 세션이 바뀌거나 대화가 요약된 뒤 같은 단계를 이어 갈 때와 끝에는 둘을 뺀다. 앞 단계로 돌아갈 때와 새 브랜치 · 워크트리에서 다시 부를 때는 그때의 할 일과 이유를 넘긴다`(`<할 일>` · `<이유>` · `끝`은 백틱으로 감싼다)
- `plugins/claude-harness/skills/conductor/references/dispatch.md` 「트랙 세션 열기」
  - 2번 명령의 끝 `--brief '<지시문 파일 절대 경로>'` 뒤에 ` --title '<한 줄 이름>'`을 더한다
  - 3번. 지금: `2에서 얻은 줄을 Bash로 불러 사람이 보는 칸을 연다.` 새 글자: `2에서 얻은 줄을 고치지 않고 통째로 Bash로 불러 사람이 보는 칸을 연다. 트랙 세션의 줄에는 여는 명령의 앞뒤에, 트랙 이름을 그 폴더에 적는 글과 열지 못하면 앞 이름으로 되돌리는 글이 붙는다. scout 세션 · 1회용 세션의 줄에는 안 붙고, 명령 틀이 &나 ;로 끝나면 되돌리는 글이 안 붙는다. 이 글이 실패해도 세션은 열린다. 종료 0인데 이름이나 기록을 못 적었다는 줄이 나오면, 다시 부르지 않고 사용자에게 한 줄로 알린다.`(`&` · `;`는 백틱으로 감싼다)
  - 「넘길 값」의 역할 줄 아래에 더한다: `- 한 줄 이름(--title. 틀의 자리가 아니다): 이 트랙이 무엇을 하는지 한 줄. 관측 도구가 트랙 이름 옆에 보인다. 120자까지 남는다. 비밀값 · 사람 이름 · 회사 이름 · 작은따옴표는 쓰지 않는다. 트랙을 처음 열 때만 넘긴다. 이미 연 트랙의 세션을 다시 열 때, 구현 세션을 대신 열 때, scout 세션과 1회용 세션을 열 때는 2의 명령에서 뺀다. 안 넘겨도 세션은 열린다.`(`--title`은 백틱으로 감싼다)
- `plugins/claude-harness/docs/terms.md`
  - 「단계 파일」 줄 아래에 두 줄을 더한다: `| 트랙 파일 | 이 작업 폴더에서 도는 트랙의 이름 하나를 적은 한 줄 파일. 단계 파일 옆에 있고 커밋되지 않는다. 트랙 세션을 여는 명령이 적고, 훅이 줄을 쓸 때 읽는다. 브랜치가 바뀌어도 남는다 |` · `| 작업 기록 | 단계를 시작할 때의 할 일과 이유, 트랙을 열 때의 한 줄 이름을 적은 줄 기록. 하네스 폴더의 work-log.jsonl에 쌓인다. 규칙 기록 · 훅 기록과 다른 파일이다 |`(파일 이름은 백틱으로 감싼다)
  - 「기록 칸의 정본」 줄. 지금: `받은 표시 · 받은 사실을 쓴 기록의 칸과`. 새 글자: `받은 표시 · 받은 사실을 쓴 기록 · 작업 기록의 칸과`
- `plugins/claude-harness/skills/sdd/references/flow.md`: 「단계 파일」 줄 아래에 두 줄을 더한다
  - `| 모든 단계 | 트랙 파일(git 폴더의 claude-harness/track. 커밋되지 않는다) | 트랙 세션을 여는 쪽이 부르는 한 줄(session_open.py가 낸다) | 훅과 게이트의 줄을 쓰는 함수(hook-log.sh) · 작업 기록을 쓰는 work_log.py. 파일의 꼴을 바꾸면 hook-log.sh와 track_file.py를 같이 고친다 |`(파일 이름은 백틱으로 감싼다)
  - `| 모든 단계 | 작업 기록(work-log.jsonl. 키의 정본은 플러그인 폴더의 records.json) | 단계 파일을 쓰는 것 모두(stage_file.write) · 트랙 세션을 여는 쪽 | harness-studio |`(파일 이름은 백틱으로 감싼다)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- 검증 세션: 위 새 글자가 글마다 한 번씩 있고, `git diff --numstat`의 지운 줄이 `SKILL.md` 1 · `dispatch.md` 2 · `terms.md` 1 · `flow.md` 0이다
- 검증 세션: 새 맥락 에이전트에게 고친 글만 주고 단계를 시작하는 명령과 트랙을 여는 명령을 쓰게 한다. 추측한 곳이 없다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/work-track/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록 · 비공개 낱말 목록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 기록을 못 쓰거나 못 읽거나 틀려도 훅 · 스크립트 · 게이트의 판정과 종료 코드를 바꾸지 않는다(R-1 · R-11). 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-2). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- `.claude/rules/` · `CLAUDE.md` · 플러그인이 까는 규칙 틀은 고치지 않는다.
