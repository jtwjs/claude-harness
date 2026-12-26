# Step 5: real-run

## 읽어야 할 파일

- docs/plans/plugin-gap-2026-12-26/PRD.md: 「수용 조건」의 AC-1, AC-7, AC-8

## 의도

- 채우는 수용 조건: AC-1, AC-7, AC-8. 새 틀과 설정을 이 브랜치의 스크립트로 실제로 돌려 본다

## 작업

- 검증 세션이 돈다. `tdd: false`, `kind: "measure"`. 사유: 바꿀 파일이 없다
- 지어낸 값으로 채운 지시문 둘을 스크래치에 만든다. 하나는 「닫는 방법」 줄을 빼고, 하나는 채운다. 레포에 넣지 않는다
- 두 지시문을 `python3 plugins/claude-harness/scripts/brief_check.py --template plugins/claude-harness/templates/.claude/references/track-brief.md <지시문>`으로 돌린다
- 실제 지시문(이 트랙의 것)으로도 한 번 돌린다. 읽기만 하고, 요약에는 종료 코드와 빠진 칸 이름만 적는다
- `python3 -c`로 `review.docPaths`를 읽어 `SECURITY.md`가 하나 있고 나머지 줄이 기준 브랜치와 같은지 본다
- `SECURITY.md`의 그 문장을 `grep -n`으로 본다
- AC-2 ~ AC-6 · AC-10은 리뷰 단계의 「올리기 전 글 시험」이 보고, AC-9는 머지 뒤에 구현 세션을 닫으며 본다

## Acceptance Criteria

- 빠진 지시문은 「빠진 칸: 닫는 방법」과 종료 1, 채운 지시문은 종료 0이다
- 돌린 명령과 출력이 `summary`에 있다

## 검증 절차

1. 검증 세션이 `phases/plugin-gap-docs/index.json`의 `summary`에 적는다

## 금지사항

- 레포 파일을 고치지 않는다. 실패를 찾으면 수정 step을 만든다
