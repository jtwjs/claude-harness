# 지휘 자리 설치(plugins/claude-harness/skills/harness-init/scripts/seat_setup.py, ADR-029) 단위 테스트를 돌린다. test.sh 가 source 한다.
# 사용자 파일(설정 · 지휘 폴더)에 쓰는 스크립트라 둔다(ADR-028 D7). 케이스는 test_seat_setup.py 에 있다.
printf '\n[seat-setup] hooks/tests/test_seat_setup.py\n'
if _ss_out=$(cd "$ROOT" && python3 -m unittest hooks/tests/test_seat_setup.py 2>&1); then
  ok "지휘 자리 설치 테스트 통과 — $(printf '%s\n' "$_ss_out" | grep -E '^Ran ' | tail -1)"
else
  bad "지휘 자리 설치 테스트 실패" "$(printf '%s\n' "$_ss_out" | grep -E '^(FAIL|ERROR):|^Ran |^FAILED' | head -8 | tr '\n' ' ')"
fi
