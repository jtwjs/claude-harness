# step 1 — 복습 「틀렸던 문항」을 같은 갈래에서만 (tdd)

## 수용 조건

- `learn_path.py review <갈래>`: `wrong` 줄은 짝 HTML(`<이름>.wrong(-N).md` → `<이름>.html`)의 `<body data-area="...">` 값이 `<갈래>`와 같은 틀린 목록 중 가장 최근 것만 낸다. 고르는 순서(`_wrong_key`)와 링크 막기는 지금 그대로다.
- 짝을 맺는 갈래는 `FE` · `BE` · `infra` · `제품` · `UX` 다섯뿐이다. `기타`나 값 없음 · 짝 HTML 없음은 어떤 갈래와도 맺지 않는다. `review 기타`는 `wrong` 줄을 내지 않는다.
- 같은 갈래 목록이 없으면 `wrong` 줄이 없다. 종료 0.
- `review`(인자 없음)는 지금 동작 그대로다(기존 테스트 통과).
- `<갈래>`가 위 다섯 · `기타` 밖이면 종료 2와 사용법 한 줄(구현 선택, 테스트 없음).
- 짝 HTML은 저장 폴더 안 링크가 아닌 파일만 읽는다(지금 링크 막기와 같다). 읽기만 한다.
- 독스트링 Usage에 `review [<갈래>]` 한 줄.

## 테스트

`hooks/tests/explain-learn-path.sh` 끝 elr 두 케이스: `learn_review_area_same_only` · `learn_review_area_none_no_wrong`.

## 바꿀 파일

`plugins/claude-harness/skills/explain/scripts/learn_path.py`
