# hooks/test.sh — source 한 테스트 파일에 문법 오류가 있으면 실패(0이 아닌 종료)로 끝나야 한다. test.sh 가 source 한다.
# 왜: source 는 오류 줄에서 그 파일의 남은 케이스를 조용히 건너뛴다. PR CI가 없어 local-test 체크(= test.sh 종료 코드)가 머지 신호다(ADR-034).
# 임시 레포에 test.sh · test_pick.py · test-map.tsv 사본과 문법 오류 테스트 파일 하나를 두고, --since HEAD 로 그 파일만 골라 /bin/bash 로 돌린다.
# 임시 파일은 $TMP 아래에만 만든다 — test.sh 가 끝날 때 $TMP 를 통째로 지운다. 레포에는 남지 않는다.
printf '\n[source-syntax-error] test.sh — source 한 테스트 파일의 문법 오류는 실패\n'
_se_d=$(mktemp -d "$TMP/_se_XXXX")
mkdir -p "$_se_d/hooks/tests"
cp "$TDIR/test.sh" "$TDIR/test_pick.py" "$TDIR/test-map.tsv" "$_se_d/hooks/"
(cd "$_se_d" && git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -q -m init)
# 커밋하지 않은 파일 하나 — test_pick.py 가 이것만 고른다(표의 hooks/tests/*.sh → {self}). 본문 케이스는 돌지 않는다
printf '%s\n' 'ok "앞 케이스"' 'if then' 'ok "뒤 케이스"' > "$_se_d/hooks/tests/zz-syntax-error.sh"
_se_out=$(cd "$_se_d" && /bin/bash hooks/test.sh --since HEAD 2>&1); _se_code=$?
[ "$_se_code" != 0 ] && printf '%s\n' "$_se_out" | grep -q '실패 [1-9]' \
  && ok "source_syntax_error_fails — 문법 오류가 든 테스트 파일이 있으면 test.sh 가 실패로 끝난다" \
  || bad "source_syntax_error_fails" "exit=$_se_code $(printf '%s\n' "$_se_out" | tail -n 3 | tr '\n' ' ')"
