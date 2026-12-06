# hooks/lib/review_status.py — code-reviewer 가 끝나면 결과 줄을 읽어 리뷰한 커밋에 code-review 커밋 상태를 올린다(ADR-044). test.sh 가 source 한다.
# 임시 레포 · 가짜 gh(인자를 남김, RS_GH_FAIL=1 이면 실패) · 가린 서브에이전트 기록 파일로 돈다. 진짜 GitHub 는 부르지 않는다.
printf '\n[review-status] 끝 훅 — 리뷰 결과 줄을 code-review 상태로\n'
_rs_d="$TMP/_rs_"; mkdir -p "$_rs_d/bin" "$_rs_d/r"
(cd "$_rs_d/r" && git init -q -b work && git -c user.email=t@t -c user.name=t commit -q --allow-empty -m a)
_rs_h1="$(git -C "$_rs_d/r" rev-parse HEAD)"
cat > "$_rs_d/bin/gh" <<FAKE
#!/bin/sh
printf '%s\n' "\$*" >> "$_rs_d/gh.log"
[ -n "\${RS_GH_FAIL:-}" ] && { echo "HTTP 422" >&2; exit 1; }
exit 0
FAKE
chmod +x "$_rs_d/bin/gh"
_rs_ledger="$_rs_d/r/$(git -C "$_rs_d/r" rev-parse --git-path claude-review.json)"
# $1 에이전트 · $2 보고 글 · $3 꼴(handback | text) → _rs_rc · _rs_out, gh 기록은 $_rs_d/gh.log
_rs_run() {
  rm -f "$_rs_d/gh.log"
  python3 - "$2" "$3" "$_rs_d/t.jsonl" <<'RSPY'
import json, sys
msg, kind, out = sys.argv[1], sys.argv[2], sys.argv[3]
lines = [{"message": {"role": "user", "content": [{"type": "text", "text": "go"}]}},
         {"message": {"role": "assistant", "content": [{"type": "tool_use", "name": "Bash", "input": {"command": "git rev-parse HEAD"}}]}}]
if kind == "handback":
    lines.append({"message": {"role": "assistant", "content": [{"type": "tool_use", "name": "SubagentHandback", "input": {"message": msg}}]}})
else:
    lines.append({"message": {"role": "assistant", "content": [{"type": "text", "text": msg}]}})
open(out, "w").write("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in lines))
RSPY
  _rs_out=$(python3 -c 'import json,sys; print(json.dumps({"hook_event_name":"SubagentStop","agent_type":sys.argv[1],"agent_id":"a1","cwd":sys.argv[2],"agent_transcript_path":sys.argv[3]}))' \
    "$1" "$_rs_d/r" "$_rs_d/t.jsonl" | PATH="$_rs_d/bin:$PATH" python3 "$HOOKS/lib/review_status.py" 2>/dev/null)
  _rs_rc=$?
}
_rs_post() { grep 'statuses/' "$_rs_d/gh.log" 2>/dev/null; }   # 상태 올리기 줄
_rs_open() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(" ".join(sorted(d.get("work",{}).get("open",{}))))' "$_rs_ledger" 2>/dev/null; }
_rs_A='claude-harness:code-reviewer'
_rs_s1="${_rs_h1:0:7}"

# 빈 값 · 경계
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- 🟢 이름을 다듬는다\nREVIEW-RESULT %s resolved=-' "$_rs_h1")" handback
[ "$_rs_rc" = 0 ] && [ "$(_rs_post | wc -l | tr -d ' ')" = 1 ] && _rs_post | grep -q "statuses/$_rs_h1" && _rs_post | grep -q 'state=success' \
  && _rs_post | grep -q 'context=code-review' && _rs_post | grep -q -- '-X POST' \
  && ok "지적 없음: success 한 번(결과 줄 커밋)" || bad "지적 없음" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] out=[$_rs_out]"
_rs_run 'claude-harness:test-writer' "$(printf 'REVIEW-RESULT %s resolved=-' "$_rs_h1")" handback
[ "$_rs_rc" = 0 ] && [ ! -s "$_rs_d/gh.log" ] && ok "다른 에이전트: gh 0번" || bad "다른 에이전트" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"

# 비정상 입력
_rs_run "$_rs_A" "$(printf '요약만 쓰고 결과 줄을 빠뜨렸다\n- [%s-1] 🟡 a.py:3 — 경고' "$_rs_s1")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q "statuses/$_rs_h1" && _rs_post | grep -q 'state=failure' && _rs_post | grep -q '결과 줄 없음' \
  && ok "결과 줄 없음: HEAD 에 failure" || bad "결과 줄 없음" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\nREVIEW-RESULT %s resolved=-' "$_rs_h1")" text
[ "$_rs_rc" = 0 ] && _rs_post | grep -q "statuses/$_rs_h1" && _rs_post | grep -q 'state=success' \
  && ok "넘김 도구 없음: 마지막 글에서 결과 줄" || bad "넘김 도구 없음" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"

# 실패 경로
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- [%s-1] 🟡 a.py:3 — 경고\n- 🟢 이름\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h1")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q 'state=failure' && _rs_post | grep -q '🟡 1' && ! _rs_post | grep -q 'a.py' \
  && ok "🟡 하나: failure" || bad "🟡 하나" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- [%s-1] ⚠️ b.py:9 — 못 돌림\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h1")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q 'state=failure' && _rs_post | grep -q '확인 필요 1' \
  && ok "확인 필요 하나: failure" || bad "확인 필요 하나" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"
rm -f "$_rs_ledger"
RS_GH_FAIL=1 _rs_run "$_rs_A" "$(printf '요약\n- [%s-1] 🟡 a.py:3 — 경고\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h1")" handback
[ "$_rs_rc" = 0 ] && printf '%s' "$_rs_out" | python3 -c 'import json,sys; m=json.load(sys.stdin).get("systemMessage",""); sys.exit(0 if "push 뒤 리뷰를 다시 부른다" in m else 1)' 2>/dev/null \
  && [ "$(_rs_open)" = "$_rs_s1-1" ] \
  && ok "올리기 실패: 종료 0 · systemMessage · 장부는 씀" || bad "올리기 실패" "rc=$_rs_rc out=[$_rs_out] open=[$(_rs_open)]"

# 상태 전이 — 앞 리뷰의 🟡 를 장부가 들고, 다시 부른 리뷰(고친 곳만)가 resolved 로 말해야 지운다
(cd "$_rs_d/r" && git -c user.email=t@t -c user.name=t commit -q --allow-empty -m b)
_rs_h2="$(git -C "$_rs_d/r" rev-parse HEAD)"
_rs_run "$_rs_A" "$(printf '고친 곳만 봤다\nREVIEW-RESULT %s resolved=-' "$_rs_h2")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q "statuses/$_rs_h2" && _rs_post | grep -q 'state=failure' && [ "$(_rs_open)" = "$_rs_s1-1" ] \
  && ok "앞 🟡 안 고침: failure · 장부에 남음" || bad "앞 🟡 안 고침" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] open=[$(_rs_open)]"
_rs_run "$_rs_A" "$(printf '고친 곳만 봤다\nREVIEW-RESULT %s resolved=%s-1' "$_rs_h2" "$_rs_s1")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q "statuses/$_rs_h2" && _rs_post | grep -q 'state=success' && [ -z "$(_rs_open)" ] \
  && ok "앞 🟡 고침: success · 장부 비움" || bad "앞 🟡 고침" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] open=[$(_rs_open)]"
