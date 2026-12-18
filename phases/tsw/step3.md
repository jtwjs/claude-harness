# Step 3: measure-real

## 읽어야 할 파일

- docs/tsw-2026-12-19/PRD.md 「수용 조건」, DESIGN-DOC.md 「테스트 계획」

## 의도

- 채우는 수용 조건: AC-1 ~ AC-10을 실제 명령으로 한 번씩 돌려 출력으로 남긴다. AC-5는 PR 직전에, 나머지는 이 step에서

## 작업

- 검증 세션이 돈다(구현 세션에 넘기지 않는다). 임시 복사본 · 가짜 `gh`는 스크래치 폴더에만 둔다
- AC-1 `git ls-files` 대조 · AC-2 `tests_pass.py` · AC-3/4 임시 복사본에 오류를 넣고 `syntax-check.sh` · AC-6 `release.sh --dry-run`(main이 아니면 멈추므로 임시 복제본의 main에서, 원격 확인 단계 전까지) · AC-7 grep · AC-8~10 `PATH` 앞에 가짜 `gh`를 두고 `pr_merge_ok.py` 네 경우
- 실행한 명령(백틱)과 출력 끝을 `summary`에 적는다

## Acceptance Criteria

- 열 수용 조건의 결과가 `summary`에 있다. 실패를 찾으면 수정 step을 만든다

## 금지사항

- 실제 `gh`로 머지 · 상태 올리기를 하지 않는다(가짜 `gh`만)
