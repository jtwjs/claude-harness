# Step 1: plugin-local-verify-script

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/lvc-2026-12-06/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」의 `local_verify.py` 1~11과 ADR-039 결정 1~4 · 6 · 7이 이 step의 정본이다)
- `scripts/local-verify.sh` (지금 하네스 레포 스크립트. 순서 · 메시지의 본보기. 이 step에서는 고치지 않는다)
- `plugins/claude-harness/skills/sdd/scripts/tests_pass.py` 22~48줄 (`verify`에서 단일 앱 · 앱별 · `$step.test`를 고르는 지금 규칙. import하지 않고 같은 규칙을 직접 쓴다, ADR-039 D5. 고치지 않는다)
- `plugins/claude-harness/scripts/base-branch.sh` (기준 브랜치를 정하는 한 곳. 같은 폴더에서 부른다. 고치지 않는다)
- `hooks/tests/plugin-local-verify.sh` (이 step의 테스트, 검증 세션이 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1 ~ AC-8
- 이유: CI 없는 설치 레포도 머지 가드의 「체크 전부 통과」를 채우게, 레포 `verify`의 lint · test가 통과한 머리 커밋에만 `local-test` 상태를 올린다. 실패 쪽은 늘 「상태 없음」이라 가드가 묻는다

## 작업

### `plugins/claude-harness/scripts/local_verify.py`를 새로 만든다

Python 3 표준 라이브러리만. 인자 없음(인자가 오면 쓰는 법 한 줄 + 종료 1). 지금 폴더의 git 레포에서 돈다. 맨 위 docstring에 하는 일 · 쓰는 법(`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/local_verify.py"`) · 종료 코드(0 올렸다 · 1 안 올렸다 · 3 PR CI가 있어 건너뛰었다) · 근거 ADR-039(하네스 레포)를 적는다. 실행 권한은 주지 않아도 된다(`python3`로 부른다).

순서(설계서 「10. 상세 설계」 그대로):

1. 레포 루트 `git rev-parse --show-toplevel`. 못 구하면 종료 1. 이후 명령은 루트 기준
2. 루트 `.github/workflows/` 안 `*.yml` · `*.yaml` 중 내용에 `pull_request` 글자가 든 파일이 있으면 「PR CI가 있다 — local-test를 올리지 않는다」 한 줄 + 종료 3. 아무 명령도 돌리지 않는다
3. `git status --porcelain`이 비지 않으면 「커밋 안 된 변경이 있다 — 검증한 내용과 커밋이 달라진다」 + 종료 1. 명령을 돌리지 않는다
4. 머리 sha(`git rev-parse HEAD`)를 기억한다
5. 루트 `.claude/harness.json`을 읽는다. 없거나 JSON이 아니면 종료 1
6. 명령 목록을 만든다
   - 앱: `verify`에서 `$`로 시작하지 않는 키의 값이 객체면 그 키가 폴더(앱별). 그런 키가 하나도 없으면 `verify` 자체가 폴더 `.`(단일 앱)
   - 앱마다 순서대로: `lint`(빈 문자열이 아닌 문자열일 때) → `test`. `test`는 그 앱의 `$step.test`가 빈 문자열이 아니고 7의 시작점이 있으면 `{since}`를 `shlex.quote(시작점)`으로 바꾼 그 명령, 아니면 `test`(빈 문자열이 아닐 때)
   - 목록이 비면 「검증할 명령이 없다(verify 에 lint · test 가 없다)」 + 종료 1
7. 브랜치 시작점(어느 앱이든 `$step.test`가 있을 때만 구한다): `bash <이 파일 폴더>/base-branch.sh <루트>`의 출력이 기준 브랜치. `git merge-base HEAD origin/<기준>`, 안 되면 `git merge-base HEAD <기준>`. 기준을 못 구하거나 둘 다 안 되거나 결과가 머리 sha와 같으면 시작점 없음(전체 `test`)
8. 명령마다 `▶ [<폴더>] <lint|test>` 한 줄을 내고, `subprocess.run(명령, shell=True, cwd=루트/폴더)`로 돌려 표준 출력 · 오류를 모은다. 폴더가 없거나 종료 코드가 0이 아니면 그 출력 끝 10줄을 보이고 「실패 — 상태를 올리지 않는다」 + 종료 1
9. 머리 sha가 4와 같고 `git status --porcelain`이 비었는지 다시 본다. 아니면 「검증 중 머리 커밋이나 트리가 바뀌었다」 + 종료 1
10. 상태를 올린다: `gh api -X POST repos/{owner}/{repo}/statuses/<머리 sha> -f state=success -f context=local-test -f description=<설명>` (`{owner}/{repo}`는 글자 그대로 넘긴다. gh가 레포 원격으로 푼다). 설명: `로컬 검증 통과 · lint·test · 앱 <앱 수>개 · 바뀐 부분(<시작점 7자> 이후)`, 시작점이 없으면 끝을 `전체`로. gh가 0이 아니면 「상태를 못 올렸다 — 이 레포에 쓰기 권한이 있는 gh 계정으로 다시」 + 종료 1
11. 「PR 본문에 붙일 끝:」 한 줄 뒤에 마지막 명령 출력 끝 10줄을 보이고 종료 0

고정할 규칙:

- 2 · 3 · 6(빈 목록) · 8 · 9 중 하나라도 걸리면 gh를 부르지 않는다(ADR-039 결정 1)
- 상태 설명에 폴더 이름 · 레포 경로 · 명령 출력을 넣지 않는다(ADR-039 결정 6)
- context · state 값은 ADR-039 결정 1을 따른다. 실패 상태는 올리지 않는다
- 루트 `CLAUDE.md` 「구조」: 플러그인 파일은 개발 쪽 파일(`hooks/test.sh` 등)을 부르지 않는다. 레포 `verify`에 적힌 명령만 돈다
- `tests_pass.py`를 import하지 않는다(ADR-039 D5)

가린 샘플(테스트의 가짜 `gh` 기록 한 줄, 값은 가짜):

```
api -X POST repos/{owner}/{repo}/statuses/0123456789abcdef0123456789abcdef01234567 -f state=success -f context=local-test -f description=로컬 검증 통과 · lint·test · 앱 1개 · 바뀐 부분(89abcde 이후)
```

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(`.claude/harness.json` `verify.$step.test`, 검증 세션이 판정한다). 이 step의 테스트 `hooks/tests/plugin-local-verify.sh`가 포함된다(표 `plugins/claude-harness/scripts/*` `{mentions}` · `hooks/tests/*.sh` `{self}`)
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: `plugin_lv_no_commands_no_status`
  - 비정상 입력: `plugin_lv_dirty_tree_no_run`
  - 실패 경로: `plugin_lv_lint_fail_no_status` · `plugin_lv_app_fail_no_status`
  - 상태 전이: `plugin_lv_pass_posts_head` · `plugin_lv_step_since` · `plugin_lv_pr_ci_skips`
  - 동시성: `plugin_lv_head_moved_no_status`

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/lvc-2026-12-06/ARCHITECTURE.md`의 「경계 · 의존 방향」 · 「불변 규칙」, 짝 테스트 존재.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/lvc/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다, `sdd` 「② IMPLEMENT」):
   - 성공 → `status:"completed"` + `summary`(1~2줄)
   - 판정 상한을 넘어 멈춤 → `status:"error"` + `error_message`
   - 판단 불가/차단 → `status:"blocked"` + `blocked_reason`

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 이름 · 경로를 일괄 바꿀 때도 고치지 않는다. 「옛 이름 grep 0」은 이 파일들을 빼고 센다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 이 step만의 멈춤 조건: 스크립트를 이 레포에서 진짜 gh로 돌려 보지 않는다(실제 환경 step은 검증 세션이 한다). `gh api`로 커밋 상태를 직접 올리지 않는다
