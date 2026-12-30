# Step 4: measure-real-environment

`tdd: false` · `kind: "measure"`. 검증 세션이 돈다. 코드 변경이 없다.

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-stage-log-2026-12-30/PRD.md: 「무엇을」 · 「수용 조건」의 AC-61 ~ AC-67
- docs/plans/plugin-stage-log-2026-12-30/ARCHITECTURE.md: 「테스트 전략」 · 「배포와 롤백」
- docs/plans/plugin-stage-log-2026-12-30/ADR.md: ADR-139의 결정 넷

## 의도

- 채우는 수용 조건: AC-61 ~ AC-67을 고친 플러그인 폴더의 훅으로 한 번 더 본다

## 작업

- `hooks.json`에 등록된 막기 전 훅을 등록된 명령 그대로 부른다. `CLAUDE_PLUGIN_ROOT`는 이 레포의 `plugins/claude-harness`이고, 기록은 임시 폴더로 보낸다. 입력은 가린 샘플이다
- 샘플: 절차 글의 범위 읽기 · 검색 도구 · `cat` · `sed` · `grep`, 요약 뒤 단계 글을 안 읽은 채 파일 고치기와 커밋, 설정에 `wholeRead`가 남은 레포
- 설치된 1.23.0으로 연 구현 세션에서 볼 것 둘: 그 폴더의 훅 기록에 트랙 이름이 붙나 · 작업 기록에 할 일과 이유가 남나. 기록은 칸의 값이 맞는지만 보고, 할 일과 이유의 글은 레포에 옮기지 않는다
- 새 판을 실제 세션에 깔아 도는 것은 릴리스 앞이라 못 본다. PR 본문 「못 본 것」에 쓴다

## Acceptance Criteria

- 돌린 명령과 종료 코드 · 개수를 `summary`에 적는다
- 막히면 안 되는 샘플은 하나도 안 막히고, 요약 뒤 파일 고치기와 커밋은 `stage-reread`가 막는다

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
