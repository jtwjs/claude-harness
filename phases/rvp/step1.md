# Step 1: solved-and-past-filter

## 읽어야 할 파일

- CLAUDE.md, docs/rvp-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-060 결정 1~4가 이 step의 정본)
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` 전부(240줄). 특히 `LEARN_RE`(41줄) · `_first_free`(128줄) · `_area_of`(150줄) · `_review`(161줄) · `main`의 `wrong` 갈래(219-228줄)
- `plugins/claude-harness/skills/ledger-audit/scripts/audit_path.py` 24줄 — `_first_free` · `_second_brain` · `_under`를 불러 쓴다. 세 함수 이름과 동작을 바꾸지 않는다
- 테스트: `hooks/tests/explain-learn-path.sh` (이 step 테스트는 검증 세션이 여기에 더한다)
- 옛 테스트: 같은 파일의 `learn_review_picks_3day_and_wrong` — 3일 전 HTML에 틀린 목록만 있다. 「틀린 목록도 풀이 흔적」이라 바뀌지 않고 통과해야 한다. `learn_list_only_learning_files` — `list`가 학습용 이름 꼴만 낸다. 이 step 테스트가 `.solved.md`를 더한 견본으로 따로 본다. `learn_review_skips_symlink` — 3일 전 HTML 둘(링크 하나 · 진짜 하나)에 풀이 흔적이 없어 새 규칙에서 past가 비게 된다. 검증 세션이 이 step 테스트 커밋에서 두 HTML에 `.solved.md`를 더해, 링크만 빠지는지 그대로 보게 고쳤다

## 의도

- 채우는 수용 조건: AC-1 · AC-2 · AC-3 · AC-4 · AC-5 — 안 푼 학습 · 다른 갈래 학습이 복습 past로 나오던 문제(2026-12-14 실제 출력)를 스크립트에서 막고, 풀이 기록 경로를 스크립트가 낸다

## 작업

- `LEARN_RE`에 셋째 꼴 `^\d{4}-\d{2}-\d{2}-.+\.solved(-\d+)?\.md$`를 더한다. `list` · `review`가 이 꼴을 본다
- 모드 `solved <HTML 파일 이름>`을 더한다
  - `wrong`과 같은 검사를 같은 코드로 거친다: 인자 수 · 경로 문자(`_bad_name`) · `.html`로 끝남 · 저장 폴더에 있음 · 링크 아님. 실패 종료 코드와 stderr 이유 줄은 `wrong`과 같은 꼴이다
  - 통과하면 `_first_free(folder, "<HTML 이름에서 .html 뺀 것>.solved", ".md")` 한 줄을 stdout에 낸다. 파일은 만들지 않는다
  - 사용법 줄(190줄 · 195줄 근처)과 모듈 docstring에 `solved`를 더한다
- `_review` past를 바꾼다(ADR-060 결정 3 · 4)
  - 3일 전 → 7일 전 차례로, 이름이 `<그 날짜>-`로 시작하는 `.html` 가운데 아래 셋을 모두 만족하는 것만 낸다. 그 날짜에 낼 것이 하나라도 있으면 7일 전은 보지 않는다. 하나도 없으면 7일 전으로 넘어간다
    1. 퀴즈가 있다(`_has_quiz`, 지금 그대로)
    2. 풀이 흔적이 있다: 폴더를 훑은 이름 목록(`names`, 링크는 이미 빠짐) 안에 `<HTML 이름에서 .html 뺀 것>.solved.md` · `.solved-N.md` · `.wrong.md` · `.wrong-N.md` 중 하나가 있다. 그 파일 글은 읽지 않는다
    3. 갈래를 주었으면: 갈래가 `AREAS` 안이고 `_area_of(html) == area`. `기타`는 past도 내지 않는다(wrong 거름과 같은 규칙). 갈래를 안 주었으면 이 조건은 없다
  - wrong 줄 고르기는 바꾸지 않는다. 다만 `names`에 `.solved*.md`가 들어오므로, wrong 후보가 `.wrong(-N).md`만 고르도록 거름을 확인한다(지금 `p.name.endswith(".md")`는 `.solved.md`도 잡는다)
  - docstring의 `review` 설명(16-24줄)을 새 규칙으로 고친다
- 읽기만 한다는 `review`의 약속, 저장 폴더 밖에 아무것도 안 만든다는 약속은 그대로다

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_review_past_falls_to_7day_when_3day_unsolved` (AC-2, 3일 전 후보가 풀이 흔적 없이 걸리면 7일 전)
  - 비정상 입력: `learn_review_past_area_same_only` (AC-3, BE · FE · 기타 · 갈래 없음 중 `review BE`는 BE만, `review 기타`는 past 없음)
  - 실패 경로: `learn_review_past_needs_solved` (AC-1, 안 푼 3일 전 HTML은 안 나온다)
  - 상태 전이: `learn_solved_no_overwrite` (AC-4, 이미 `X.solved.md`가 있으면 `X.solved-2.md`, 있던 글 그대로) · `learn_list_includes_solved` (AC-5)
  - 동시성: 해당 없음: 한 사람이 한 번에 하나를 부른다(ADR-033 알려진 한계)

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/rvp-2026-12-14/ARCHITECTURE.md` 「불변 규칙」(`new` · `wrong` 출력 그대로 · wrong 줄 고르기 그대로 · 갈래 없는 review는 갈래로 거르지 않음 · 세 함수 그대로).
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/rvp/index.json`의 해당 step에 적는다(구현 세션은 적지 않는다).

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 실제 저장 폴더(`~/.local/share/claude-harness/explain-learn/`)에 아무것도 쓰지 않는다. 이 step은 실제 폴더를 볼 일이 없다.
