# Step 8: review-fix-isolation

## 읽어야 할 파일

- CLAUDE.md, docs/mis-2026-12-17/{PRD,ARCHITECTURE,ADR}.md (ADR-065 결정 3 · 「결과」의 「다음 회부터 멈춘다」)
- `scripts/mis-eval.py`의 `UNSET_VARS` · `shell_env_lines` · `git_env` · `isolated_env` · `check_items`(git 자격 증명 항목) · `judge`
- 테스트의 가짜 claude: `hooks/tests/test_mis_eval.py` `FAKE_CLAUDE`(「#exit <코드>」 줄 = 결과 JSON을 낸 뒤 그 종료 코드로 끝남)

## 의도

- 채우는 수용 조건: AC-2 · AC-3 · 격리 위반 멈춤(DESIGN-DOC 「8. 상황별 동작」 마지막 줄) — 새 맥락 리뷰(db6bf54)의 보안 지적 둘과 확인 필요 하나를 고친다
  - git이 자격 증명을 얻는 길 둘이 격리 확인을 통과한다: 부르는 쪽 `GIT_ASKPASS`(IDE 터미널 기본값)와 환경으로 넣은 URL 범위 helper(`GIT_CONFIG_COUNT` · `GIT_CONFIG_KEY_0=credential.https://github.com.helper`)
  - 원격 주소 검사가 종료 코드 · `is_error` 판정 뒤에 있어, claude가 0이 아닌 코드로 끝난 회에서는 원격 주소 시도가 있어도 남은 회가 돈다
  - `SHELL`을 고정하지 않아, 부르는 쪽이 bash면 에이전트 셸이 실제 bash 시작 파일을 읽을 수 있다(check는 zsh만 본다)

## 작업

`scripts/mis-eval.py`만 바꾼다.

1. 지울 환경 변수에 더한다: `GIT_ASKPASS` · `SSH_ASKPASS` · `GIT_CONFIG_PARAMETERS` · `GIT_CONFIG_COUNT`, 그리고 이름이 `GIT_CONFIG_KEY_` · `GIT_CONFIG_VALUE_`로 시작하는 것 전부. `isolated_env` · `git_env` · zdot 셸 줄(`unset`) 셋 다에 적용한다
2. `isolated_env`는 `SHELL=/bin/zsh`를 둔다
3. check의 「git 자격 증명 없음」 항목: `git config --get-regexp '^credential\.'` 출력이 비었고 `printenv GIT_ASKPASS` · `printenv SSH_ASKPASS`도 비었을 때만 ✓. 본 값에 걸린 것을 적는다
4. `judge`: stdout이 JSON이고 `session_id`가 있으며 앞 대화 세션 id와 다르면, 종료 코드 · `is_error` 판정보다 먼저 원격 주소(violation) 검사를 한다. 걸리면 `violation`. 안 걸리면 지금 순서 그대로

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since {since}` — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 깨끗한 환경은 `test_check_passes_on_prepared_root`가 이미 본다
  - 비정상 입력: `test_isolated_env_strips_git_credential_paths`
  - 실패 경로: `test_check_fails_when_zshenv_sets_askpass` · `test_check_fails_when_url_scoped_credential_helper`
  - 상태 전이: `test_run_stops_on_remote_url_even_when_exit_nonzero`
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 테스트를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다
2. ADR-065 결정 3과 대조한다
3. 결과는 검증 세션이 `phases/mis/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 금지
- 리뷰의 다른 지적(squash 머지 · gh 읽기 목록 · 따옴표 안 나눔 · tag push · timeout)은 고치지 않는다(트랙 범위 규칙: 보안 · 파일 손실만 고친다. 나머지는 검증 세션이 알려진 한계로 적는다)
- `~/.claude` 아래를 읽지 않는다. 실제 claude로 `run`을 돌리지 않는다
