# Step 7: real-environment

`P/`는 `plugins/claude-harness/`다. 검증 세션이 돈다. 바꿀 파일은 없다.

## 읽어야 할 파일

- docs/plans/doctor-2026-12-25/PRD.md: 「수용 조건」의 AC-13 ~ AC-17

## 의도

- 채우는 수용 조건: AC-13 ~ AC-17을 실제로 돌려 본 출력으로 확인한다
- `tdd: false`: 측정만 한다

## 작업

아래를 돌려 명령과 출력을 `summary`에 남긴다.

1. 머지 조건: `python3 scripts/hook-scenes.py`. 어긋남 0이고 변이 넷을 모두 잡는다
2. 크기 상한: 5,000바이트가 넘는 규칙 파일을 둔 임시 레포에서, 설치본(고치기 전)과 이 브랜치의 `rule_index.py check` · 점검 스크립트를 돌려 크기 알림이 있던 것과 없어진 것을 견준다
3. 글 분류: AC-17의 여덟 파일을 `review_kind.needs`에 하나씩 넣은 결과
4. 고른 후보 표: 후보마다 들어간 자리와, 버린 셋의 「닫힌 것」 줄을 찾아 표로 만든다. PR 본문에 싣는다
5. 이 레포에서 점검 스크립트를 한 번 돌려, 화면과 결과에 크기 항목이 없고 오류가 없는지 본다

## Acceptance Criteria

- 위 다섯의 출력이 `summary`에 있다

## 검증 절차

1. 결과는 검증 세션이 `phases/doctor-rules/index.json`에 적는다

## 금지사항

- 모델을 부르지 않는다
- 임시 레포는 임시 폴더에 만들고, 이 컴퓨터의 실제 경로 · 이름을 커밋과 PR에 옮기지 않는다
