# conductor-context — 하네스 원본 줄에 「릴리스 안 된 머지 n건 …」 · 「릴리스 확인 실패」(#80). 출력 꼴 · 실패 표시 핵심만 본다(ADR-028 결정 7). test.sh 가 source 한다.
# 하네스 원본은 임시 git 레포(버전 올림 · 레이어 이동 커밋 기록을 실제로 만든다), 원격 main 은 가짜 gh 의 compare 응답. 진짜 gh 는 부르지 않는다.
printf '\n[release-line] 지휘 현황 — 설치본 뒤 원격 main 머지 · 확인 실패\n'
_rl_d="$TMP/_rl_"; rm -rf "$_rl_d"
mkdir -p "$_rl_d/seat" "$_rl_d/plugin/.claude-plugin" "$_rl_d/plugin45/.claude-plugin" "$_rl_d/plugin50/.claude-plugin"
printf '{"name":"claude-harness","version":"0.43.0"}\n' > "$_rl_d/plugin/.claude-plugin/plugin.json"
printf '{"name":"claude-harness","version":"0.45.0"}\n' > "$_rl_d/plugin45/.claude-plugin/plugin.json"
printf '{"name":"claude-harness","version":"0.50.0"}\n' > "$_rl_d/plugin50/.claude-plugin/plugin.json"
printf '#!/bin/sh\nexit 0\n' > "$_rl_d/ts"; chmod +x "$_rl_d/ts"
# 가짜 gh — 받은 인자를 적고, harness compare 는 mode 파일대로(ok: compare.json · fail: 종료 1)
{
  printf '#!/bin/sh\nprintf "%%s\\n" "$*" >> "%s"\n' "$_rl_d/gh.log"
  printf 'case "$*" in\n'
  printf '  "issue list"*) echo "[]";;\n'
  printf '  "api repos/acme/harness/compare/"*) case "$(cat "%s")" in fail) exit 1;; *) cat "%s";; esac;;\n' "$_rl_d/mode" "$_rl_d/compare.json"
  printf '  *) echo "{}";;\n'
  printf 'esac\n'
} > "$_rl_d/gh"; chmod +x "$_rl_d/gh"
_rl_git() { git -C "$_rl_d/rl-harness" -c user.email=t@t -c user.name=t "$@"; }
_rl_ver() { printf '{"name":"claude-harness","version":"%s"}\n' "$1" > "$_rl_d/rl-harness/.claude-plugin/plugin.json"; }
# 하네스 원본: 0.42.0 (#1) → 기능 (#2) → 0.43.0 올림 (#3) = 기준점 → plugin.json 을 플러그인 폴더로 옮김(#4, ADR-028 O5). 로컬 origin/main 은 옮긴 커밋
mkdir -p "$_rl_d/rl-harness/.claude-plugin" "$_rl_d/rl-harness/.claude" && git -C "$_rl_d/rl-harness" init -q
printf '{"harness":{"version":"0.43.0"}}' > "$_rl_d/rl-harness/.claude/harness.json"
_rl_ver 0.42.0; _rl_git add -A; _rl_git commit -q -m "chore: 0.42.0 (#1)"
echo x > "$_rl_d/rl-harness/x.txt"; _rl_git add -A; _rl_git commit -q -m "feat: x (#2)"
_rl_ver 0.43.0; _rl_git add -A; _rl_git commit -q -m "chore: 0.43.0 (#3)"
_rl_base="$(_rl_git rev-parse HEAD)"
_rl_git remote add origin https://github.com/acme/harness.git
mkdir -p "$_rl_d/rl-harness/plugins/claude-harness" && _rl_git mv .claude-plugin plugins/claude-harness/.claude-plugin && _rl_git commit -q -m "refactor: move (#4)"
_rl_move="$(_rl_git rev-parse HEAD)"
_rl_git update-ref refs/remotes/origin/main "$_rl_move"
# 다른 플러그인 레포: 하네스 원본이 아니다(이름 다름). 템플릿 0.34.0 이라 템플릿 꼬리는 붙는다
mkdir -p "$_rl_d/rl-other/.claude-plugin" "$_rl_d/rl-other/.claude" && git -C "$_rl_d/rl-other" init -q
printf '{"name":"other-plugin","version":"1.0.0"}\n' > "$_rl_d/rl-other/.claude-plugin/plugin.json"
printf '{"harness":{"version":"0.34.0"}}' > "$_rl_d/rl-other/.claude/harness.json"
git -C "$_rl_d/rl-other" -c user.email=t@t -c user.name=t commit -q --allow-empty -m init
git -C "$_rl_d/rl-other" remote add origin https://github.com/acme/other.git
printf '{"seat":"%s","repos":["%s","%s"]}' "$_rl_d/seat" "$_rl_d/rl-harness" "$_rl_d/rl-other" > "$_rl_d/conductor.json"

