# Step 11: review-round-1-fixes

`tdd: false`(사유: 하네스 레포 ADR-072. 이 레포는 새 테스트 파일을 쓰지 않는다. 동작은 장면 모음으로 본다).

## 읽어야 할 파일

- CLAUDE.md
- plugins/claude-harness/hooks/lib/hook_fail.py (통째로)
- 아래 「작업」이 부르는 함수

## 의도

- 채우는 수용 조건: AC-17 · AC-45. 새 세션 리뷰 1회차의 지적을 고친다. 전체 장면이 늘 실패하던 것(1ec0e15-1)은 검증 세션이 `scripts/hook-scenes.py`에서 고쳤다

## 작업

- `hook_fail.gate()`: SIGTERM으로 끊겨도 `error` 한 줄을 남긴다(1ec0e15-2). 상세는 비운다
  - 신호 처리기가 줄을 남긴 뒤 SIGTERM을 기본 동작으로 돌려놓고 자기에게 다시 보낸다. 부르는 쪽이 보는 끝(신호 15로 죽음)과 출력은 지금과 같다. 예외를 내지 않는다. 도는 검증 명령에 하는 일도 지금과 같다
  - 처리기는 시작할 때 SIGTERM을 기본 동작으로 먼저 돌려놓는다. 줄을 남기는 동안 두 번째 신호가 오면 바로 죽는다
  - 끝나서 줄을 남기는 길에 들어가면 처리기를 먼저 푼다. 한 번 도는 데 두 줄이 남지 않는다
  - 부르는 쪽이 SIGTERM을 무시하게 해 두었으면 그대로 둔다. 처리기를 못 달아도 게이트는 그대로 돈다
  - SIGKILL은 못 잡는다. 함수의 설명 글에 적는다
- `plugins/claude-harness/records.json`: `values`의 `origin` 칸 `gate` 뜻 끝에 「시간 제한 등으로 바로 죽으면(SIGKILL) 줄이 없다」를 더한다
- `tests_pass.py`: `verify`에 적힌 폴더가 없어서만 실패했으면 결과를 `error`로 적는다. 돌린 명령이 하나라도 실패했으면 전처럼 `blocked`다. 출력과 종료 코드는 그대로다. `local_verify.py`가 같은 때 `error`로 적는 것과 맞춘다
- `fact_use.py`: 지금 폴더가 지워져 `os.getcwd()`가 실패해도 `fact_use:` 한 줄과 종료 2로 끝난다. 경로를 내지 않는다
- `plugins/claude-harness/skills/conductor/references/dispatch.md`의 `**나중에 넘기는 사실은`으로 시작하는 문단에서 「지휘가 스스로 알게 된 사실도 같다. 」를 지운다. 같은 파일의 「세컨드브레인에서 고른 사실만 적는다」와 어긋난다(글 리뷰 1ec0e15-1)

글을 고치는 것과 코드를 고치는 것은 따로 커밋한다.

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 통과
- `python3 scripts/hook-scenes.py`에서 검증 세션이 더한 장면이 통과한다: 게이트가 SIGTERM으로 끊겨도 한 줄 · 폴더가 없어서만 실패 · 폴더 없음과 명령 실패가 같이 있음 · 지금 폴더가 지워짐
- `python3 scripts/hook-scenes.py --records` 어긋남 0

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 `scripts/hook-scenes.py`를 돌리지 않는다(`--records`도 같다).
2. 단언이 수용 조건의 Then 문장을 그대로 보는지 읽고, `docs/plans/plugin-observe-2026-12-29/ARCHITECTURE.md`의 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/record-contract/index.json`의 이 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · **테스트 파일 수정**(`dotfiles/tests/` · `kits/`) 금지. 새 테스트 파일을 만들지 않는다. `scripts/hook-scenes.py`는 검증 세션이 쓴다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)와 `~/.config/claude-harness`(실제 기록)를 읽거나 쓰지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 설치된 플러그인 사본은 고치지 않는다. 손으로 돌려 볼 때는 `CLAUDE_HARNESS_HOOK_LOG`를 임시 폴더의 파일로 준다.
- 이미 있는 칸과 키를 빼거나 뜻을 바꾸지 않는다(R-1). 그래야 풀리면 `blocked`로 알린다.
- 이 레포는 공개다. 사람 이름 · 개인 컴퓨터의 경로 · 지휘 자리의 내용을 쓰지 않는다.
- 새 main을 받다가 이 파일들이 충돌하면 풀지 않고 알린다. 다른 트랙도 고칠 수 있다.
