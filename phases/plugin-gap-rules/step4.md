# Step 4: real-run

## 읽어야 할 파일

- docs/plans/plugin-gap-2026-12-26/PRD.md: 「수용 조건」의 AC-11 · AC-12
- docs/plans/plugin-gap-2026-12-26/ARCHITECTURE.md: 「상세 설계」의 「둘째 PR」

## 의도

- 채우는 수용 조건: AC-11 · AC-12 — 고친 글자와 행 수를 스크립트로 센다. AC-13 · AC-14는 리뷰의 올리기 전 글 시험에서 본다

## 작업

- `kind: "measure"`, `tdd: false`. 검증 세션이 돌린다. 파일은 고치지 않는다
- 상세 설계의 「앞」 · 「뒤」 글자를 뽑아 바뀐 파일에서 센다. 7번은 「뒤」가 「앞」을 품으니 「앞」을 세지 않는다
- 설치본이 냄새 목록을 읽는 코드(`rule_log.py` · `doctor.py` · `rule_lay.py`)가 바뀐 첫 문장에 기대지 않는지 grep으로 본다
- 훅 동작은 바뀌지 않는다. 실제 훅 입력 시험은 해당 없음: 실행할 동작이 없다

## Acceptance Criteria

- 「뒤」 일곱이 저마다 1번, 「앞」 다섯이 0번이다
- 「닫힌 것」 표에 20행이 늘고 지운 줄이 0이다

## 검증 절차

1. 검증 세션이 명령과 출력을 `phases/plugin-gap-rules/index.json`의 `summary`에 적는다

## 금지사항

- 파일을 고치지 않는다. 어긋나면 수정 step을 만든다
