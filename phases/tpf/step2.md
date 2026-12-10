# Step 2: part-check-script

## 읽어야 할 파일

- CLAUDE.md, `docs/tpf-2026-12-10/PRD.md`(AC-5) · `DESIGN-DOC.md` 「10. 상세 설계」의 `part_check.py` 절
- `plugins/claude-harness/skills/tutorial/assets/tutorial-template.html`(`data-part="page-map"` 7곳, 고치지 않음)
- 따라야 할 꼴: `plugins/claude-harness/skills/explain/scripts/learn_path.py`(독스트링 · stderr 한 줄 · 표준 라이브러리만)
- 검증 세션이 넘긴 테스트 `hooks/tests/tutorial-part-check.sh`

## 의도

- 채우는 수용 조건: AC-5 — 틀 대신 본문을 새로 써서 고정 표시가 빠진 결과를 저장 단계에서 잡는다

## 작업

1. `plugins/claude-harness/skills/tutorial/scripts/part_check.py`를 새로 만든다. 표준 라이브러리만, 실행 비트.
2. 부르는 꼴: `part_check.py <결과 HTML> [--drop 이름]…`. 틀 경로는 스크립트 파일 위치 기준 `../assets/tutorial-template.html`이다. 인자로 받지 않는다.
3. 동작: 틀과 결과에서 `data-part="이름"`(큰따옴표 · 작은따옴표 둘 다)을 이름별로 센다. `--drop` 이름은 결과에서 0이어야 한다. 나머지 이름(틀에 있는 이름 전부)은 결과의 수가 틀과 같아야 한다.
4. 출력 · 종료: 다 맞으면 stdout 「고정 표시 수 같음」 한 줄, 종료 0. 하나라도 다르면 이름마다 stdout 「<이름> 틀 N · 결과 M」 한 줄씩(`--drop` 이름은 틀 수 자리에 0), 종료 1. 결과 파일이 없거나 못 읽으면 stderr 한 줄, 종료 2. 틀을 못 읽어도 종료 2.
5. 어떤 파일도 쓰지 않는다.

## Acceptance Criteria

- `bash hooks/test.sh --since <step 2 시작 sha>` 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: `part_check_zero_marks_fails`(실제로 겪은 0개 결과)
  - 비정상 입력: 해당 없음: 없는 파일(종료 2)은 「필요한 테스트」에 들지 않는다
  - 실패 경로: `part_check_zero_marks_fails`
  - 상태 전이: 해당 없음
  - 동시성: 해당 없음
- 그 밖 테스트 이름: `part_check_same_as_template_ok` · `part_check_drop_zero_ok`

## 검증 절차

1. 검증 세션이 위 AC 명령과 판정 스크립트 둘을 돌린다. 구현 세션은 테스트를 돌리지 않는다.
2. 결과는 검증 세션이 `phases/tpf/index.json` step 2에 적는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지.
- 쌓기만 하는 기록(로그 · 회고 · `docs/` 의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래(대화 기록 · 원장 · 설정)를 읽지 않는다. 레포 안 `.claude/`와 스킬이 시키는 플러그인 스킬 문서는 예외다.
- 튜토리얼 틀을 고치지 않는다(계약 경로).
