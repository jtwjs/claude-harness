# Step 3: var-hangul-notice

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/doctor-2026-12-25/PRD.md: 「무엇을」 · 「수용 조건」의 AC-4 · AC-5
- docs/plans/doctor-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-4 · R-6 · R-10 · 「상세 설계」의 「변수 뒤 한글 알림」
- docs/plans/doctor-2026-12-25/ADR.md: 「변수 뒤 한글 알림」
- docs/hook-authoring.md
- plugins/claude-harness/hooks/worktree-read-first.sh (머리 주석과 빠른 길의 꼴)
- plugins/claude-harness/hooks/lib/identifier_check.py: `_heredoc_delim` · `_mask`(겹침을 쌓는 법)
- plugins/claude-harness/hooks/hooks.json
- docs/after-install.md: 「훅이 도는 곳」 · 「python3이 없을 때」

## 의도

- 채우는 수용 조건: AC-4 · AC-5 — 셸이 변수 이름을 잘못 읽어 값이 빈 것을 세션이 알게 한다
- `tdd: false` — 이 레포에는 새 테스트를 쓰지 않는다(ADR-072).

## 작업

- 새 파일 `plugins/claude-harness/hooks/var-hangul.sh`와 본체 `plugins/claude-harness/hooks/lib/var_hangul.py`. `hooks.json`의 `PreToolUse` `Bash` 묶음 끝에 더한다. step 2의 `HOOK_INPUT` 약속을 따른다.
- 머리 주석은 훅 작성 기준의 틀을 다 채운다. 배경 사고: 다른 세션을 여는 명령의 첫 지시에 `"$B를 읽고 …"`라고 써서 파일 경로 자리가 비었다. 틀리는 방향: 덜 알리기.
- 빠른 길: 입력에 `$` 글자가 없으면 python3을 띄우지 않고 끝난다. `$이름` 바로 뒤에 ASCII가 아닌 바이트나 `\u`가 오는 자리가 없을 때도 띄우지 않는다. 이 확인은 `LC_ALL=C grep` 한 번으로 한다.
- 본체는 표준 입력의 JSON에서 `tool_input.command`만 본다. 함수 둘로 나눈다.
  - `visible(command) -> str`: 셸이 값을 넣지 않는 글자를 빈칸으로 가린 글. 가리는 것은 작은따옴표 안 · `$'…'` 안 · 역슬래시로 막은 글자 · 끝 표시에 따옴표나 역슬래시가 있는 heredoc의 본문이다
  - `names(command) -> list`: `$` 뒤 영문이나 `_`로 시작하는 이름 바로 뒤에 한글(음절과 자모)이 오는 자리의 (변수 이름, 붙은 한글 첫 글자들). 같은 이름은 한 번만 낸다
- 큰따옴표 안의 `$( … )`는 안쪽에서 따옴표를 새로 센다. 커밋 메시지에 흔한 `"$(cat <<'EOF' … EOF … )"` 안의 본문은 가려야 한다. 큰따옴표 안의 작은따옴표는 보통 글자다.
- 훅들이 같이 쓰는 `mask_quotes`는 큰따옴표 안도 가려서 쓰지 못한다. 이 까닭을 머리 주석에 한 줄로 적는다.
- 찾으면 표준 출력에 JSON 한 줄을 낸다: `hookSpecificOutput` 안에 `hookEventName` `PreToolUse`와 `additionalContext`. 허락이나 거절 칸(`permissionDecision`)은 넣지 않는다. 종료 0이다.
- 알림 글자. 이름이 셋보다 많으면 셋까지만 쓰고 뒤에 `외 N개`를 붙인다.

  ```text
  [var-hangul] $B 바로 뒤에 한글이 붙어 셸이 변수 이름을 잘못 읽는다. 값이 비었을 수 있다. ${B}처럼 중괄호로 감싼다. 이 명령이 빈 값으로 쓰거나 보낸 것이 있으면 고친다.
  ```

- 훅 기록의 결과 낱말: `noword`(빠른 길) · `nopython` · `pass` · `notice` · `error`. 상세 칸에는 걸린 이름의 수만 적는다. 변수 이름과 명령 글은 적지 않는다.
- python3이 없음 · 입력을 못 읽음 · 본체 예외면 아무것도 내지 않고 종료 0이다.
- `docs/after-install.md` 「훅이 도는 곳」의 모든 레포 목록에 한 줄을 더한다: `` - `var-hangul`(명령의 변수 바로 뒤에 한글이 붙었을 때 알리기만 한다. 막지 않는다) ``
- `scripts/hook-scenes.py`에 장면을 더한다. 알리는 쪽과 안 알리는 쪽을 모두 넣는다.
  - 알린다: 큰따옴표 안 · 따옴표 밖 · 따옴표 없는 끝 표시의 heredoc 본문 · 큰따옴표 안의 작은따옴표 안 · 한 명령에 작은따옴표 안과 큰따옴표 안이 같이 있음
  - 안 알린다: 작은따옴표 안 · 따옴표 친 heredoc 본문 · `"$(cat <<'EOF' … )"` 안 본문 · `${B}` 뒤 한글 · 역슬래시로 막은 `$` · `$1` 뒤 한글 · 변수와 한글 사이에 빈칸
  - 작업 폴더에 표준 모듈과 이름이 같은 파일이 있는 장면 하나(`fake` 함수)

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0 (`verify.test`)
- `python3 scripts/hook-scenes.py` 종료 0. 위 장면이 모두 들어 있다
- 모든 장면의 종료 코드가 0이다
- 검증 세션이 2026-12-25에 모은 실제 명령에 넣어, 걸린 것을 하나씩 읽고 잘못 알린 수를 센다. 열에 하나를 넘으면 켜지 않고 멈춘다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 구현 세션은 판정 스크립트와 `scripts/hook-scenes.py`를 돌리지 않는다. `bash scripts/syntax-check.sh`와, 고친 파일을 임시 폴더에서 한두 번 불러 보는 것은 해도 된다.
2. 검증 세션이 ARCHITECTURE.md 「불변 규칙」과 대조한다.
3. 결과는 검증 세션이 `phases/doctor-blocks/index.json`에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일 수정 · `.claude/harness.json` 수정 금지. 버전 파일 셋은 검증 세션이 마지막에 올린다.
- 쌓기만 하는 기록(`docs/plans/` · ADR 본문 · `phases/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다.
- 가드를 비켜 가는 꼴을 찾으면 코드 주석 · 커밋 메시지에 쓰지 않는다. 검증 세션에 메시지로 보낸다.
