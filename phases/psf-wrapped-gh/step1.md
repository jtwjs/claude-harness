# Step 1: block-wrapped-gh-write

## 읽어야 할 파일

- CLAUDE.md · docs/hook-authoring.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 연다
- docs/plans/plugin-tmp-small-fix-2026-12-25/PRD.md: 「무엇을」 · AC-11 · AC-12
- docs/plans/plugin-tmp-small-fix-2026-12-25/ARCHITECTURE.md: 「불변 규칙」의 R-9 · R-10 · 「감싼 gh 쓰기」
- docs/plans/plugin-tmp-small-fix-2026-12-25/ADR.md: 「ADR-123 감싼 gh 쓰기」
- plugins/claude-harness/hooks/lib/identifier_check.py: `mask_quotes` · `segment_spans` · `GH_OPTS` · `API_OPTS` · `GH_ALIASES` · `is_api_write` · `read_gh` · `is_outgoing` · `scan_segments` · `report`

## 의도

- 채우는 수용 조건: AC-11 · AC-12. 감싼 gh 쓰기는 본문 파일을 못 본 채 지나가서, 따로 부르게 막는다

## 작업

- 바꿀 파일은 둘이다: `plugins/claude-harness/hooks/lib/identifier_check.py` · `plugins/claude-harness/hooks/identifier-check.sh`(머리 주석만)
- 함수 하나를 더한다: `wrapped_gh_write(orig, masked) -> bool`. 조각 하나를 받아, 본문 파일이 든 감싼 gh 쓰기가 있으면 True다
  - 시작 자리는 `orig`의 `$(`나 백틱이고, 뒤에 공백 · 줄바꿈 · 환경 변수 대입 · `PREFIX_WORDS`만 끼고 `gh`가 온다
  - 그 자리가 `masked`에서도 같은 글자이거나, 바로 앞 글자가 `masked`에서도 `"`일 때만 본다. 나머지는 글 속 예시다
  - gh 쓰기는 `GH_OPTS`에 본문 파일 옵션이 있는 명령(별칭은 `GH_ALIASES`)과, 주소에 `pulls`나 `issues`가 있는 `gh api`다. 명령 이름을 새로 적지 않는다
  - `gh api`는 방법이 `GET`이면(`-X GET` · `-XGET` · `--method GET` · `--method=GET`, 대소문자 무관) 읽기다. 방법이 글자로 확실할 때만 그렇다. 방법이 변수거나, 방법을 여러 번 적어 하나라도 `GET`이 아니거나, 방법 없이 `-F` · `--input`이 있으면 쓰기다
  - `GET`은 이렇게 본다: 첫 역슬래시에서 글을 끊고, 닫힌 따옴표 글(작은따옴표, 그리고 `$` · 백틱 · 역슬래시가 없는 큰따옴표)을 한 글자로 바꾼 뒤, 남은 따옴표 · 괄호 · 백틱이 처음 나오기 전에 방법 옵션이 있을 때만 읽기로 친다. 글 값 속 글자와 바깥 명령의 방법을 gh의 방법으로 읽지 않으려는 것이다. 방법이 모두 `GET`이어야 한다는 조건은 그대로다
  - 보는 글자는 그 자리부터 다음 시작 자리나 조각 끝까지다
  - 본문 파일 옵션: `-F` · `--body-file` · `--notes-file`, 값을 붙여 쓴 꼴(`--body-file=<파일>` · `-F<파일>`)도 센다. `gh api`는 `-F 이름=@파일` · `--field 이름=@파일` · `--input 파일`이다. `gh api`의 `-f` · `--raw-field` 값은 `@`로 시작해도 글이라 세지 않는다
  - 값이 `-`(표준 입력)면 세지 않는다. `gh api`의 `@-`도 같다
- `scan_segments`는 조각마다 이 함수를 부르고, True면 새 까닭을 `chk.hits`에 한 번 더한다. `mtoks`가 비었거나 `cd`인 조각에서도 부른다. 되돌리는 값 `gh_write`와 다른 까닭은 바꾸지 않는다
- `is_outgoing`도 조각마다 부르고, True면 True를 되돌린다
- 알림 상수 둘을 더하고 `UNSEEN_TODOS`에 넣는다
  - `BODY_WRAPPED_PLACE = "gh 글쓰기를 $(…)나 백틱으로 감싸서 본문 파일을 보지 못했다"`
  - `BODY_WRAPPED_TODO = "감싸지 말고 gh 명령만 따로 부른다(예: gh pr create --title \"…\" --body-file /tmp/pr-body.md). 주소가 필요하면 그 출력에서 읽는다. 본문 파일이 없는데 막혔으면 뒤 명령의 -F 를 본문 파일로 센 것이다. 이것도 따로 부르면 지나간다"`
- 머리글의 「남는 구멍(사용자 결정)」 두 줄을 두 파일에서 지우고, `identifier_check.py`의 「보는 gh 쓰기」 아래에 한 줄을 더한다: `$(…)`나 백틱으로 감싼 gh 쓰기에 본문 파일이 있으면 읽지 않고 막는다(사용자, 2026-12-25)
- 못 보는 길의 개수(「열셋이다」)는 고치지 않는다. step 2에서 검증 세션이 다시 세어 고친다
- 새 우회를 찾았으면 코드 · 주석에 적지 않고 보고에만 적는다. 규칙을 스스로 넓히지 않는다

## Acceptance Criteria

- `verify.test`(`bash scripts/syntax-check.sh`) 통과
- 장면 `idc-*` 어긋남 0(검증 세션이 새 장면을 넣고 돌린다)
- `git diff`에서 `read_gh` · `body_files` · `mask_quotes` · `segment_spans`의 줄이 바뀌지 않았다
- `tdd: false`인 까닭: 이 레포에는 테스트를 두지 않는다(ADR-072)

## 검증 절차

1. 검증 세션이 위 명령과 장면을 돌린다
2. 결과는 검증 세션이 `index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · `scripts/hook-scenes.py` 수정 금지
- 쌓기만 하는 기록(로그 · 회고 · 지난 설계 · ADR 본문)은 고치지 않는다
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 플러그인 스킬 문서는 예외다
- 이름 검사가 못 보는 길을 주석에 풀어 적지 않는다
