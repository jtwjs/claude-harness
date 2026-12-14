# Step 9: area-nfc

## 읽어야 할 파일

- docs/wrv-2026-12-14/ADR.md 결정 4(이름 맞추기 줄)
- `plugins/claude-harness/skills/explain/scripts/learn_check.py` `load_topics`
- `hooks/tests/explain-weekly.sh` `learn_check_weekly_nfd_area_pass`

## 의도

- step 8 재리뷰 🟡: 주제 이름은 NFC로 맞췄지만 갈래 값(`area`)은 그대로 비교한다. NFD 목록의 「내프로젝트」 갈래는 목록을 읽는 단계에서 「모르는 갈래」 종료 2로 거부된다
- step 8과 같은 지휘 판정(목록과 HTML 양쪽을 NFC로 맞춘 뒤 비교) 안의 수정이다
- tdd: true

## 작업

- `load_topics`에서 `area`를 `unicodedata.normalize("NFC", …)`로 맞춘 뒤 `WEEKLY_AREAS`와 비교하고, 맞춘 값을 저장한다. 그러면 HTML `data-area` · `data-layer` 비교도 NFC 값으로 한다
- 오류 줄의 갈래 값 표기는 지금 꼴 그대로 둔다

## 수용 조건

- `learn_check_weekly_nfd_area_pass` 통과, 다른 explain 테스트 그대로 통과

## 하지 말 것

- 학습용 꼴 검사(`check`)와 테스트 파일을 고치지 않는다
