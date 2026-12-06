# 세션 여는 명령 스크립트 session_open.py — 값이 명령으로 갈리지 않는다 · 있던 설정을 덮지 않는다 · 비거나 틀리면 아무것도 내지 않는다(ADR-043).
# 「필요한 테스트」 (가) 막아야 할 명령 실행(값이 명령으로 갈림) · (나) 설정을 잃음 + 정상 하나(AC-1 ~ AC-6). test.sh 가 source 한다.
# 설정 파일은 CLAUDE_SESSION_OPEN_CONFIG 로 임시 폴더를 가리킨다. 실제 ~/.claude 를 읽지 않는다. 여는 명령 자리는 인자를 적기만 하는 가짜다.
printf '\n[session-open] 세션 여는 명령 — 따옴표 · 덮어쓰기 막기 · 빈 칸\n'
_so_py="$PLUGIN/scripts/session_open.py"
_so_d="$TMP/_so_"; rm -rf "$_so_d"; mkdir -p "$_so_d"
_so_tpl='opener track {track} --role {role} --cwd {cwd} --prompt {prompt} -- --effort {effort} -n {name}'
_so_want='opener track repo-t --role impl --cwd /tmp/x --prompt hello -- --effort medium -n repo-t-impl'

_so_run() { # $1 설정 파일 · 나머지는 스크립트 인자 → _so_out · _so_err · _so_rc
  local cfg="$1"; shift
  _so_out="$(env CLAUDE_SESSION_OPEN_CONFIG="$cfg" python3 "$_so_py" "$@" 2>"$_so_d/err")"; _so_rc=$?
  _so_err="$(cat "$_so_d/err")"
}
_so_render() { # $1 설정 파일 · $2 지시문 값(빈 값이면 hello) — 나머지 다섯 값은 고정
  _so_run "$1" render --cwd /tmp/x --name repo-t-impl --effort medium --prompt "${2:-hello}" --track repo-t --role impl
}
_so_cfg() { python3 -c 'import json,sys; open(sys.argv[1],"w").write(json.dumps({"command": sys.argv[2]}))' "$1" "$2"; }   # $1 파일 · $2 틀

# ── 정상: 자리 여섯이 다 채워진다 (AC-1) ──
_so_cfg "$_so_d/ok.json" "$_so_tpl"
_so_render "$_so_d/ok.json"
if [ "$_so_rc" = 0 ] && [ "$_so_out" = "$_so_want" ]; then
  ok "render_fills_all_slots — 자리마다 값이 든 명령 한 줄"
else bad "render_fills_all_slots" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi

# ── 값이 명령으로 갈리지 않는다 (AC-2) ──
_so_mark="$_so_d/pwned"; _so_args="$_so_d/args"
printf '#!/bin/sh\nprintf "%%s\\n" "$@" > "%s"\n' "$_so_args" > "$_so_d/opener"; chmod +x "$_so_d/opener"
_so_cfg "$_so_d/inj.json" "$_so_d/opener --prompt {prompt} --cwd {cwd} --effort {effort}"
_so_val="a b; touch $_so_mark 'q' \"dq\" \$(touch $_so_mark)"
_so_render "$_so_d/inj.json" "$_so_val"
rm -f "$_so_mark" "$_so_args"
[ "$_so_rc" = 0 ] && bash -c "$_so_out" >/dev/null 2>&1
_so_got="$(sed -n 2p "$_so_args" 2>/dev/null)"
if [ "$_so_rc" = 0 ] && [ ! -e "$_so_mark" ] && [ "$_so_got" = "$_so_val" ] && [ "$(sed -n 1p "$_so_args" 2>/dev/null)" = "--prompt" ]; then
  ok "render_prompt_no_injection — ; · \$( ) · 따옴표가 든 지시문이 인자 하나로 들어가고 명령으로 돌지 않는다"
else bad "render_prompt_no_injection" "rc=$_so_rc mark=$([ -e "$_so_mark" ] && echo 생김) got=[$_so_got] out=[$_so_out]"; fi

# ── 비었거나 깨졌으면 아무것도 내지 않는다 (AC-3) ──
_so_render "$_so_d/none.json"
if [ "$_so_rc" = 1 ] && [ -z "$_so_out" ] && [ -n "$_so_err" ]; then ok "render_missing_config_exit1 — 설정 파일 없음 → 종료 1 · 출력 없음"
else bad "render_missing_config_exit1" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
_so_cfg "$_so_d/empty.json" "   "
_so_render "$_so_d/empty.json"
if [ "$_so_rc" = 1 ] && [ -z "$_so_out" ]; then ok "render_empty_command_exit1 — 공백뿐인 칸 → 종료 1 · 출력 없음"
else bad "render_empty_command_exit1" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
printf '{"command": "opener {cwd}' > "$_so_d/broken.json"
_so_render "$_so_d/broken.json"
if [ "$_so_rc" = 1 ] && [ -z "$_so_out" ]; then ok "render_broken_json_exit1 — 깨진 JSON → 종료 1 · 출력 없음"
else bad "render_broken_json_exit1" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi

