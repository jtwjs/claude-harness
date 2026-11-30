# hypothesis-gate 는 지휘 자리에서만 켜진다(ADR-028 결정 6 — 하네스 레포에서도 꺼짐). test.sh 가 source 한다.
# 하네스 레포는 0줄 · exit 0. block-dangerous-bash(모든 레포)는 지금 동작 그대로 고정한다.
# HOME · 원장 · 기록 · 지휘 설정은 임시 폴더로 — 실제 ~/.claude 를 읽거나 쓰지 않는다.
printf '\n[quiet-without-harness] hypothesis-gate 는 지휘 자리에서만, 안전 훅은 그대로\n'
_qh_d="$TMP/_qh_"; rm -rf "$_qh_d"
mkdir -p "$_qh_d/home" "$_qh_d/harness/.claude" "$_qh_d/plain" "$_qh_d/seat"
(cd "$_qh_d/harness" && git init -q); echo '{}' > "$_qh_d/harness/.claude/harness.json"
(cd "$_qh_d/seat" && git init -q)   # 지휘 자리 — harness.json 없음
printf '{"seat":"%s","repos":[]}' "$_qh_d/seat" > "$_qh_d/conductor.json"
_qh_run() { # $1 경우 · $2 폴더 · $3 훅 파일 · $4 stdin → 종료 코드. 출력은 $_qh_d/<경우>.out, 기록은 <경우>.tsv
  (cd "$2" && printf '%s' "$4" | env HOME="$_qh_d/home" GIT_CEILING_DIRECTORIES="$_qh_d" \
    CLAUDE_HARNESS_HOOK_LOG="$_qh_d/$1.tsv" CLAUDE_CONDUCTOR_CONFIG="$_qh_d/conductor.json" \
    CLAUDE_HYPOTHESIS_LEDGER="$_qh_d/ledger.jsonl" CLAUDE_HYPOTHESIS_GATE_CONFIG="$_qh_d/gate.json" \
    CLAUDE_GH_ACCOUNTS="$_qh_d/gh-accounts.txt" \
    bash "$HOOKS/$3" >"$_qh_d/$1.out" 2>&1); echo $?
}
_qh_result() { awk -F'\t' '{print $4}' "$_qh_d/$1.tsv" 2>/dev/null | tr '\n' ' ' | sed 's/ $//'; }

# ── hypothesis-gate ──
_qh_c=$(_qh_run hg-harness "$_qh_d/harness" hypothesis-gate.sh '{"prompt":"x"}')
if [ "$_qh_c" = "0" ] && [ ! -s "$_qh_d/hg-harness.out" ] && [ "$(_qh_result hg-harness)" = "noseat" ]; then ok "hypothesis-gate 하네스 레포(지휘 자리 아님) → 0줄 · 기록 noseat"; else bad "hg 하네스 레포" "exit=$_qh_c [$(cat "$_qh_d/hg-harness.out")] [$(_qh_result hg-harness)]"; fi

# ── block-dangerous-bash — 하네스 없는 폴더에서도 deny 패턴을 막는다(바꾸지 않음) ──
_qh_cmd='{"tool_input":{"command":"git push -f origin main"}}'
for _qh_w in plain; do
  _qh_c=$(_qh_run bd-$_qh_w "$_qh_d/$_qh_w" block-dangerous-bash.sh "$_qh_cmd")
  [ "$_qh_c" = "2" ] && ok "block-dangerous-bash $_qh_w(하네스 없음)에서도 deny 패턴 → exit 2" || bad "bd $_qh_w" "exit=$_qh_c [$(cat "$_qh_d/bd-$_qh_w.out")]"
done
rm -rf "$_qh_d"
