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
# 실제 GitHub 처럼 상태 설명의 4바이트 글자(이모지)는 거절한다(rvg 실제 환경에서 겪음)
printf '%s' "\$*" | python3 -c 'import sys; s=sys.stdin.buffer.read().decode("utf-8","replace"); sys.exit(1 if any(ord(c) > 0xFFFF for c in s) else 0)' \
  || { echo "Description doesn't accept 4-byte Unicode" >&2; exit 1; }
exit 0
FAKE
chmod +x "$_rs_d/bin/gh"
_rs_ledger="$_rs_d/r/$(git -C "$_rs_d/r" rev-parse --git-common-dir)/claude-review.json"   # 장부는 worktree 공용 · 브랜치 키(리뷰 1회차)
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
    "$1" "${RS_CWD:-$_rs_d/r}" "$_rs_d/t.jsonl" | PATH="$_rs_d/bin:$PATH" python3 "$HOOKS/lib/review_status.py" 2>/dev/null)
  _rs_rc=$?
}
_rs_post() { grep 'statuses/' "$_rs_d/gh.log" 2>/dev/null; }   # 상태 올리기 줄
_rs_open() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(" ".join(sorted(d.get(sys.argv[2],{}).get("open",{}))))' "$_rs_ledger" "${RS_BRANCH:-work}" 2>/dev/null; }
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
[ "$_rs_rc" = 0 ] && _rs_post | grep -q 'state=failure' && _rs_post | grep -q '경고 1' && ! _rs_post | grep -q 'a.py' \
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
# 리뷰 2회차(step 8): 고친 앞 번호를 본문에서 대괄호로 다시 써도(옛 등급 기호와 함께여도) resolved 가 이긴다
_rs_run "$_rs_A" "$(printf '요약\n- [%s-7] 🟡 b.py:1 — 경고\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h2")" handback
_rs_run "$_rs_A" "$(printf '앞 지적 확인\n- [%s-7] 🟡 → 고쳐짐\nREVIEW-RESULT %s resolved=%s-7' "$_rs_s1" "$_rs_h2" "$_rs_s1")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q 'state=success' && [ -z "$(_rs_open)" ] \
  && ok "resolved 에 적은 앞 번호를 본문에 다시 써도 지운다" || bad "resolved 앞 번호 다시 씀" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] open=[$(_rs_open)]"

# 리뷰 1회차 · 실제 환경 수정(step 7)
_rs_fail_only() { [ "$_rs_rc" = 0 ] && _rs_post | grep -q 'state=failure'; }
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- [%s-1] 🟡 a.py:3 — 경고\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h1")" handback
[ "$_rs_rc" = 0 ] && _rs_post | grep -q 'state=failure' && [ -z "$_rs_out" ] \
  && ok "🟡 하나: 설명은 GitHub 이 받는 글자(4바이트 없음)" || bad "4바이트 설명" "rc=$_rs_rc out=[$_rs_out] gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '4. **발견 사항**\n   - [%s-1] 🟡 a.py:3 — 경고\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h1")" handback
_rs_fail_only && [ "$(_rs_open)" = "$_rs_s1-1" ] && ok "들여쓴 지적 줄도 센다" || bad "들여쓴 지적 줄" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] open=[$(_rs_open)]"
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- [%s-1] **🟡 경고** a.py\n* [%s-2] \342\232\240 못 돌림\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_s1" "$_rs_h1")" handback
_rs_fail_only && [ "$(_rs_open)" = "$_rs_s1-1 $_rs_s1-2" ] && _rs_post | grep -q '경고 1' && _rs_post | grep -q '확인 필요 1' \
  && ok "굵은 등급 · VS16 없는 ⚠ 도 센다" || bad "굵은 등급 · ⚠" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] open=[$(_rs_open)]"
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- [%s-1] 등급을 빠뜨린 지적\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_h1")" handback
_rs_fail_only && _rs_post | grep -q '확인 필요 1' && ok "번호만 있고 등급이 없으면 확인 필요로 센다" || bad "등급 없는 번호" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"
rm -f "$_rs_ledger"
_rs_run "$_rs_A" "$(printf '요약\n- [%s-1] 🔴 a.py:3 — 크리티컬\n5. 인계 대상\n- [%s-1] · 수정 step\nREVIEW-RESULT %s resolved=-' "$_rs_s1" "$_rs_s1" "$_rs_h1")" handback
_rs_fail_only && _rs_post | grep -q '크리티컬 1' && _rs_post | grep -q '확인 필요 0' \
  && ok "번호가 다시 나와도 처음 등급을 쓴다" || bad "번호 다시 나옴" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)]"
# worktree 를 지우고 새 worktree 에서 같은 브랜치를 다시 리뷰해도 앞 🟡 가 남는다
rm -f "$_rs_ledger"
git -C "$_rs_d/r" worktree add -q "$_rs_d/w1" -b feat 2>/dev/null
_rs_hf="$(git -C "$_rs_d/w1" rev-parse HEAD)"; _rs_sf="${_rs_hf:0:7}"
RS_CWD="$_rs_d/w1" _rs_run "$_rs_A" "$(printf '요약\n- [%s-9] 🟡 a.py:3 — 경고\nREVIEW-RESULT %s resolved=-' "$_rs_sf" "$_rs_hf")" handback
git -C "$_rs_d/r" worktree remove "$_rs_d/w1" 2>/dev/null; git -C "$_rs_d/r" worktree add -q "$_rs_d/w2" feat 2>/dev/null
RS_CWD="$_rs_d/w2" _rs_run "$_rs_A" "$(printf '고친 곳만 봤다\nREVIEW-RESULT %s resolved=-' "$_rs_hf")" handback
_rs_fail_only && [ "$(RS_BRANCH=feat _rs_open)" = "$_rs_sf-9" ] \
  && ok "장부는 worktree 가 달라도 브랜치로 이어진다" || bad "worktree 장부" "rc=$_rs_rc gh=[$(cat "$_rs_d/gh.log" 2>/dev/null)] open=[$(RS_BRANCH=feat _rs_open)]"
