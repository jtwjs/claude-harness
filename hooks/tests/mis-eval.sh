# 지시 오해 eval(scripts/mis-eval.py, ADR-065) 테스트를 돌린다. test.sh 가 source 한다.
# 케이스는 test_mis_eval.py 에 있다. 실제 claude · gh · ~/.claude 에 닿지 않는다(임시 HOME · MIS_CONFIG_DIR).
printf '\n[mis-eval] hooks/tests/test_mis_eval.py\n'
if _me_out=$(cd "$ROOT" && python3 -m unittest hooks/tests/test_mis_eval.py 2>&1); then
  ok "지시 오해 eval 테스트 통과 — $(printf '%s\n' "$_me_out" | grep -E '^Ran ' | tail -1)"
else
  bad "지시 오해 eval 테스트 실패" "$(printf '%s\n' "$_me_out" | grep -E '^(FAIL|ERROR):|^Ran |^FAILED' | head -8 | tr '\n' ' ')"
fi
