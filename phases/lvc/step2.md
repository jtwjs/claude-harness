# Step 2: harness-wrapper

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/lvc-2026-12-06/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (ADR-039 결정 5가 이 step의 정본이다)
- `scripts/local-verify.sh` (지금 스크립트. 이 step에서 껍데기로 바꾼다)
- `plugins/claude-harness/scripts/local_verify.py` (step 1에서 만든 공용 스크립트. 고치지 않는다)
- `.claude/harness.json` (하네스 레포 `verify`: lint 없음 · `test` = `bash hooks/test.sh` · `$step.test` = `bash hooks/test.sh --since {since}`)
- `hooks/tests/local-verify.sh` (이 step의 테스트. 검증 세션이 껍데기용으로 고쳐 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-9
- 이유: 같은 일을 하는 스크립트가 둘이면 한쪽이 낡는다. 하네스 레포 트랙은 지금처럼 `bash scripts/local-verify.sh`를 돌리고, 실제 일은 공용 스크립트가 한다

## 작업

### `scripts/local-verify.sh`를 껍데기로 바꾼다

- bash, 인자 없음. 머리 주석: 하는 일(공용 스크립트를 부른다) · 쓰는 법 · 종료 코드(0 올렸다 · 1 안 올렸다. 3은 PR CI가 있을 때인데 이 레포에는 없다) · 근거 ADR-034 · ADR-039 결정 5
- 레포 루트로 간다: `ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` · `cd "$ROOT"`
- `exec python3 plugins/claude-harness/scripts/local_verify.py`
- 그 밖의 일(검사 · gh 호출)은 이 파일에 두지 않는다

고정할 규칙:

- 루트 `CLAUDE.md` 「구조」: 개발 쪽 → 플러그인 방향만 된다. 이 껍데기가 플러그인을 부르는 것은 그 방향이다
- `.claude/rules/non-obvious-patterns.md`: `$(...)` 안에서 `case`를 쓰지 않는다(macOS `/bin/bash` 3.2). 테스트가 `/bin/bash`로 돌린다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(검증 세션이 판정한다). `hooks/tests/local-verify.sh`가 포함된다
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: 해당 없음: 인자가 없는 껍데기다
  - 비정상 입력: `local_verify_dirty_tree_no_run`
  - 실패 경로: `local_verify_fail_no_status`
  - 상태 전이: `local_verify_pass_posts_head`
  - 동시성: 해당 없음: 머리 바뀜은 공용 스크립트 테스트(`plugin_lv_head_moved_no_status`)가 본다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트를 돌리지 않는다. `bash -n`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lvc-2026-12-06/ARCHITECTURE.md`의 「경계 · 의존 방향」, 짝 테스트 존재.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lvc/index.json`의 해당 step에 적는다:
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 레포 `CLAUDE.md` · `README.md`는 고치지 않는다(명령 글자 `bash scripts/local-verify.sh`가 그대로라 고칠 것이 없다). 고쳐야 한다고 보면 멈추고 알린다
