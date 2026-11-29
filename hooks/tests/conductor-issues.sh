# conductor issues.py — 이슈 의존(막힘 · 하위)과 「지금 진행 가능한 것」을 gh api graphql 로 감싼다. test.sh 가 source 한다.
# 가짜 gh(CLAUDE_CONDUCTOR_GH)가 받은 인자를 파일에 적고, 하위 명령마다 넘긴 graphql 인자를 본다. 진짜 gh 는 부르지 않는다.
printf '\n[conductor-issues] block · sub 방향 · ready 필터 · 실패 종료\n'
_ci_py="$(cd "$HOOKS/.." && pwd)/skills/conductor/scripts/issues.py"
_ci_log="$TMP/ci-gh.log"
_ci_ready="$TMP/ci-ready.json"
_ci_gh="$TMP/ci-gh"
{
  printf '#!/bin/sh\n'
  printf 'printf "%%s\\n" "$*" >> "%s"\n' "$_ci_log"
  cat <<'SH'
case "$1 $2" in
  "issue view") [ "$3" = 404 ] && { echo "no issue 404" >&2; exit 1; }; echo "I_$3";;
  "api graphql")
    case "$*" in
      *mutation*) echo '{"data":{"x":{"issue":{"number":1}}}}';;
SH
  printf '      *) cat "%s";;\n' "$_ci_ready"
  cat <<'SH'
    esac;;
  *) echo "unexpected: $*" >&2; exit 9;;
esac
SH
} > "$_ci_gh"
chmod +x "$_ci_gh"
cat > "$_ci_ready" <<'JSON'
{"data":{"repository":{"issues":{"nodes":[
 {"number":1,"title":"결정 D","labels":{"nodes":[{"name":"conductor"},{"name":"decision"}]},"blockedBy":{"nodes":[]}},
 {"number":2,"title":"막힌 후속","labels":{"nodes":[{"name":"conductor"},{"name":"follow-up"},{"name":"track:fe"}]},"blockedBy":{"nodes":[{"number":1,"state":"OPEN"}]}},
 {"number":3,"title":"풀린 후속","labels":{"nodes":[{"name":"conductor"},{"name":"follow-up"},{"name":"track:fe"},{"name":"track:be"}]},"blockedBy":{"nodes":[{"number":7,"state":"CLOSED"}]}},
 {"number":4,"title":"계약 변경","labels":{"nodes":[{"name":"conductor"},{"name":"contract-change"}]},"blockedBy":{"nodes":[]}}
]}}}}
JSON
_ci_run() { : > "$_ci_log"; CLAUDE_CONDUCTOR_GH="$_ci_gh" python3 "$_ci_py" "$@" 2>"$TMP/ci.err"; }

# ① block 12 10 — 노드 id 를 -R 레포에서 받아 addBlockedBy(#12 가 #10 에 막힌다)
_ci_out=$(_ci_run block 12 10 --repo acme/x); _ci_code=$?
[ "$_ci_code" = "0" ] && grep -qE '^issue view 12 .*-R acme/x' "$_ci_log" && grep -qF 'api graphql -f query=mutation($i:ID!,$b:ID!){addBlockedBy(input:{issueId:$i,blockingIssueId:$b}){issue{number}}} -f i=I_12 -f b=I_10' "$_ci_log" \
  && ok "block: --repo 레포에서 id 조회 · addBlockedBy · issueId=#12 · blockingIssueId=#10" || bad "block" "exit=$_ci_code log=[$(cat "$_ci_log")]"

# ② sub 9 12 — #12 를 #9 의 하위로
_ci_out=$(_ci_run sub 9 12); _ci_code=$?
[ "$_ci_code" = "0" ] && grep -qF 'api graphql -f query=mutation($p:ID!,$c:ID!){addSubIssue(input:{issueId:$p,subIssueId:$c}){issue{number}}} -f p=I_9 -f c=I_12' "$_ci_log" \
  && ok "sub: addSubIssue · issueId=부모 #9 · subIssueId=자식 #12" || bad "sub graphql" "exit=$_ci_code log=[$(cat "$_ci_log")]"

# ③ ready --repo acme/x — 열린 conductor 이슈를 한 번에 받아 decision · 열린 차단을 뺀다
_ci_out=$(_ci_run ready --repo acme/x); _ci_code=$?
_ci_flat=$(tr '\n' ' ' < "$_ci_log")
printf '%s' "$_ci_flat" | grep -qF -- '-f owner=acme' && printf '%s' "$_ci_flat" | grep -qF -- '-f name=x' && [ "$_ci_out" = "$(printf '#3 [track:fe,track:be] 풀린 후속\n#4 [] 계약 변경')" ] \
  && ok "ready: --repo 레포(owner/name)로 조회 · decision · 열린 차단은 빼고 「#번호 [track:…] 제목」" || bad "ready" "out=[$_ci_out] log=[$_ci_flat]"

# ④ 실패는 0 이 아닌 종료 — 부른 쪽이 §4 「실패하면」(Blocked-by 본문 · blocked 라벨)으로 간다
_ci_out=$(_ci_run block 404 10 --repo acme/x); _ci_code=$?
[ "$_ci_code" != "0" ] && ! grep -q '^api graphql' "$_ci_log" && [ -s "$TMP/ci.err" ] \
  && ok "id 조회 실패 → 0 아닌 종료 · mutation 안 부름 · stderr" || bad "id 실패" "exit=$_ci_code log=[$(cat "$_ci_log")]"
