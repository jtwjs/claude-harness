# Step 4: review-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/explain-learn-2026-12-03/ADR.md` (ADR-033 결정 2가 REVIEW 1회차에서 다듬어졌다. 이 step의 정본이다)
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` 전체 (고칠 파일)
- `plugins/claude-harness/skills/harness-init/scripts/seat_setup.py` 69~84줄 (`same` · `_under`: 같은 폴더를 `samefile`로 가리는 선례. 불러오지 않고 같은 꼴로 쓴다)
- `hooks/tests/explain-learn-path.sh` (REVIEW 1회차 테스트 4개가 끝에 더해졌다. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-2, AC-3 (REVIEW 1회차 🟡 둘)
- 이유: macOS 파일 시스템은 대소문자 · 한글 자모 표기만 다른 이름을 같은 폴더로 본다. 지금 비교는 글자 비교라서, `~/WIKI/learn`처럼 적으면 세컨드브레인 막기를 지나가 그 안에 폴더를 만든다(리뷰어 재현). 이름 자리에 끊긴 링크가 있으면 빈 이름으로 보고 내서, 세션이 그 링크를 따라 링크 대상에 쓸 수 있다.

## 작업

### `learn_path.py`를 고친다

1. 「같은 폴더인가」와 「그 안인가」를 가리는 작은 함수 둘을 둔다(선례 `seat_setup.py`의 `same` · `_under` 꼴)
   - 같은 폴더: `os.path.samefile(a, b)`. `OSError`(없는 경로 등)면 거짓
   - 그 안: `p.is_relative_to(root)`이거나, `p`와 그 조상(`p.parents`) 가운데 `root`와 같은 폴더가 있으면 참
2. 세컨드브레인 막기 두 곳(설정 폴더를 기본 폴더로 바꾸는 곳 · 기본 폴더까지 안이면 멈추는 곳)이 1의 「그 안」을 쓴다
3. 비어 있는 이름을 찾는 곳은 `p.exists()` 대신 `os.path.lexists(p)`를 쓴다. 끊긴 링크도 「있는 이름」이다
4. 맨 위 docstring의 세컨드브레인 줄에 「대소문자 · 한글 자모 표기만 다른 같은 폴더도 안으로 본다」를 더한다

고정할 규칙:

- 다른 스킬 스크립트를 import하지 않는다(스킬끼리 기대지 않는다). 함수 둘은 이 파일 안에 쓴다
- 모드 · 출력 꼴 · 종료 코드는 바꾸지 않는다

## Acceptance Criteria

- `bash hooks/test.sh --since <테스트 커밋 sha>` 통과(`.claude/harness.json` `verify.$step.test`). `[explain-learn-path]` 14개가 포함된다
- 엣지 5축(테스트 이름은 아래 그대로):
  - 빈 값·경계: `learn_default_in_second_brain_exit1`
  - 비정상 입력: `learn_second_brain_samefile_blocked`
  - 실패 경로: `learn_second_brain_root_symlink_blocked`
  - 상태 전이: `learn_dangling_link_not_free`
  - 동시성: 해당 없음: 한 사람이 한 번에 하나를 부른다(ADR-033 「알려진 한계」)

## 검증 절차

1. 위 AC 명령을 실제 실행한다.
2. 아키텍처 체크리스트 대조 — `docs/explain-learn-2026-12-03/ARCHITECTURE.md` 「불변 규칙」(내는 경로는 늘 세컨드브레인 밖 · 그 경로에는 파일이 없다).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/explain-learn/index.json`의 step 4에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다. 손으로 돌려 볼 때도 `HOME` · `CLAUDE_EXPLAIN_LEARN_CONFIG` · `CLAUDE_CONDUCTOR_CONFIG`를 임시 폴더로 돌린다.
- ADR-033 「알려진 한계」에 적은 것(상대 경로 `dir` · slug 글자 · 틀 · 훅 안내 줄 등)은 이 step에서 고치지 않는다.
