# Step 4: real-run

`tdd: false` · `kind: "measure"`. 검증 세션이 돌린다. 파일을 바꾸지 않는다.

## 읽어야 할 파일

- docs/plans/rul-2026-12-20/PRD.md: 「수용 조건」의 AC-1 ~ AC-5

## 의도

- 채우는 수용 조건: AC-1 ~ AC-5를 실제로 돌려 본 출력으로 확인한다

## 작업

1. 머지 가드: 세션 임시 폴더에 가짜 `gh`를 두고 `pr_merge_ok.py`를 진짜 머지 명령으로 부른다. 바뀐 파일 목록은 셋이다: 스택 규칙만 · `CLAUDE.md.tmpl`만 · 일반 파일만. 앞의 둘은 「규칙 파일이 바뀌었다」, 마지막은 종료 0이어야 한다. 바꾸기 전 커밋의 가드도 같은 입력으로 돌려 견준다
2. 깔기: 빈 임시 폴더에 `harness-init` 기본 목록의 규칙 파일을 복사하고 목록과 파일을 견준다. `paths:`가 없는 규칙이 `every-change.md`와 `non-obvious-patterns.md` 둘뿐인지 본다
3. 늘 실리는 글이 몇 바이트 늘었는지 잰다
4. 옛 말 grep 결과와 `bash scripts/syntax-check.sh`의 출력을 남긴다

`harness-init` 스킬 자체를 돈 들여 돌리지 않는다. 그래서 스킬이 새 두 파일을 실제로 까는지는 미확인으로 적는다.

## Acceptance Criteria

- 위 네 가지의 명령과 출력이 `summary`에 있다

## 금지사항

- 진짜 PR을 머지하거나 GitHub에 쓰지 않는다
