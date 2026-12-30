# Step 2: delete-whole-read-hook

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음 `scripts/hook-scenes.py`로 본다. 장면은 검증 세션이 넘기기 전에 커밋한다).

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-61 · AC-63 · AC-64 · AC-65 · AC-66
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「불변 규칙」의 R-2 · R-13 · R-14 · 「코드 지도」의 PR 3 줄
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-139의 「통째 읽기를 막는 훅」 · 「없앤 훅의 설명과 기록」
- docs/hook-authoring.md(훅 파일을 고칠 때)

## 의도

- 채우는 수용 조건: AC-61 · AC-63 · AC-64 · AC-65 · AC-66. 훅과 그 등록 · 설정 · 설명을 한 번에 없앤다. 하나라도 남으면 없는 파일을 부르거나 없는 설정을 권한다

## 작업

찾은 글자: `whole-read` · `wholeRead` · `whole_read`(`git grep`, `docs/plans`와 `phases` 제외). 2026-12-31에 나온 파일은 아래와 `scripts/hook-scenes.py`가 전부다. `통째`로도 찾았고, 이 훅을 다른 말로 부르는 곳은 `shell_parse.py`의 머리 글(「통째 읽기 막기」) 하나다.

- 지우는 파일: `plugins/claude-harness/hooks/whole-read.sh` · `plugins/claude-harness/hooks/lib/whole_read.py`
- `plugins/claude-harness/hooks/hooks.json`: 이 훅을 부르는 두 자리를 지운다. `Read|Grep` 묶음은 훅이 하나뿐이라 묶음째 지운다. 다른 훅의 차례는 그대로다
- `plugins/claude-harness/records.json`: `hook-log`의 결과 `pass`의 설명에서 「(shared-commit · whole-read)」를 「(shared-commit)」으로 바꾼다. 맨 위 `version`을 3에서 4로 올린다. 다른 글자는 바꾸지 않는다. 「이 판에서 지움」 같은 말을 남기지 않는다
- `plugins/claude-harness/templates/.claude/harness.json`: `hooks`의 `wholeRead` 키와 `$comment`에서 그 키를 설명하는 문장들을 지운다. `stopGate`의 설명은 글자 그대로 둔다
- `docs/after-install.md`: `whole-read` 줄을 지운다
- `.claude/observations.md`: 막는 훅 `whole-read`를 근거로 든 줄을 지운다. 그 훅이 없어져 그 되풀이가 안 생긴다
- `plugins/claude-harness/hooks/lib/shell_parse.py` · `plugins/claude-harness/hooks/lib/worktree_session.py`: 머리 글의 쓰는 곳 목록에서 이 훅과 그 본체의 이름을 뺀다. 코드는 바꾸지 않는다. 이 훅만 쓰던 함수가 두 파일에 남으면 지우지 말고 이름을 알린다
- 이미 깐 레포의 설정에 남은 `wholeRead`를 읽거나 알리는 코드를 더하지 않는다
- 하던 확인: 절차 글을 범위로 읽거나 검색 도구 · 셸로 읽는 것을 막음 → 필요 없음: 사용자가 감수하기로 했다(ADR-139 「통째 읽기를 막는 훅」)
- 장면은 검증 세션이 넘기기 전에 커밋한다: `whr-` 장면과 그 준비 함수를 지운다 · 해석 모듈이 깨진 장면에서 이 훅의 줄을 지운다 · `hlr-set-repo`와 `hlr-set-home`은 `stop-gate`로 바꾼다 · 등록된 훅 파일이 모두 있고 빈 묶음이 없는지 보는 장면이 없으면 하나 더한다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `git grep -nE 'whole-read|wholeRead|whole_read' -- ':!docs/plans' ':!phases'`가 0줄이다(AC-66)
- 검증 세션: `python3 scripts/hook-scenes.py`의 어긋남 0. 기록 칸의 정본 검사가 통과하고, `scripts/hook-scenes.py`에서 그 검사의 코드가 안 바뀌었다(AC-64 · AC-65)
- 검증 세션: 읽기 입력들과, `wholeRead`가 목록 · 거짓 · 숫자로 남은 레포의 입력들을 등록된 막기 전 훅 모두에 한 번 넣는다. 안 막히고, 키가 없는 레포와 결과가 같다(AC-61 · AC-63). 넣은 입력은 레포에 안 남긴다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`와 판정 스크립트를 돌리지 않는다. `bash scripts/syntax-check.sh`는 돌려도 된다.
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/remove-whole-read/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록 · 비공개 낱말 목록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 없앤 훅을 대신할 규칙이나 훅을 만들지 않는다. `stage-reread`의 판정과 글을 바꾸지 않는다. 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
