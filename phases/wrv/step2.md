# Step 2: review-area

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/{PRD,ARCHITECTURE,ADR}.md (ADR-058 결정 6)
- `plugins/claude-harness/skills/explain/scripts/learn_path.py` (`AREAS` · `AREA_ARGS` · `_review` · docstring)
- 테스트: `hooks/tests/explain-learn-path.sh` (기존 `review` 갈래 테스트. 이 step 테스트는 검증 세션이 여기에 더한다)

## 의도

- 채우는 수용 조건: AC-11 — 주간 복습 HTML(`data-area="복습"`)의 틀린 목록이 주간끼리만 짝을 맺고, 기존 갈래 짝 맺기와 갈래 없는 `review` 출력은 그대로다

## 작업

- `learn_path.py`의 짝 맺는 갈래 `AREAS`에 「복습」을 더한다(ADR-058 결정 6). `기타`는 지금처럼 받되 짝을 맺지 않는다
- docstring의 `review [<갈래>]` 설명과 사용법 오류 문구의 갈래 목록이 새 값을 보이게 한다(사용법 문구는 `AREA_ARGS`에서 만들어지면 따로 고칠 것이 없다)
- `new` · `wrong` · `list`와 저장 경로 · 종료 코드는 바꾸지 않는다(ARCHITECTURE 「불변 규칙」 둘째 줄)

## Acceptance Criteria

- `bash hooks/test.sh --since <이 step 테스트 커밋>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `learn_path_review_no_area_unchanged` (갈래 없는 `review`는 복습 HTML 목록이 있어도 지금 규칙대로 가장 최근 목록을 낸다)
  - 비정상 입력: 해당 없음: 모르는 갈래 값의 사용법 오류는 기존 테스트가 본다
  - 실패 경로: 해당 없음: 새 실패 경로가 없다
  - 상태 전이: `learn_path_review_bokseup_pairs_only_bokseup` · `learn_path_review_fe_ignores_bokseup`
  - 동시성: 해당 없음: 읽기만 한다

## 검증 절차

1. 검증 세션이 위 AC 명령을 실행한다. 나눔 모드의 구현 세션은 테스트(전체 · 바뀐 부분 · 판정 스크립트)를 돌리지 않는다. `python3 -m py_compile`은 돌려도 된다.
2. 아키텍처 체크리스트 대조 — `docs/wrv-2026-12-14/ARCHITECTURE.md` 「불변 규칙」 둘째 줄.
3. 결과는 검증 세션이 판정 스크립트 뒤 `phases/wrv/index.json`의 해당 step에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서(`~/.claude/plugins/`)는 예외다.
- 세컨드브레인 확인(`save_dir` · `_under`)과 링크 거름(`is_symlink`)을 건드리지 않는다.
