# Step 2: idc-body-var

## 읽어야 할 파일

- CLAUDE.md, docs/hfp-2026-12-18/{PRD,ARCHITECTURE,ADR}.md (ADR-069 결정 2가 이 step의 계약)
- docs/hfp-2026-12-18/DESIGN-DOC.md 「8. 상황별 동작」 · 「10. 상세 설계」 식별자 검사 훅 절 「변수 풀기」
- `plugins/claude-harness/hooks/lib/identifier_check.py` 전체(특히 `scan_segments` · `body_files` · `check_body_file` · `ENV_ASSIGN` · `words_of` · `resolve`)
- 이 step 테스트: `hooks/tests/identifier-check.sh` 끝의 「hfp 본문 변수」 절(검증 세션이 커밋한다)

## 의도

- 채우는 수용 조건: AC-4 · AC-5 · AC-6 — 같은 명령 앞에서 글자 값으로 넣은 변수로 본문 파일을 넘기면 그 파일을 읽어 검사한다. 못 푸는 변수는 막고 고칠 방법을 알린다

## 작업

- `plugins/claude-harness/hooks/lib/identifier_check.py`만 고친다
- `scan_segments`가 조각을 차례로 읽으며 글자 변수 표(이름 → 값)와 「못 푸는 이름」 모음을 쌓는다
  - 조각의 낱말(`words_of(orig)`)이 맨 앞 `export` 하나를 빼고 모두 `ENV_ASSIGN` 꼴(`NAME=값`)이면 대입 조각이다. 그 조각 원문에 `$` · 백틱이 없으면 이름마다 표에 넣는다(값은 `=` 뒤, shlex가 따옴표를 벗긴 값). 원문에 `$` · 백틱이 있으면 그 조각의 이름을 모두 「못 푸는 이름」에 넣는다
  - 대입 조각은 그 뒤 갈래(cd · gh · git)로 가지 않고 다음 조각으로 넘어간다
  - 앞에 붙은 대입(`B=x gh pr create …`)은 대입 조각이 아니다(셸에서도 그 명령의 `$B`는 옛 값이다)
- 명령 원문 전체를 한 번 보고 「못 푸는 이름」을 더한다
  - `(?<![A-Za-z0-9_$])NAME=`이 두 번 이상 나오는 이름
  - `for` · `select` · `read` · `local` · `declare` · `typeset` · `readonly` · `mapfile` · `readarray` · `getopts` · `let` · `unset` 뒤(옵션 낱말을 건너)에 그 이름이 나오면, 그리고 `printf -v NAME`
- gh 쓰기 갈래: `body_files(toks)`의 값마다
  - 값에 `$` · 백틱이 없으면 지금과 같다
  - 있으면 `$NAME` · `${NAME}`(NAME = `[A-Za-z_][A-Za-z0-9_]*`)을 표의 값으로 바꾼다. 「못 푸는 이름」이거나 표에 없는 이름이면 못 푼 것이다. 바꾼 뒤에도 `$` · 백틱이 남으면 못 푼 것이다
  - 풀었으면 지금처럼 `check_body_file(chk, resolve(cur, 푼 값))`
  - 못 풀었으면 `check_body_file`을 부르지 않고 `chk.hits.append(("본문 파일 경로를 풀 수 없다 — 경로를 글자로 넘긴다", None))`
- 알림에 변수 이름 · 값 · 경로를 넣지 않는다
- 훅 프로세스의 환경 변수(`os.environ`)로 풀지 않는다(ADR-069 결정 2)
- 가린 샘플(실제 세션 꼴, 경로는 가짜):
  - `cd /tmp/fake/repo && B=/tmp/fake/scratch/pr-body.md && sed -i '' 's/A/B/' $B && grep -c X $B; gh pr create --base main --title "t" --body-file $B`
  - `S=/tmp/fake/scratch` 줄바꿈 `gh pr create -R o/r --base main --head f --title "t" --body-file $S/pr-body.final.md`

## Acceptance Criteria

- `verify.$step.test`: `bash hooks/test.sh --since <브랜치 시작점>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `idc-bodyvar-literal-pass`(`$B` · `"$B"` · `${B}` · `$S/body.md` · `export B=…` 꼴, 깨끗한 본문 → 종료 0)
  - 비정상 입력: `idc-bodyvar-unresolvable-block`(`B=$(mktemp)` · 넣지 않은 `$B` · 두 번 넣은 `B` · `for B in …` · 앞에 붙은 대입 → 종료 2 · 「본문 파일 경로를 풀 수 없다」)
  - 실패 경로: `idc-bodyvar-word-block`(낱말 든 본문을 `$B`로 넘김 → 종료 2 · 「본문 파일」 줄)
  - 상태 전이: `idc-bodyvar-cd-relative`(`cd <폴더> && B=body.md && gh … --body-file $B` → 그 폴더 기준으로 읽어 종료 0)
  - 동시성: 해당 없음: 훅은 호출마다 입력만 읽는다
- 기존 `hooks/tests/identifier-check.sh` 케이스 그대로 통과

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/hfp-2026-12-18/ARCHITECTURE.md` 불변 규칙(못 푸는 변수는 막는다 · 알림에 값 · 경로 없음).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/hfp-hooks/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정** 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- `mask_quotes` · `_heredoc_delim` · `strip_prefix` · `git_sub`의 시그니처 · 결과를 바꾸지 않는다(다른 훅이 쓴다).
- 이 step만의 멈춤 조건: 못 푼 변수를 통과시켜야 테스트가 맞는 꼴이 보이면 고치지 않고 검증 세션에 보고한다(멈출 조건).
