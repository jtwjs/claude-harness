# Step 8: name-nfc

## 읽어야 할 파일

- docs/wrv-2026-12-14/ADR.md 결정 4(이름 맞추기 줄)
- `plugins/claude-harness/skills/explain/scripts/learn_check.py` `norm`
- `hooks/tests/explain-weekly.sh` `learn_check_weekly_nfd_topics_pass`

## 의도

- 새 맥락 리뷰 「확인 필요」를 지휘가 이 PR에서 고치라고 판정했다. 목록 이름이 NFD(macOS 파일 이름에서 뽑은 한글)이고 HTML이 NFC면 모든 주제가 「카드 0개」로 걸린다
- 주간 꼴에서 비교하는 양쪽(목록 이름 · 후 줄과 HTML의 data-topic · 핵심 줄 글)을 NFC로 맞춘 뒤 비교한다
- tdd: true

## 작업

- `norm`이 공백 정리 앞에 `unicodedata.normalize("NFC", …)`를 거치게 한다. `norm`은 주간 꼴만 쓴다
- 출력 줄의 주제 이름도 `norm`을 거친 값이라 NFC로 나온다

## 수용 조건

- `learn_check_weekly_nfd_topics_pass` 통과, 다른 explain 테스트 그대로 통과

## 하지 말 것

- 학습용 꼴 검사(`check`)는 바꾸지 않는다
- 테스트 파일을 고치지 않는다
