# 지휘 자리 연결 검사 · 허브 확인(plugins/claude-harness/skills/harness-init/scripts/seat_check.py, ADR-029) 단위 테스트를 돌린다. test.sh 가 source 한다.
# seat_check.py 는 seat_setup.py 의 읽기 함수를 쓰므로 둘 중 하나가 바뀌면 돈다. 케이스는 test_seat_check.py 에 있다.
# 끊겨도 조용한 것을 잡는 검사라 대표 케이스만 둔다.
printf '\n[seat-check] hooks/tests/test_seat_check.py\n'
if _sk_out=$(cd "$ROOT" && python3 -m unittest hooks/tests/test_seat_check.py 2>&1); then
  ok "지휘 자리 검사 테스트 통과 — $(printf '%s\n' "$_sk_out" | grep -E '^Ran ' | tail -1)"
else
  bad "지휘 자리 검사 테스트 실패" "$(printf '%s\n' "$_sk_out" | grep -E '^(FAIL|ERROR):|^Ran |^FAILED' | head -8 | tr '\n' ' ')"
fi
