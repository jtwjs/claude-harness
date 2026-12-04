# Step 1: local-verify-script

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/local-ci-2026-12-04/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」의 `scripts/local-verify.sh` 1~7과 ADR-034 결정 1이 이 step의 정본이다)
- `scripts/release.sh` 1~25줄 (개발 쪽 스크립트 머리 주석 · `set -euo pipefail` · 루트로 가기 · `die` 꼴. 이 step에서는 고치지 않는다)
- `plugins/claude-harness/hooks/lib/pr_merge_ok.py` 115~121줄 (머지 확인 훅이 커밋 상태를 읽는 곳. 고치지 않는다)
- `.claude/rules/non-obvious-patterns.md` (`$(...)` 안에서 `case`를 쓰지 않는다)
- `hooks/tests/local-verify.sh` (이 step의 테스트, 검증 세션이 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-3
- 이유: PR CI가 없어도 머지 확인 훅이 읽을 체크를, 평소 검증이 통과했을 때만 그 커밋에 붙인다. 실패 · 변경 남음이면 체크가 없는 쪽으로 끝나야 머지 확인 훅이 확인 창으로 보낸다.

## 작업

### `scripts/local-verify.sh`를 새로 만든다

bash 스크립트, 인자 없음. 실행 권한을 준다(`chmod +x`). 맨 위에 하는 일 · 쓰는 법 · 종료 코드를 적은 주석을 둔다(`release.sh` 머리 꼴). 근거로 ADR-034를 적는다.

순서(설계서 「10. 상세 설계」 그대로):

1. 레포 루트로 간다: `ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` · `cd "$ROOT"`
2. `git status --porcelain`이 비지 않으면 「커밋 안 된 변경이 있다 — 검증한 내용과 커밋이 달라진다」를 오류 출력에 쓰고 종료 1. 테스트를 돌리지 않는다
3. 머리 sha(`git rev-parse HEAD`)를 기억한다. 브랜치 시작점은 `git merge-base HEAD origin/main`이다. 못 구하면 종료 1. `git fetch`는 하지 않는다
4. `bash hooks/test.sh --since <시작점>`을 돌리고 표준 출력 · 오류 출력을 임시 파일(`mktemp`)에 받는다. 종료 코드가 0이 아니면 출력 마지막 10줄을 보이고 「평소 검증 실패 — 체크를 올리지 않는다」로 종료 1
5. 머리 sha가 3과 같고 `git status --porcelain`이 비었는지 다시 본다. 아니면 「검증 중 머리 커밋이나 트리가 바뀌었다」로 종료 1
6. 커밋 상태를 올린다:
   `gh api -X POST "repos/{owner}/{repo}/statuses/<머리 sha>" -f state=success -f context=local-test -f description="평소 검증 --since <시작점 7자> · <출력 마지막 줄>"`
   실패하면 「체크를 못 올렸다 — 이 레포에 쓰기 권한이 있는 gh 계정으로 다시」로 종료 1
7. 「PR 본문에 붙일 끝:」 한 줄 뒤에 출력 마지막 10줄을 보이고 종료 0
- 임시 파일은 어떤 이유로 끝나든 지운다(`trap ... EXIT`)

고정할 규칙:

- 평소 검증이 실패하거나 트리에 변경이 남았으면 `gh api`를 부르지 않는다(ADR-034 결정 1)
- 커밋 상태 설명에는 시작점 sha 7자와 출력 마지막 줄(「통과 N · 실패 M」)만 넣는다. 사람 이름 · 홈 경로 · 출력 원문은 넣지 않는다(설계서 「11. 공통 관심사」)
- context 이름 · 상태 값은 ADR-034 결정 1을 따른다
- 루트 `CLAUDE.md` 「구조」: 개발 쪽 → 플러그인 방향만 된다. 이 스크립트는 플러그인 파일을 source하지 않는다
- `.claude/rules/non-obvious-patterns.md`: `$(...)` 안에서 `case`를 쓰지 않는다(macOS `/bin/bash` 3.2). 테스트가 `/bin/bash`로 돌린다

가린 샘플(테스트의 가짜 `gh` 기록 한 줄, 값은 가짜):

```
api -X POST repos/{owner}/{repo}/statuses/0123456789abcdef0123456789abcdef01234567 -f state=success -f context=local-test -f description=평소 검증 --since 89abcde · 통과 3 · 실패 0
```

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(`.claude/harness.json` `verify.$step.test`). 이 step의 테스트 `hooks/tests/local-verify.sh`가 포함된다
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: 해당 없음: 인자가 없는 스크립트다
  - 비정상 입력: `local_verify_dirty_tree_no_run`
  - 실패 경로: `local_verify_fail_no_status`
  - 상태 전이: `local_verify_pass_posts_head`
  - 동시성: 해당 없음: 한 트랙이 한 브랜치에서 한 번에 하나를 돌린다. 검증 중 머리가 바뀌면 5에서 멈추고, 체크가 없는 쪽으로 끝난다

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/local-ci-2026-12-04/ARCHITECTURE.md`의 「경계 · 의존 방향」 · 「불변 규칙」, 짝 테스트 존재.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/local-ci/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다, `sdd` 「② IMPLEMENT」):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 스크립트를 실제 GitHub에 돌려 보지 않는다(실제 PR 체크는 검증 세션이 마무리 때 본다). `gh api`로 커밋 상태를 직접 올리지 않는다
