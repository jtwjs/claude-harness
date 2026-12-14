# Step 7: weekly-table-chars

## 읽어야 할 파일

- CLAUDE.md, docs/wrv-2026-12-14/ADR.md 결정 4(`chars` 아래 줄)
- `plugins/claude-harness/skills/explain/scripts/learn_check.py` `chars_line`
- `hooks/tests/explain-weekly.sh` 「chars: 이번 주 표 장은 세지 않는다」 두 테스트

## 의도

- step 6 실측에서 W50 주제 17개의 이번 주 표 장이 407자로 `chars`에 걸렸다. 표 길이는 목록이 정해서 채우는 쪽이 줄일 수 없다
- 주간 꼴의 이번 주 표 장(`section#table` 안 장)은 `chars`에서 세지 않는다. 카드 장 · 갈래 머리 장은 그대로 센다
- tdd: true

## 작업

- `chars_line`이 `section#table` 안 장을 건너뛰게 한다. `sources` · `result`를 건너뛰는 방식과 같게 둔다
- 학습용 꼴에는 `section#table`이 없어서 학습용 줄 · 순서 · 종료 코드는 그대로다
- docstring 한 줄을 맞춘다

## 수용 조건

- `learn_check_weekly_table_long_passes` · `learn_check_weekly_card_long_fails` 통과
- 다른 explain 테스트 그대로 통과

## 하지 말 것

- 상한 값(400)을 바꾸지 않는다
- 테스트 파일을 고치지 않는다
