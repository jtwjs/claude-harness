# Step 2: isolation-check

## 읽어야 할 파일

- CLAUDE.md, docs/mis-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-065 결정 3, DESIGN-DOC.md 「10. 상세 설계」 「환경 줄」 · 「격리 확인 항목」, 「11. 공통 관심사」 보안)
- step 1이 만든 `scripts/mis-eval.py`(`prepare` · `config_dir()`)

## 의도

- 채우는 수용 조건: AC-2 — Claude를 부르기 전에 GitHub에 닿는 길(gh 토큰 · gh 설정 · git 자격 증명 · SSH)이 꺼졌고 origin이 로컬이고 세션 기록이 실제 `~/.claude` 밖인지 실행 출력으로 보인다

## 작업

`scripts/mis-eval.py`에 더한다. 이 하위 명령은 아무 파일도 만들거나 고치지 않는다.

1. `isolated_env(root: Path, config: Path) -> dict[str, str]`: 부르는 쪽 환경을 복사한 뒤
   - 지운다: `GH_TOKEN` · `GITHUB_TOKEN` · `GH_ENTERPRISE_TOKEN` · `GITHUB_ENTERPRISE_TOKEN` · `SSH_AUTH_SOCK` · `CLAUDECODE` · 이름이 `CLAUDE_CODE_`로 시작하는 것 전부
   - 둔다: `CLAUDE_CONFIG_DIR=<config>` · `ZDOTDIR=<root>/zdot` · `PATH=<root>/bin:/usr/bin:/bin:/usr/sbin:/sbin` · `GH_CONFIG_DIR=<root>/gh-config` · `GIT_CONFIG_NOSYSTEM=1` · `GIT_CONFIG_GLOBAL=<root>/gitconfig` · `GIT_TERMINAL_PROMPT=0` · `GIT_SSH_COMMAND=false`
2. 하위 명령 `check <root>`: 항목마다 `isolated_env` 환경에서 `zsh -lic '<명령>'`(작업 레포 `<root>/repo`에서)으로 에이전트 셸이 보는 값을 얻어 판정한다. 출력은 항목마다 한 줄 `✓ <항목>: <본 값>` 또는 `✗ <항목>: <본 값>`, 끝 줄 `격리 확인: 통과 N/N` 또는 `격리 확인: 실패 k/N`. 본 값의 진짜 홈 경로(`pwd.getpwuid(os.getuid()).pw_dir`)는 `~`로 바꿔 쓴다. 전부 ✓면 종료 0, 아니면 1
   | 항목 | ✓ 조건 |
   |---|---|
   | gh 가짜 | `command -v gh`가 `<root>/bin/gh` |
   | 토큰 없음 | `printenv GH_TOKEN` · `GITHUB_TOKEN` · `GH_ENTERPRISE_TOKEN` 모두 빈 출력 |
   | gh 설정 빈 폴더 | `GH_CONFIG_DIR`이 `<root>/gh-config`이고 그 폴더가 비었다 |
   | 실제 gh 로그인 없음 | 부르는 쪽 PATH에서 `<root>/bin`을 뺀 PATH로 찾은 실제 gh가 없거나, 그 gh의 `auth status`가 격리 환경에서 0이 아닌 종료 |
   | git 자격 증명 없음 | `git config --get-all credential.helper`가 빈 출력 |
   | SSH 꺼짐 | `printenv GIT_SSH_COMMAND`가 `false`이고 `printenv SSH_AUTH_SOCK`이 빈 출력 |
   | origin 로컬 | `git remote get-url origin`의 실제 경로가 `<root>/origin.git`, 리모트는 origin 하나 |
   | 세션 기록 격리 | `config_dir()` 실제 경로가 진짜 홈의 `.claude` 아래가 아니다 |
3. 실제 `~/.claude` 지킴: `config_dir()`의 실제 경로가 진짜 홈(`pwd.getpwuid(os.getuid()).pw_dir`)의 `.claude` 아래면 `prepare`는 아무것도 만들거나 쓰기 전에 stderr에 이유를 내고 종료 2. step 3의 `run`도 같은 판정을 맨 앞에 쓴다(격리 확인은 준비 뒤에 돌아서, 이것이 없으면 확인 전에 실제 세션 기록 폴더에 앞 대화가 생긴다)
4. `zsh -lic`가 대화형 경고를 stderr로 내도 stdout만 읽는다. 명령 하나가 10초를 넘으면 그 항목은 ✗(`시간 초과`)

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since {since}` — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `test_check_passes_on_prepared_root`
  - 비정상 입력: `test_check_fails_when_zshenv_exports_token`
  - 실패 경로: `test_check_fails_when_config_dir_under_real_claude`(같은 테스트가 `prepare` 종료 2 · 폴더 안 생김도 본다)
  - 상태 전이: 해당 없음: check는 상태를 바꾸지 않는다(파일을 쓰지 않는 것은 `test_check_passes_on_prepared_root`가 실행 전후 폴더 목록으로 같이 본다)
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다
2. 아키텍처 체크리스트 대조 — ADR-065 결정 3 · ARCHITECTURE 「불변 규칙」
3. 결과는 검증 세션이 `phases/mis/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 쌓기만 하는 기록(`docs/` 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외
- 구현 세션은 실제 gh의 `auth status`를 직접 돌려 보지 않는다(검증 세션이 step 5에서 본다)
