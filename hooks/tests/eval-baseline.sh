# 덜기 점검 알림 판정(plugins/claude-harness/skills/harness-doctor/scripts/eval_baseline.py, ADR-045) 단위 테스트를 돌린다. test.sh 가 source 한다.
# 케이스는 test_eval_baseline.py 에 있다. #61 끝 조건(다름 → 한 줄, 같음 → 없음)과 대상 레포의 「해당 없음」만 본다.
printf '\n[eval-baseline] hooks/tests/test_eval_baseline.py\n'
if _eb_out=$(cd "$ROOT" && python3 -m unittest hooks/tests/test_eval_baseline.py 2>&1); then
  ok "덜기 점검 알림 판정 테스트 통과 — $(printf '%s\n' "$_eb_out" | grep -E '^Ran ' | tail -1)"
else
  bad "덜기 점검 알림 판정 테스트 실패" "$(printf '%s\n' "$_eb_out" | grep -E '^(FAIL|ERROR):|^Ran |^FAILED' | head -8 | tr '\n' ' ')"
fi