_rl_json() { # 커밋 메시지들(오래된 것부터) → compare 응답 JSON
  python3 -c 'import json,sys; m=sys.argv[1:]; print(json.dumps({"total_commits":len(m),"commits":[{"sha":"%040d"%i,"commit":{"message":x}} for i,x in enumerate(m)]}))' "$@" > "$_rl_d/compare.json"
}
_rl_run() { # $1 설치본 폴더 · $2 mode → $_rl_ctx
  printf '%s' "$2" > "$_rl_d/mode"; : > "$_rl_d/gh.log"
  _rl_ctx="$( (cd "$_rl_d/seat" && printf '{}' | env CLAUDE_CONDUCTOR_CONFIG="$_rl_d/conductor.json" CLAUDE_CONDUCTOR_GH="$_rl_d/gh" \
    CLAUDE_CONDUCTOR_TS="$_rl_d/ts" CLAUDE_PLUGIN_ROOT="$1" bash "$HOOKS/conductor-context.sh" 2>/dev/null) \
    | python3 -c 'import json,sys; print(json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"])' 2>/dev/null)"
}
_rl_line() { printf '%s\n' "$_rl_ctx" | grep -F -- "- $1 —"; }
_rl_head='- rl-harness — 트랙 손댈 것 없음'
_rl_fail() { # $1 테스트 이름 · $2 설명 — 하네스 원본 줄에 「릴리스 확인 실패」, 「릴리스 안 된 머지」 없음
  _rl_l="$(_rl_line rl-harness)"
  case "$_rl_l" in "$_rl_head · 릴리스 확인 실패"*) printf '%s' "$_rl_l" | grep -qF '릴리스 안 된 머지' && bad "$1" "[$_rl_l]" || ok "$1 — $2";; *) bad "$1" "[$_rl_l] ctx=[$_rl_ctx]";; esac
}

# ── 세기 · 꼴 ──
_rl_json "feat: a (#10)" "fix: b (#11)"
_rl_run "$_rl_d/plugin" ok
[ "$(_rl_line rl-harness)" = "$_rl_head · 릴리스 안 된 머지 2건 #10 · #11 (설치본 0.43.0)" ] \
  && ok "release_counts_with_numbers — 2건 + PR 번호 + 설치본 버전" || bad "release_counts_with_numbers" "[$(_rl_line rl-harness)] ctx=[$_rl_ctx]"
grep -qxF "api repos/acme/harness/compare/$_rl_base...main" "$_rl_d/gh.log" \
  && ok "release — 기준점은 버전이 설치본 버전이 된 커밋(버전 그대로 옮긴 커밋이 아님) · compare 1회" || bad "release 기준점" "log=[$(cat "$_rl_d/gh.log")] base=$_rl_base"
_rl_json
_rl_run "$_rl_d/plugin" ok
[ "$(_rl_line rl-harness)" = "$_rl_head" ] && ok "release_zero_no_suffix — 0건 → 꼬리 없음" || bad "release_zero_no_suffix" "[$(_rl_line rl-harness)]"

# 하네스 원본은 템플릿 꼬리를 안 붙인다 — 버전 올림 뒤 릴리스 전(템플릿 > 설치본)에 거꾸로 된 업그레이드 신호가 뜨던 사고(#95)
printf '{"harness":{"version":"0.44.0"}}' > "$_rl_d/rl-harness/.claude/harness.json"
_rl_run "$_rl_d/plugin" ok
[ "$(_rl_line rl-harness)" = "$_rl_head" ] && [ "$(_rl_line rl-other)" = "- rl-other — 트랙 손댈 것 없음 · 템플릿 0.34.0 → 설치본 0.43.0" ] \
  && ok "template_tail_skipped_for_source — 원본 템플릿 0.44.0 · 설치본 0.43.0 → 원본 줄 꼬리 없음, 다른 레포 꼬리는 그대로(#95)" \
  || bad "template_tail_skipped_for_source" "[$(_rl_line rl-harness)] [$(_rl_line rl-other)]"
