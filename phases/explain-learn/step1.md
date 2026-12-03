# Step 1: learn-path-script

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/explain-learn-2026-12-03/{DESIGN-DOC,PRD,ARCHITECTURE,ADR}.md` (설계서 「10. 상세 설계」 step 1 행과 ADR-033 결정 1 · 2 · 5가 이 step의 정본이다)
- `plugins/claude-harness/hooks/lib/conductor.py` 19~44줄 (지휘 설정 읽기 꼴 · `CLAUDE_CONDUCTOR_CONFIG` · `~` 펼치기. 이 파일은 고치지 않는다)
- `plugins/claude-harness/scripts/base-branch.sh` (플러그인 스크립트의 머리 주석 · 종료 코드 꼴)
- `hooks/tests/explain-learn-path.sh` (이 step의 테스트, 검증 세션이 커밋했다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-1, AC-2, AC-3
- 이유: 학습용 결과를 쓸 경로를 세션이 짓지 않고 스크립트가 내게 해서, 「작업 세션은 세컨드브레인에 쓰지 않는다」와 「있던 파일을 덮지 않는다」를 코드와 테스트가 지킨다. step 2(스킬 글)와 step 3(시작 현황 훅)이 이 스크립트를 부른다.

## 작업

### `plugins/claude-harness/skills/explain/scripts/learn_path.py`를 새로 만든다

파이썬 3 표준 라이브러리만 쓴다(`Path.is_relative_to`가 있는 3.9 이상). 맨 위에 하는 일 · 사용법 · 종료 코드를 적은 docstring을 둔다(`conductor.py` 머리 꼴).

사용법(인자 꼴과 출력은 테스트가 본다):

```
python3 learn_path.py new <slug>                # 저장 폴더 안 새 HTML 절대 경로 한 줄. 폴더가 없으면 만든다
python3 learn_path.py wrong <HTML 파일 이름>     # 같은 폴더의 짝 틀린 문항 목록 절대 경로 한 줄
python3 learn_path.py list                      # 저장 폴더의 학습용 파일 절대 경로, 한 줄에 하나, 이름 순
```

- 종료 코드: 0 성공 · 1 폴더를 만들 수 없음 · `wrong`의 HTML이 저장 폴더에 없음 · 기본 폴더까지 세컨드브레인 안 · 2 사용법 오류(모드 없음 · 인자 수 틀림) · slug나 HTML 파일 이름에 경로 문자(`/` · `\` · `..`)가 있음
- 이유 한 줄(기본 폴더로 바꾼 이유 · 오류)은 오류 출력(stderr)에 쓴다. 표준 출력에는 경로만 쓴다
- 저장 폴더 정하기(세 모드 공통, ADR-033 결정 1 · 2):
  1. 설정 파일 경로: 환경 변수 `CLAUDE_EXPLAIN_LEARN_CONFIG`가 있으면 그것, 없으면 `~/.claude/explain-learn.json`
  2. 설정 파일이 있고 JSON 객체이고 `dir`이 빈 문자열이 아니면 그 값(`~` 펼침)이 후보다. 파일이 없으면 이유 없이, 깨졌거나 `dir`이 비었으면 이유 한 줄과 함께 기본 폴더가 후보다
  3. 기본 폴더: `~/.local/share/claude-harness/explain-learn`(`Path.home()` 기준)
  4. 세컨드브레인: `CLAUDE_CONDUCTOR_CONFIG` 또는 `~/.claude/conductor.json`을 읽어 `secondBrain.path`(문자열)를 얻는다. 없거나 깨졌으면 검사를 건너뛴다
  5. 비교: 후보와 세컨드브레인 둘 다 `os.path.expanduser` → `Path(...).resolve()`(심볼릭 링크를 푼다, 없는 경로도 된다) → `후보.is_relative_to(세컨드브레인)`. 글자 앞부분 비교(`startswith`)는 쓰지 않는다
  6. 설정 후보가 세컨드브레인 안이면 이유 한 줄을 쓰고 기본 폴더로 바꾼다. 기본 폴더까지 안이면 경로를 내지 않고 종료 1
- `new <slug>`: 이름은 `<오늘 YYYY-MM-DD>-<slug>.html`. 그 파일이 있으면 `-2`, `-3`…을 `.html` 앞에 붙여 없는 이름을 찾는다(`X.html` → `X-2.html`). 폴더를 만들고(`parents=True, exist_ok=True`) 경로를 낸다. 파일은 만들지 않는다
- `wrong <HTML 파일 이름>`: 저장 폴더에 그 HTML이 없으면 이유 한 줄과 종료 1. 있으면 짝 이름은 `<HTML 이름에서 .html을 뺀 것>.wrong.md`. 그 파일이 있으면 `.wrong-2.md`, `.wrong-3.md`…(번호는 `.wrong` 뒤). 그래서 `X.html`의 둘째 목록 `X.wrong-2.md`가 `X-2.html`의 짝 `X-2.wrong.md`와 겹치지 않는다
- `list`: 저장 폴더가 없으면 빈 출력 · 종료 0. 있으면 이름이 `^\d{4}-\d{2}-\d{2}-.+\.html$` 또는 `^\d{4}-\d{2}-\d{2}-.+\.wrong(-\d+)?\.md$`인 파일만 낸다. 다른 파일은 내지 않는다(세컨드브레인 세션이 목록에 나온 파일만 다룬다, ADR-033 결정 3)
- 설정 파일 두 개는 읽기만 한다. 저장 폴더 밖에는 아무것도 만들지 않는다

고정할 규칙:

- 루트 `CLAUDE.md` 「구조」: 플러그인의 훅과 스크립트는 개발 쪽 파일을 불러오지 않는다(import · source). 이 스크립트는 `hooks/lib/conductor.py`도 import하지 않고 지휘 설정 JSON을 직접 읽는다(ARCHITECTURE 「경계 · 의존 방향」)
- 경로 값 · 이름 꼴은 ADR-033을 따른다. 다른 곳의 값을 새로 짓지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(`.claude/harness.json` `verify.$step.test`). 이 step의 테스트 `hooks/tests/explain-learn-path.sh`가 포함된다
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: `learn_new_default_dir` · `learn_list_only_learning_files`
  - 비정상 입력: `learn_slug_path_rejected`
  - 실패 경로: `learn_second_brain_blocked` · `learn_second_brain_symlink_blocked` · `learn_second_brain_prefix_allowed` · `learn_wrong_second_brain_blocked`
  - 상태 전이: `learn_new_no_overwrite` · `learn_wrong_no_overwrite` · `learn_wrong_suffix_no_clash`
  - 동시성: 해당 없음: 한 사람이 한 번에 하나를 부른다(ADR-033 「알려진 한계」)

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/explain-learn-2026-12-03/ARCHITECTURE.md` 「경계 · 의존 방향」 · 「불변 규칙」.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/explain-learn/index.json`의 step 1에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 손으로 돌려 볼 때도 `HOME` · `CLAUDE_EXPLAIN_LEARN_CONFIG` · `CLAUDE_CONDUCTOR_CONFIG`를 임시 폴더로 돌린다.
- `hooks/lib/conductor.py`와 이 step 밖 파일(훅 · 스킬 글 · 틀 · README)은 고치지 않는다. 그 일은 step 2 · 3이다.
