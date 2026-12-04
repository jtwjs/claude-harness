# Step 4: source-fail-counts

## 읽어야 할 파일

- 루트 `CLAUDE.md`, `docs/local-ci-2026-12-04/{PRD,ARCHITECTURE}.md` (PRD 「결정」 `source-fail-counts` · AC-7이 이 step의 정본이다)
- `hooks/test.sh` 끝의 `hooks/tests/*.sh` 반복문
- `hooks/test-map.tsv` · `hooks/test_pick.py`(`--since`가 커밋 안 된 파일도 고른다)

## 의도

- 채우는 수용 조건: AC-7
- 이유: `hooks/test.sh`는 `hooks/tests/*.sh`를 source한다. source는 문법 오류 줄에서 그 파일의 남은 케이스를 조용히 건너뛰고, `test.sh`는 0으로 끝난다. PR CI가 없어 `local-test` 체크(= 이 종료 코드)가 머지 신호라 거짓 통과를 막는다. REVIEW 1회차 `code-reviewer` 🟢(원래 있던 문제)를 사용자가 이 PR에서 고치기로 정했다
- `tdd: false` 이유: 고칠 대상이 테스트 러너(`hooks/test.sh`)라 판정 스크립트 `tests_unchanged.py`가 그 파일도 테스트 파일로 센다. 테스트 먼저 · 구현 나중 순서는 커밋으로 지킨다(회귀 테스트만 넣은 커밋에서 실패 → 다음 커밋에서 고침). 세션 하나가 둘 다 한다(지휘 지시: 작으면 이 세션이 해도 된다)

## 작업

1. 회귀 테스트 `hooks/tests/source-syntax-error.sh`를 더한다. 임시 레포에 `test.sh` · `test_pick.py` · `test-map.tsv` 사본과 문법 오류 테스트 파일 하나를 두고 `--since HEAD`로 그 파일만 골라 `/bin/bash`로 돌린다. 임시 파일은 `$TMP` 아래에만 둔다(`test.sh`가 끝날 때 지운다)
2. `hooks/test.sh` 반복문: source하기 전에 지금 도는 bash로 `-n` 검사를 한다. 실패하면(문법 오류 · 읽기 실패) 그 파일을 `bad`로 세고 source하지 않는다

## 엣지 5축

- 비정상 입력: `source_syntax_error_fails`
- 실패 경로: 해당 없음(「필요한 테스트」 기준에 맞는 다른 경로 없음. 읽기 실패는 같은 `-n` 검사가 덮는다)
- 상태 전이: 해당 없음
- 경계: 해당 없음
- 동시성: 해당 없음

## Acceptance Criteria

- `bash hooks/test.sh --since <회귀 테스트 커밋>` 통과
- `bash hooks/test.sh` 전체 통과
- 회귀 테스트 커밋에서는 `source_syntax_error_fails`가 실패한다(RED)

## 금지사항

- 다른 테스트 파일 · 테스트 표는 고치지 않는다. 임시 파일을 레포에 남기지 않는다
- `.` 의 종료 코드로 판정하지 않는다 — 정상 파일도 마지막 명령이 거짓이면 1이다(실측, macOS `/bin/bash` 3.2)
