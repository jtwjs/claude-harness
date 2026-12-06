# Step 5: fix-latest-slot

## 읽어야 할 파일

- docs/evl-2026-12-06/ADR.md ADR-045 「결정」 D1(갱신) · D4
- plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py (고칠 파일)
- hooks/tests/test_eval_baseline.py (읽기만 — 이 step의 테스트)

## 의도

- 채우는 수용 조건: AC-1 · AC-2 — 리뷰 1회차 W2를 고친다. 지금은 칸 하나라도 다르면 알림이 떠서, `fire` 칸이 옛 모델로 남으면 새 모델로 점검을 다시 돌려도 알림이 안 꺼진다

## 작업

1. `eval_baseline.py`
   - 비어 있지 않은 칸(`fire` · `outcome`)마다 `date`가 `YYYY-MM-DD` 꼴 문자열인지 본다. 아니면 `확인 못 함: <칸> 칸에 date(YYYY-MM-DD)가 없음`, 종료 2
   - 그 칸들 중 `date`가 가장 늦은 칸만 비교 대상으로 둔다. 날짜가 같으면 그 칸들을 다 둔다(문자열 비교로 충분하다)
   - 비교 대상 칸의 모델이 모두 지금 모델과 같으면 `같음: 기준점 모델 <모델>`(종료 0), 하나라도 다르면 지금과 같은 꼴의 한 줄 알림(종료 1). 알림 줄에는 비교 대상 칸 중 다른 칸만 적는다
   - 표지 확인 · 빈 모델 ID 확인 · 기준점 파일 없음 · 읽기 오류의 순서와 줄은 그대로 둔다
   - docstring에 「칸이 여럿이면 날짜가 가장 늦은 칸만 비교한다(하네스 레포 ADR-045 D4)」를 더한다

## Acceptance Criteria

- `verify."$step".test`(`bash hooks/test.sh --since {since}`) 통과 — 검증 세션이 판정한다
- 엣지 5축:
  - 빈 값·경계: 해당 없음: 날짜가 같은 칸은 드문 입력이라 테스트를 두지 않고 step 6에서 손으로 본다
  - 비정상 입력: 해당 없음: date가 없는 칸은 step 6에서 손으로 본다
  - 실패 경로: 해당 없음: 읽기 오류 경로는 바뀌지 않는다
  - 상태 전이: `test_only_latest_slot_is_compared` · `test_different_model_alerts`
  - 동시성: 해당 없음: 파일 하나를 읽기만 한다

## 검증 절차

1. 검증 세션이 판정 스크립트 둘을 돌린다. 구현 쪽은 테스트를 돌리지 않는다
2. 결과는 검증 세션이 `phases/evl-alert/index.json` step 5에 적는다

## 금지사항

- hook 우회(`--no-verify`) · 요청 범위 밖 수정 · 테스트 파일(`hooks/test.sh` · `hooks/tests/**` · `hooks/test-map.tsv`) 수정 금지
- `evals/baseline.json` · `harness-doctor` SKILL.md는 이 step에서 고치지 않는다
- 쌓기만 하는 기록은 고치지 않는다. `~/.claude` 아래를 읽지 않는다
- 커밋 메시지에 머지 명령 글자를 쓰지 않는다