# ── 틀이 틀리면 아무것도 내지 않는다 (AC-4) ──
_so_cfg "$_so_d/unknown.json" "opener {cwd} {prompt} {effort} {foo}"
_so_render "$_so_d/unknown.json"
if [ -f "$_so_py" ] && [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_unknown_slot_exit2 — 모르는 자리 → 종료 2 · 출력 없음"
else bad "render_unknown_slot_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
_so_cfg "$_so_d/noeffort.json" "opener {cwd} {prompt} -n {name}"
_so_render "$_so_d/noeffort.json"
if [ -f "$_so_py" ] && [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_required_slot_missing_exit2 — {effort} 없는 틀 → 종료 2 · 출력 없음"
else bad "render_required_slot_missing_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
_so_cfg "$_so_d/quoted.json" "opener {cwd} --effort {effort} --prompt \"{prompt}\""
_so_render "$_so_d/quoted.json"
if [ -f "$_so_py" ] && [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_quoted_slot_exit2 — 따옴표로 감싼 자리 → 종료 2 · 출력 없음(겹친 따옴표 안에서 \$( )가 풀리지 않게)"
else bad "render_quoted_slot_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
# 리뷰 1회차 🟡: 더 긴 큰따옴표 글 안의 자리 · 한쪽만 붙은 자리도 따옴표 안이다(값 속 $( )가 실행됐다)
_so_cfg "$_so_d/inquote.json" "opener {cwd} --effort {effort} \"run {prompt}\""
_so_render "$_so_d/inquote.json"
if [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_slot_in_long_double_quote_exit2 — \"run {prompt}\" → 종료 2 · 출력 없음"
else bad "render_slot_in_long_double_quote_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
_so_cfg "$_so_d/halfquote.json" "opener {cwd} --effort {effort} '--prompt={prompt}'"
_so_render "$_so_d/halfquote.json"
if [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_slot_half_quoted_exit2 — '--prompt={prompt}' → 종료 2 · 출력 없음"
else bad "render_slot_half_quoted_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
# 리뷰 2회차: 자리 바로 앞 $ 는 값을 $'…'(ANSI-C)로 바꿔 값 속 $( )가 실행됐다 · \ 바로 뒤 자리는 값의 첫 따옴표를 이스케이프한다
_so_cfg "$_so_d/dollar.json" "opener {cwd} --effort {effort} \${prompt}"
_so_render "$_so_d/dollar.json"
if [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_dollar_slot_exit2 — \${prompt} → 종료 2 · 출력 없음"
else bad "render_dollar_slot_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
_so_cfg "$_so_d/bslash.json" "opener {cwd} --effort {effort} \\{prompt}"
_so_render "$_so_d/bslash.json"
if [ "$_so_rc" = 2 ] && [ -z "$_so_out" ]; then ok "render_backslash_slot_exit2 — \\{prompt} → 종료 2 · 출력 없음"
else bad "render_backslash_slot_exit2" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
# 통과시킬 입력: 자리 밖의 따옴표 글은 그대로 둔다
_so_cfg "$_so_d/litquote.json" "opener --model 'm x' --note \"a b\" --cwd {cwd} --effort {effort} --prompt {prompt}"
_so_render "$_so_d/litquote.json"
if [ "$_so_rc" = 0 ] && [ "$_so_out" = "opener --model 'm x' --note \"a b\" --cwd /tmp/x --effort medium --prompt hello" ]; then
  ok "render_quoted_literal_elsewhere_ok — 자리 밖 따옴표 글은 통과 · 그대로"
else bad "render_quoted_literal_elsewhere_ok" "rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi

# ── 있던 설정을 덮지 않는다 (AC-5) ──
_so_cfg "$_so_d/keep.json" "mine {cwd} {prompt} {effort}"; cp "$_so_d/keep.json" "$_so_d/keep.bak"
_so_run "$_so_d/keep.json" set "$_so_tpl"
if [ "$_so_rc" = 1 ] && cmp -s "$_so_d/keep.json" "$_so_d/keep.bak"; then ok "set_keeps_existing_command — 칸이 있으면 종료 1 · 파일 그대로"
else bad "set_keeps_existing_command" "rc=$_so_rc err=[$_so_err] file=[$(cat "$_so_d/keep.json")]"; fi
printf '{"command": ' > "$_so_d/broken2.json"; cp "$_so_d/broken2.json" "$_so_d/broken2.bak"
_so_run "$_so_d/broken2.json" set "$_so_tpl"
if [ "$_so_rc" = 1 ] && cmp -s "$_so_d/broken2.json" "$_so_d/broken2.bak"; then ok "set_broken_file_untouched — 깨진 파일은 덮지 않는다 · 종료 1"
else bad "set_broken_file_untouched" "rc=$_so_rc err=[$_so_err] file=[$(cat "$_so_d/broken2.json")]"; fi

# ── 없으면 쓰고, 쓴 틀로 채운다 (AC-6) ──
_so_new="$_so_d/fresh/sub/session-open.json"
_so_run "$_so_new" set "$_so_tpl"; _so_setrc=$_so_rc
_so_render "$_so_new"
if [ "$_so_setrc" = 0 ] && [ "$_so_rc" = 0 ] && [ "$_so_out" = "$_so_want" ]; then ok "set_writes_then_render — 없는 폴더까지 만들어 쓰고, 다시 채우면 AC-1과 같은 줄"
else bad "set_writes_then_render" "setrc=$_so_setrc rc=$_so_rc out=[$_so_out] err=[$_so_err]"; fi
