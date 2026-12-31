# Step 6: rule-index-outside-app

## 읽어야 할 파일

- CLAUDE.md
- 아래 설계문서는 적힌 칸만 읽는다. 제목을 grep으로 찾아 그 칸의 줄만 열고, 파일을 통째로 열지 않는다. 모자라면 필요한 칸 이름을 하나 더 찾아 연다
- docs/plans/plugin-test-dci-2026-12-31/PRD.md: 「무엇을」 · 「수용 조건」의 AC-9 · 10
- docs/plans/plugin-test-dci-2026-12-31/ARCHITECTURE.md: 「상세 설계」의 모노레포 판정
- `plugins/claude-harness/scripts/rule_index.py`의 `Verify` · `app_of`를 부르는 자리 일곱
- `.claude/rules/non-obvious-patterns.md`: `local-config-check-verify-readers` · `local-path-git-top`. 첫 파일을 쓰기 전에 읽는다

## 의도

- 채우는 수용 조건: AC-9 · 10 — 막히는 규칙이 「꺼짐」으로 보이면 지휘와 점검이 틀린 답을 낸다

## 작업

- `plugins/claude-harness/scripts/rule_index.py`의 `Verify.app_of(path)`를 고친다. 팩 루트에 들면 지금 값이다. 안 들고 `by_app`이 거짓이면 `"."`이다. `by_app`이면 `verify`의 앱 폴더 키에서 가장 깊은 것을 찾고, 없으면 `None`이다
- 앱별 `verify`의 키는 `posixpath.normpath`로 맞춘다. `calls(app)`이 이미 그 꼴로 찾는다
- `app_of`를 부르는 자리(Kotlin 테스트를 앱마다 모으는 `tests_of` · 설정 파일을 찾는 `by_config` · `prepare_lint`)가 `"."`을 받아도 맞는지 읽고, 결과가 달라지는 자리를 검증 세션에 한 줄씩 알린다
- 테스트 파일: 없음
- `tdd: false` 사유: 이 레포는 새 테스트를 쓰지 않는다(ADR-072). kit의 시험은 검증 세션이 쓰고 kit CI가 돌린다

## Acceptance Criteria

- `bash scripts/syntax-check.sh` 종료 0
- `python3 scripts/hook-scenes.py` 종료 0. 검증 세션이 돌린다
- 임시 모노레포에서 `rule_index.py list`의 새 규칙 셋과 `test-name-no-prefix`가 서버 테스트까지 「켜짐」이다. 서버 폴더의 린트만 끄면 새 규칙 셋이 「꺼짐」이다. `test-beside-target`은 step 7 뒤에 본다. 검증 세션이 본다

## 검증 절차

1. 검증 세션이 위 명령을 돌린다. 구현 세션은 테스트를 돌리지 않는다. 타입 검사 · 린트는 돌려도 된다
2. ARCHITECTURE.md 「불변 규칙」과 견준다
3. 결과는 검증 세션이 `phases/plugin-test-dci/index.json`에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 자동 생성물 직접 수정 · `.claude/rules/`가 금지한 의존 방향 위반 · 요청 범위 밖 수정 · **테스트 파일 수정**(구현 step에서) 금지
- 쌓기만 하는 기록(로그 · 회고 · `docs/`의 지난 설계 · ADR 본문 · `phases/*/`)은 고치지 않는다
- `~/.claude` 아래를 읽지 않는다. 레포 안 `.claude/`와 플러그인 스킬 문서는 예외다
- 공개 레포다. 사람 이름 · 개인 컴퓨터의 실제 경로 · 지휘 자리의 내용을 쓰지 않는다
- 의존성 판을 올리지 않는다
