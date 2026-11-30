# Step 2: pick-added-map-lines

브랜치 `feature/test-trim`.

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `.claude/rules/non-obvious-patterns.md`, `docs/test-trim-2026-11-30/{PRD,ARCHITECTURE,ADR}.md`(ADR-030 「표에 줄만 더했을 때」)
- `hooks/test_pick.py`, `hooks/test-map.tsv`, `hooks/test.sh`의 `--since` 부분
- `hooks/tests/test-pick.sh`(검증 세션이 먼저 쓴 테스트. 구현 세션은 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-2 · AC-4 · AC-5 · AC-6 · AC-7
- 이유: 표에 줄만 더했을 때 관련 테스트만 돌린다. 판단할 수 없으면 전부 돌려서 테스트를 빠뜨리지 않는다.

## 작업

검증 세션이 먼저 한다(테스트 커밋)

- `hooks/tests/test-pick.sh`에 테스트 3개를 쓴다. 임시 git 레포에서 `test_pick.py`의 출력을 본다. 다른 입력의 테스트는 더 만들지 않는다.
- `hooks/test-map.tsv`에 `plugins/claude-harness/.claude-plugin/plugin.json<탭>all` 한 줄을 더하고, 머리 설명을 새 동작에 맞춘다. 새 테스트 파일에는 있던 `{self}` 줄이 맞는다.

구현 세션은 `hooks/test_pick.py`만 고친다

- 부르는 방법(`test_pick.py <커밋> <표 파일> <tests 폴더>`)과 출력 모양(`pick<탭>이유`와 묶음들, 또는 `all<탭>이유`)은 바꾸지 않는다.
- 바뀐 파일에 표 파일이 있을 때만 새로 판단한다. 고르는 방법은 ADR-030 「표에 줄만 더했을 때」의 1~4번이다. 값을 옮겨 적지 않았으니 그 절을 그대로 따른다.
- 표 파일의 경로는 인자로 받은 값에서 구해 바뀐 파일의 경로(레포 루트 기준)와 비교한다.
- 더한 줄을 검사할 때 「지금 있는 파일」은 git이 아는 파일 중 작업 트리에 있는 것과, 안 올린 새 파일이다.
- 더한 줄의 묶음은 그 glob에 맞는 파일로 펼친다. 지금의 `expand`를 쓴다.
- 경로 목록은 지금의 `git()`처럼 `-z`와 `core.quotePath=false`로 받는다. git이 실패하면 「없음」으로 보지 않고 전부 고른다.
- 표가 바뀌지 않았을 때의 동작은 그대로다.
- 머리말의 설명을 새 동작에 맞게 고친다.

## Acceptance Criteria

- `python3 -B -c 'import ast,sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' hooks/test_pick.py` 통과
- 구현 세션은 테스트를 따로 돌리지 않아도 된다. `hooks/test_pick.py`가 바뀌면 `bash hooks/test.sh --since HEAD`(`verify.$step.test`)가 전부 돈다. 판정은 검증 세션이 한다. `verify.typecheck`와 `verify.build`는 설정에 없다.
- 전체 테스트는 통과 226 · 실패 0이다.
- 엣지 5축(ADR-030 「필요한 테스트」에 맞는 것만. 테스트는 3개다):
  - 빈 값·경계: 해당 없음
  - 비정상 입력: `더한 줄에 오타가 있으면 전부 고른다`
  - 실패 경로: 해당 없음
  - 상태 전이: `줄을 더하기만 하면 더한 줄의 묶음만 고른다` · `있던 줄을 고치면 전부 고른다`
  - 동시성: 해당 없음

## 검증 절차

1. 검증 세션이 테스트를 커밋하기 전에 실패를 확인한다. `있던 줄을 고치면 전부 고른다`처럼 지금도 통과하는 것은 「지금도 되는 동작을 지키는 테스트」라고 적는다.
2. 구현이 끝나면 아래를 확인한다. 모두 맞아야 통과다. `hooks/test_pick.py`는 실행 코드이지만 `test_…py` 이름 때문에 테스트 파일로 잡힌다. 그래서 **이 step에서만** 아래 예외를 둔다(주체: 지휘, ADR-030 T10).
   - `tests_unchanged.py <테스트 커밋>`이 종료 1이고, 출력한 파일은 `hooks/test_pick.py` 하나뿐이다. 종료 2나 다른 파일이 나오면 통과가 아니다.
   - `git diff <테스트 커밋> -- hooks/tests hooks/test.sh hooks/test-map.tsv .claude/harness.json`이 비었다.
   - `hooks/tests`에 추적하지 않는 새 파일이 없다.
   - `git diff --no-renames --name-only <테스트 커밋>`과 `git ls-files --others --exclude-standard`를 합친 목록에는 `hooks/test_pick.py`만 있다. 절차에 따라 기록한 `phases/test-trim/index.json`만 더 있을 수 있고, 그 diff는 따로 확인한다. 검증 세션은 이 판정이 끝난 뒤에 다른 기록을 쓴다.
   - `tests_pass.py`가 종료 0이다.
   - 하나라도 다르면 구현 세션에 돌려보낸다. 종료 1이 나온 사실과 이유, 위 확인의 출력은 PR과 `index.json`에 적는다.
3. 커밋한 뒤 임시 복사본에서 실행해 본다.
   - 표에 줄 하나만 더하고 `bash hooks/test.sh --since HEAD`를 돌린다. 관련 테스트만 돌아야 한다.
   - 표는 그대로 두고 `plugin.json`의 설명만 바꾼다. `test_pick.py`가 `all`을 내야 한다. 이때 테스트는 돌리지 않는다.
4. 결과는 검증 세션이 `phases/test-trim/index.json`에 적는다. 구현 세션은 적지 않는다. 같은 판정이 2번 실패하면 멈춘다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 금지. 구현 세션은 테스트 파일, `hooks/test-map.tsv`, `.claude/harness.json`을 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 공개 레포이므로 커밋하기 전에 더한 줄에서 사람 이름, 실제 경로, 비공개 폴더의 내용을 찾아서 뺀다.
- 이 step만의 멈춤 조건: ADR-030에 없는 판단이 필요하거나, `hooks/test_pick.py` 말고 다른 파일을 바꿔야 하면 blocked.
