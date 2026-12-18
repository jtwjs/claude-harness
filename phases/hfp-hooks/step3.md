# Step 3: heredoc-data

## 읽어야 할 파일

- CLAUDE.md, docs/hfp-2026-12-18/{PRD,ARCHITECTURE,ADR}.md (ADR-069 결정 4가 이 step의 계약)
- docs/hfp-2026-12-18/DESIGN-DOC.md 「8. 상황별 동작」 · 「7. 대안 비교」 · 「10. 상세 설계」 비밀 파일 차단 훅 절
- `plugins/claude-harness/hooks/block-dangerous-bash.sh` 1-95행(패턴 맞추기 인라인 파이썬)
- `plugins/claude-harness/hooks/deny-patterns.yaml` 머리 주석 · `rm-recursive-force` · `secret-file-read` 항목
- `plugins/claude-harness/hooks/lib/identifier_check.py`의 `_heredoc_delim` · `_mask`(heredoc 본문 읽는 자리) · `segments` · `strip_prefix`
- `plugins/claude-harness/hooks/lib/worktree_session.py` 13행 근처(같은 모듈을 불러오는 꼴)
- `docs/hook-authoring.md`
- 이 step 테스트: 새 파일 `hooks/tests/heredoc-data.sh`(검증 세션이 커밋한다. `hooks/test.sh`의 `check_deny`를 쓴다)

## 의도

- 채우는 수용 조건: AC-7 · AC-8 — 실행되지 않는 heredoc 데이터 줄의 `cat .env` · `rm -rf` 글자로 막던 오탐을 없앤다. 셸이 본문을 받거나 실행할 수 있는 꼴은 지금처럼 막는다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`: 새 함수 `heredoc_spans(cmd: str) -> list[tuple[int, int]]`
  - heredoc 본문 구간 `[시작, 끝)` 목록. 본문은 heredoc 연 줄 다음 줄부터 끝 표시 줄 앞까지다(끝 표시 줄은 넣지 않는다)
  - 읽기 규칙은 `mask_quotes`와 같다: 따옴표 안 · `((`/`$((` 산술 안의 `<<`는 heredoc이 아니다, `<<<`는 아니다, `<<-`는 줄 앞 탭을 떼고 끝 표시를 본다, `$(…)` 안에서는 `<끝표시>)`도 끝이다, 끝 표시를 끝까지 못 찾은 heredoc은 구간을 내지 않는다
  - 구현은 `_mask` 안 heredoc 읽기 자리에서 구간을 모으는 식이어도 된다. 단 `mask_quotes(cmd)`의 결과 글자는 바뀌면 안 된다
- `plugins/claude-harness/hooks/block-dangerous-bash.sh` 인라인 파이썬(30-87행):
  - 셸에서 `SCRIPT_DIR`을 환경 변수(예: `LIB_DIR="$SCRIPT_DIR/lib"`)로 넘기고, 파이썬에서 `sys.path.insert(0, LIB_DIR)` 뒤 `import identifier_check`
  - `data_cmd = blank_heredoc_data(cmd)`를 만든다. 패턴마다 `target` 기본값을 `cmd` 대신 `data_cmd`로 둔다. `ignore_quoted` · `exclude` · `match_all`도 이 `target`으로 본다
  - `blank_heredoc_data(cmd)`(인라인 파이썬 안 함수): 아래 비우지 않는 조건이면 `cmd` 그대로. 아니면 `heredoc_spans`의 구간마다 줄바꿈이 아닌 글자를 지운다(줄 수는 그대로). 불러오기 · 읽기에서 예외가 나면 `cmd` 그대로
  - 비우지 않는 조건(하나라도): `identifier_check.segments(cmd)`의 조각마다 가린 조각(`masked`)을 공백으로 나눈 낱말에서
    - 경로를 뗀 이름(`os.path.basename`)이 `sh` · `bash` · `zsh` · `dash` · `ksh` · `ssh` · `source` · `.` · `eval` · `exec` · `xargs`인 낱말이 있다
    - `strip_prefix` 뒤 첫 낱말(명령 자리)이 `/` · `./` · `../` · `~/` · `$` · 백틱으로 시작한다
- `plugins/claude-harness/hooks/deny-patterns.yaml`: 패턴 글자는 바꾸지 않는다. `rm-recursive-force`(69-70행 근처) · `secret-file-read`(83행 근처) 주석의 「지나치게 막는 꼴」에서 heredoc 본문 줄을 빼고, 한 줄을 더한다: 「heredoc 본문은 훅이 맞추기 전에 비운다. 명령에 셸 낱말(sh · bash · zsh · dash · ksh · ssh · source · . · eval · exec · xargs)이나 경로로 부르는 명령이 있으면 비우지 않는다(ADR-069)」. `block-dangerous-bash.sh` 머리 주석에도 한 줄
- `hooks/test-map.tsv`는 검증 세션이 테스트 커밋에 넣는다. 고치지 않는다
- 가린 샘플(재현 꼴, 경로는 가짜):
  - `cat > /tmp/fake/n.md <<'EOF'` / `- 예: `` `cat .env` `` 는 막힌다` / `EOF`
  - `python3 - <<'PY'` / `s = 'x'` / `# (cat .env) 예시` / `PY`

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `hd-data-line-start-pass`(본문 줄 처음 `cat .env`) · `hd-data-backtick-pass`(본문의 `` `cat .env` ``) · `hd-data-rm-pass`(본문 `rm -rf x`) · `hd-python-comment-pass`(`python3 - <<PY` 본문 주석)
  - 비정상 입력: `hd-unclosed-still-block`(끝 표시 없는 heredoc 본문 `cat .env` → 종료 2)
  - 실패 경로: `hd-real-read-still-block`(`cat .env` · `cd /tmp && cat .env` · `echo x | head .env` · heredoc 끝난 뒤 줄 `cat .env` · heredoc 첫 줄 `<<'EOF' && cat .env` → 종료 2)
  - 상태 전이: `hd-shell-fed-still-block`(`bash <<EOF` · `ssh h <<EOF` · `sudo bash <<EOF` 본문 `rm -rf /x` · `cat <<EOF | bash` · 쓴 뒤 `bash x.sh` · 쓴 뒤 `./x.sh` · `$(cat <<EOF` 명령 자리 → 종료 2)
  - 동시성: 해당 없음: 훅은 호출마다 입력만 읽는다
- 기존 `hooks/test.sh` 본문 deny 케이스 · `hooks/tests/rm-recursive-force.sh` · `hooks/tests/identifier-check.sh` · `hooks/tests/worktree-guard.sh` 그대로 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `bash -n` · `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/hfp-2026-12-18/ARCHITECTURE.md` 불변 규칙(패턴 글자 그대로 · 불러오기 실패면 비우지 않음 · 셸 · 경로 명령이 있으면 비우지 않음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/hfp-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `mask_quotes` · `_heredoc_delim` · `strip_prefix` · `git_sub` · `segments`의 시그니처 · 결과를 바꾸지 않는다(다른 훅이 쓴다).
- 셸 파일: 「셸 스크립트의 `$(...)` 안에서는 `case`를 쓰지 않는다.」(레포 `.claude/rules/non-obvious-patterns.md`)
- 이 step만의 멈춤 조건: 데이터 줄을 통과시키려면 `hd-shell-fed-still-block` · `hd-real-read-still-block` 꼴 하나라도 통과해야 하면 고치지 않고 검증 세션에 보고한다(멈출 조건).
