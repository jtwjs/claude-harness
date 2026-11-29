# Step 2: seat-docs-folder

브랜치 `feature/seat-docs-folder`(PR 2). 검증 세션이 step 1을 끝낸 `feature/seat-settings-move` 위에 만든다. 이 브랜치는 PR 1이 들어갈 때까지 push하지 않는다.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/seat-settings-move-2026-11-30/{PRD,ARCHITECTURE}.md`
- `plugins/claude-harness/skills/harness-init/scripts/seat_setup.py`의 `build()`와 `Plan.folder()`
- `plugins/claude-harness/skills/conductor/references/decisions.md`의 「설계서는 지휘, 레포 세 문서는 검증 세션」 항목과 그 아래 결정 이슈 틀
- `hooks/tests/test_seat_setup.py`(검증 세션이 고친 테스트. 구현 세션은 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-5 · AC-6 · AC-7 · AC-8
- 이유: 새 지휘 자리는 임시 문서를 `docs/`에 두고, 작업이 끝나면 승인받아 치운다. 이미 있는 `designs/`의 문서는 잃지 않는다.
- AC-9는 검증 세션이 확인한다.

## 작업

`plugins/claude-harness/`의 세 파일만 바꾼다.

1. `skills/harness-init/scripts/seat_setup.py`: `build()`가 `designs/` 대신 `docs/`를 만들게 한다. 이미 있는 `designs/`를 찾거나, 옮기거나, 지우거나, 알리는 코드는 넣지 않는다.
2. `templates/seat/CLAUDE.md.tmpl`: 「설계서는 이 폴더의 `designs/`에 둔다.」를 아래 글로 바꾼다.

   > 설계서와 보고서 같은 임시 문서는 이 폴더의 `docs/`에 둔다. 작업이 끝나면 `conductor` 스킬의 「끝난 문서는 치운다」를 따른다.

3. `skills/conductor/references/decisions.md`
   - 예시 경로 `designs/<기능>.md` 두 곳을 `docs/<기능>.md`로 바꾼다.
   - 「설계서는 지휘, 레포 세 문서는 검증 세션」 항목 바로 아래에 새 목록 항목으로 아래 글을 넣는다. 목록에 맞게 들여쓰기만 바꿀 수 있다.

   > **끝난 문서는 치운다** — 지휘 자리 `docs/`의 문서는 임시 문서다. 작업의 마지막 PR이 머지되고 남은 확인도 끝났거나, 작업을 하지 않기로 했을 때 그 작업의 문서만 치운다.
   >
   > 1. 레포 문서나 이슈에 없는 남은 일과 결정을 찾는다.
   > 2. 옮길 곳과 글, 치울 파일 목록을 사용자에게 보여 주고 승인받는다.
   > 3. 글을 옮기고 저장됐는지 확인한다.
   > 4. 파일을 휴지통처럼 되돌릴 수 있는 곳으로 옮긴다. 되돌릴 방법이 없으면 치우지 않고 알린다.
   > 5. 옮긴 곳, 치운 파일, 남은 파일을 한 줄씩 알린다.
   >
   > 다른 작업에서도 쓰는지, 승인받은 파일인지 애매하면 그대로 두고 묻는다. 실패하면 다시 시도하지 않고 멈춘 뒤 남은 것을 알린다.

지킬 것

- 승인된 글이다. 한 글자도 바꾸지 않는다. 인용 기호(`>`)는 이 파일에서 글을 구분하려고 쓴 것이라 옮기지 않는다.
- step 1에서 바꾼 줄은 그대로 둔다.

## Acceptance Criteria

- `bash hooks/test.sh --since HEAD` 통과(`.claude/harness.json`의 `verify.$step.test`, `{since}`는 커밋 전이라 `HEAD`). `verify.typecheck` · `verify.build`는 설정에 없다.
- `grep -rn designs plugins/claude-harness --exclude-dir=changes` 출력 0줄. 지난 기록은 이 범위 밖이라 세지 않는다.
- 엣지 5축(있는 테스트를 고친다. 새 테스트는 만들지 않는다):
  - 빈 값·경계: `test_empty_folder_creates_everything` · `test_without_second_brain`
  - 비정상 입력: 해당 없음: 입력 처리를 바꾸지 않는다
  - 실패 경로: 해당 없음: 쓰기 순서와 멈춤 조건을 바꾸지 않는다
  - 상태 전이: `test_human_files_are_preserved`(있던 `designs/` 문서가 남고 `docs/`가 생긴다)
  - 동시성: 해당 없음: 확인값 계산을 바꾸지 않는다
- 문구 AC는 테스트를 만들지 않는다(ADR-028 결정 7). 검증 세션이 파일을 승인된 글과 비교한다.

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 바뀐 파일이 위 세 파일뿐인지 본다.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/seat-settings-move/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일과 `.claude/harness.json` 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다. 지난 기록의 `designs/`도 그대로 둔다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 추가하는 줄에 사람 이름, 실제 경로, 세컨드브레인 폴더 이름, 비공개 레포 이름, 작업 도구 이름을 넣지 않는다. 커밋하기 전에 추가한 줄을 확인한다.
- 이 step만의 멈춤 조건: 위 세 파일 말고 다른 파일을 바꿔야 하거나 승인된 글을 바꿔야 하면 blocked.