printf '{"harness":{"version":"0.43.0"}}' > "$_rl_d/rl-harness/.claude/harness.json"

_rl_json "a (#10)" "b (#11)" "c (#12)" "d (#13)" "e (#14)" "f (#15)" "g (#16)"
_rl_run "$_rl_d/plugin" ok
[ "$(_rl_line rl-harness)" = "$_rl_head · 릴리스 안 된 머지 7건 #10 · #11 · #12 · #13 · #14 외 2건 (설치본 0.43.0)" ] \
  && ok "release_overflow_shows_rest — 7건은 오래된 것부터 5개 + 「외 2건」" || bad "release_overflow_shows_rest" "[$(_rl_line rl-harness)]"

# ── 확인 실패 — 0건처럼 보이지 않는다 ──
_rl_json "feat: a (#10)"
_rl_run "$_rl_d/plugin" fail
_rl_fail release_gh_error_fails "원격 조회 실패 → 「릴리스 확인 실패」"
[ "$(_rl_line rl-other)" = "- rl-other — 트랙 손댈 것 없음 · 템플릿 0.34.0 → 설치본 0.43.0" ] && printf '%s' "$_rl_ctx" | grep -qF '열린 지휘 이슈 (acme/other): 없음' \
  && ok "release_failure_isolated_to_repo — 하네스 원본 실패가 다른 레포 줄 · 이슈 줄을 막지 않는다" || bad "release_failure_isolated_to_repo" "ctx=[$_rl_ctx]"

_rl_json "feat: a (#10)"
_rl_run "$_rl_d/plugin45" ok
_rl_fail release_base_not_found_fails "기록에 설치본 버전(0.45.0) 커밋이 없음 → 「릴리스 확인 실패」"
! grep -qF '/compare/' "$_rl_d/gh.log" && ok "release — 기준점을 못 찾으면 원격 조회를 하지 않는다" || bad "release 기준점 없음 조회" "log=[$(cat "$_rl_d/gh.log")]"

# ── 레이어 이동(ADR-028 O5) — plugin.json 자리가 바뀐 앞뒤 ──
# 옮긴 커밋을 아직 안 받은 체크아웃(루트 plugin.json)도 하네스 원본으로 본다 — 줄이 조용히 사라지지 않게
# 템플릿 꼬리도 붙지 않게(#95) 템플릿만 올려 둔다
_rl_git checkout -q "$_rl_base"
printf '{"harness":{"version":"0.44.0"}}' > "$_rl_d/rl-harness/.claude/harness.json"
_rl_run "$_rl_d/plugin" ok
printf '{"harness":{"version":"0.43.0"}}' > "$_rl_d/rl-harness/.claude/harness.json"
[ "$(_rl_line rl-harness)" = "$_rl_head · 릴리스 안 된 머지 1건 #10 (설치본 0.43.0)" ] \
  && ok "release_old_checkout_still_source — 옮기기 전 체크아웃도 세고 템플릿 꼬리가 없다" || bad "release_old_checkout_still_source" "[$(_rl_line rl-harness)] ctx=[$_rl_ctx]"
# 옮긴 뒤 버전을 올린 커밋이 기준점이 된다
_rl_git checkout -q "$_rl_move"
printf '{"name":"claude-harness","version":"0.50.0"}\n' > "$_rl_d/rl-harness/plugins/claude-harness/.claude-plugin/plugin.json"
_rl_git commit -qam "chore: 0.50.0 (#5)"
_rl_new="$(_rl_git rev-parse HEAD)"; _rl_git update-ref refs/remotes/origin/main "$_rl_new"
_rl_run "$_rl_d/plugin50" ok
grep -qxF "api repos/acme/harness/compare/$_rl_new...main" "$_rl_d/gh.log" \
  && ok "release_base_after_move — 옮긴 뒤 버전 올림 커밋이 기준점" || bad "release_base_after_move" "log=[$(cat "$_rl_d/gh.log")] new=$_rl_new line=[$(_rl_line rl-harness)]"
