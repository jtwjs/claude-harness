# Step 4: seat-review-fixes

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/seat-template-2026-11-29/{ARCHITECTURE,ADR}.md`(ADR 「리뷰 1회차 뒤의 범위」)
- `plugins/claude-harness/skills/harness-init/scripts/seat_setup.py`
- `hooks/tests/test_seat_setup.py`(검증 세션이 쓴 테스트. 고치지 않는다)

## 의도

- 채우는 수용 조건: AC-12 · AC-15. 새 수용 조건은 없다.
- 이유: 옛 세컨드브레인에 쓰면 안 되고, 계획에 훅 명령 같은 안 바뀐 설정값이 나오면 안 된다.

## 작업

`seat_setup.py`에서 아래 두 가지만 고친다. 범위에서 뺀 구현은 가져오지 않는다.

1. 세컨드브레인 경로를 바꿀 때 지휘 폴더나 쓸 자리의 실제 위치가 옛 세컨드브레인 안이면, 아무것도 쓰지 않고 멈춘다. 새 세컨드브레인을 막는 방식을 그대로 쓴다. 계획에 링크의 실제 위치를 보이는 것은 하지 않는다.
2. 계획의 차이에서 지휘 폴더의 `settings.json`과 지휘 설정(`conductor.json`)은 바뀐 줄만 보인다. 다른 파일은 그대로 둔다. 바뀐 줄에 든 기존 값을 가리는 처리는 만들지 않는다.

`seat_check.py`와 스킬 글은 고치지 않는다.

## Acceptance Criteria

- 개발 중: `python3 -m unittest hooks/tests/test_seat_setup.py`
- 판정: `verify.$step.test`
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 새 입력이 없다
  - 비정상 입력: 해당 없음: 새 입력이 없다
  - 실패 경로: `test_never_writes_into_second_brain`
  - 상태 전이: `test_human_files_are_preserved`
  - 동시성: 해당 없음: 쓰는 순서와 확인값은 바꾸지 않는다

## 검증 절차

1. 위 AC 명령을 실행한다. 이 레포에는 typecheck · build 명령이 없다(`.claude/harness.json`의 `verify`에 `test`만 있다).
2. `docs/seat-template-2026-11-29/ARCHITECTURE.md`의 「불변 규칙」 · 「경계 · 의존 방향」과 대조한다.
3. 결과는 검증 세션이 판정 스크립트를 돌린 뒤 `phases/seat-template/index.json`에 적는다. 구현 세션은 적지 않는다.

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · 테스트 파일 수정 금지. `.claude/harness.json`과 `hooks/test-map.tsv`도 고치지 않는다.
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다.
- `~/.claude` 아래를 읽거나 쓰지 않는다. 레포 안 `.claude/`는 예외다. 실제 지휘 폴더는 고치지 않고, 지시문이 허용한 설계서만 읽는다. 세컨드브레인은 읽지도 고치지도 않는다. 직접 돌려 볼 때는 임시 `HOME`과 `CLAUDE_CONDUCTOR_CONFIG`를 쓴다.
- 레포에 사람 이름 · 실제 경로 · 세컨드브레인 폴더 이름을 쓰지 않는다. 재귀 강제 삭제 명령을 쓰지 않고, 임시 폴더는 그대로 둔다.
- 멈춤 조건: 문서에 없는 설계 결정(스키마 · API 계약 · 에러 처리 · 삭제 · 보안)이 필요하면 추측하지 말고 blocked로 알린다.
