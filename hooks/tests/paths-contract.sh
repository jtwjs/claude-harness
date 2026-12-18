# 경로 계약 읽는 함수(ADR-071 결정 3) — plugins/claude-harness/hooks/lib/paths.py. test.sh 가 source 한다.
# 계약 파일은 $TMP 안 가짜(CLAUDE_HARNESS_PATHS), HOME 도 $TMP 안 가짜다 — 실제 ~/.config 를 읽지 않는다.
printf '\n[paths-contract] 경로 계약 — get · machine · private-list\n'
_pc_d="$TMP/_pc_"; rm -rf "$_pc_d"; mkdir -p "$_pc_d/home"
_pc_py="$HOOKS/lib/paths.py"
_pc_home="$_pc_d/home"
_pc_c="$_pc_d/paths.json"
cat > "$_pc_c" <<'JSON'
{
  "version": 1,
  "kits": { "repoPath": "jtwjs/claude-harness/kits", "tagPrefix": "kits-v" },
  "local": { "dir": "~/.config/claude-harness", "machine": "machine.json",
             "privatePatterns": "company-patterns", "legacyDir": "~/.config/claude-dotfiles" },
  "machineDefaults": { "syncCheckout": "dflt-sync", "vault": "" }
}
JSON
_pc_run() { # $1 경우 · 나머지 = paths.py 인자 → 종료 코드. stdout · stderr 는 $_pc_d/<경우>.out · .err
  local k="$1"; shift
  env HOME="$_pc_home" CLAUDE_HARNESS_PATHS="$_pc_c" python3 "$_pc_py" "$@" >"$_pc_d/$k.out" 2>"$_pc_d/$k.err"; echo $?
}
_pc_out() { cat "$_pc_d/$1.out"; }
_pc_mach() { mkdir -p "$_pc_home/.config/claude-harness" && printf '%s\n' "$1" > "$_pc_home/.config/claude-harness/machine.json"; }

# ── 본 동작 ──
c=$(_pc_run get 'get' 'kits.repoPath')
[ "$c" = 0 ] && [ "$(_pc_out get)" = "jtwjs/claude-harness/kits" ] \
  && ok "paths-get-kits-repopath — 계약 키를 물으면 그 값(AC-1)" \
  || bad "paths-get-kits-repopath" "exit=$c out=[$(_pc_out get)]"

_pc_r1=$(env -u CLAUDE_HARNESS_PATHS python3 "$_pc_py" get kits.repoPath 2>/dev/null); _pc_c1=$?
_pc_r2=$(env -u CLAUDE_HARNESS_PATHS python3 "$_pc_py" get local.dir 2>/dev/null); _pc_c2=$?
_pc_r3=$(env -u CLAUDE_HARNESS_PATHS python3 "$_pc_py" get kits.tagPrefix 2>/dev/null); _pc_c3=$?
[ "$_pc_c1" = 0 ] && [ "$_pc_r1" = "jtwjs/claude-harness/kits" ] && [ "$_pc_c3" = 0 ] && [ "$_pc_r3" = "kits-v" ] \
  && [ "$_pc_c2" = 0 ] && [ "$_pc_r2" = "~/.config/claude-harness" ] \
  && ok "paths-get-real-contract — 플러그인 계약 파일: kit 주소는 이 레포 kits/ · 태그 접두 kits-v, 레포 밖 폴더는 ~/.config/claude-harness" \
  || bad "paths-get-real-contract" "kits=$_pc_c1[$_pc_r1] prefix=$_pc_c3[$_pc_r3] local=$_pc_c2[$_pc_r2]"

# ── 비정상 입력 ──
c=$(_pc_run nokey 'get' 'kits.nope')
[ "$c" = 1 ] && [ ! -s "$_pc_d/nokey.out" ] \
  && ok "paths-get-unknown-key-exit1 — 없는 키는 종료 1 · 출력 없음(AC-1)" \
  || bad "paths-get-unknown-key-exit1" "exit=$c out=[$(_pc_out nokey)]"

printf '{broken' > "$_pc_d/broken.json"
c=$(env HOME="$_pc_home" CLAUDE_HARNESS_PATHS="$_pc_d/broken.json" python3 "$_pc_py" get kits.repoPath >/dev/null 2>&1; echo $?)
_pc_g=$(_pc_run good 'get' 'kits.tagPrefix')   # 같은 파일이 성한 계약에서는 0 — 파일이 없어 나는 종료 2와 가른다
[ "$c" = 2 ] && [ "$_pc_g" = 0 ] \
  && ok "paths-contract-broken-exit2 — 계약 파일이 JSON이 아니면 종료 2" \
  || bad "paths-contract-broken-exit2" "exit=$c good=$_pc_g"

# ── 빈 값 · 경계 ──
rm -rf "$_pc_home/.config"
c=$(_pc_run mnone 'machine' 'syncCheckout')
[ "$c" = 0 ] && [ "$(_pc_out mnone)" = "dflt-sync" ] \
  && ok "paths-machine-missing-default — machine.json 이 없으면 계약의 기본값 · 종료 0(AC-2)" \
  || bad "paths-machine-missing-default" "exit=$c out=[$(_pc_out mnone)]"

_pc_mach '{"version": 1, "vault": "~/v"}'
c=$(_pc_run mkey 'machine' 'syncCheckout')
[ "$c" = 0 ] && [ "$(_pc_out mkey)" = "dflt-sync" ] \
  && ok "paths-machine-key-missing-default — machine.json 에 키가 없으면 기본값" \
  || bad "paths-machine-key-missing-default" "exit=$c out=[$(_pc_out mkey)]"

# ── 실패 경로 ──
c=$(_pc_run munk 'machine' 'nope')
[ "$c" = 1 ] && [ ! -s "$_pc_d/munk.out" ] \
  && ok "paths-machine-unknown-key-exit1 — 기본값에도 없는 키는 종료 1" \
  || bad "paths-machine-unknown-key-exit1" "exit=$c out=[$(_pc_out munk)]"

rm -rf "$_pc_home/.config"
c=$(_pc_run pnone 'private-list')
[ "$c" = 0 ] && [ ! -s "$_pc_d/pnone.out" ] && [ ! -s "$_pc_d/pnone.err" ] \
  && ok "paths-private-list-none — 새 자리 · 옛 자리 둘 다 없으면 출력 없이 종료 0" \
  || bad "paths-private-list-none" "exit=$c out=[$(_pc_out pnone)] err=[$(cat "$_pc_d/pnone.err")]"

# 계약을 못 읽으면 private-list 도 종료 2 — 종료 0 이면 훅이 「목록 없음」과 가르지 못한다. 값의 타입이 틀린 계약도 같다(트레이스백 없이)(PR-1 리뷰 🟡)
printf '{"version": 1, "local": {"dir": 1, "privatePatterns": "company-patterns"}}\n' > "$_pc_d/badtype.json"
# 읽혔지만 목록 자리를 풀 키가 없는 계약도 같다 — 빠진 키가 「목록 없음」(종료 0)으로 풀리면 검사가 조용히 꺼진다(PR-1 리뷰 2회차 🟡)
printf '{"version": 1}\n' > "$_pc_d/nolocal.json"
printf '{"version": 1, "local": {"dir": "~/.config/claude-harness"}}\n' > "$_pc_d/nopp.json"
printf '{"version": 1, "local": {"dir": "~/.config/claude-harness", "privatePatterns": ""}}\n' > "$_pc_d/emptypp.json"
printf '{"version": 1, "local": {"privatePatterns": "company-patterns"}}\n' > "$_pc_d/nodir.json"
_pc_bad=""
for _pc_f in broken badtype nolocal nopp emptypp nodir; do
  env HOME="$_pc_home" CLAUDE_HARNESS_PATHS="$_pc_d/$_pc_f.json" python3 "$_pc_py" private-list >"$_pc_d/pl-$_pc_f.out" 2>"$_pc_d/pl-$_pc_f.err"
  _pc_rc=$?
  [ "$_pc_rc" = 2 ] && [ ! -s "$_pc_d/pl-$_pc_f.out" ] && ! grep -q 'Traceback' "$_pc_d/pl-$_pc_f.err" && grep -qF '계약' "$_pc_d/pl-$_pc_f.err" \
    || _pc_bad="$_pc_bad $_pc_f:exit=$_pc_rc:$(tail -1 "$_pc_d/pl-$_pc_f.err")"
done
c=$(_pc_run pgood 'private-list')
[ -z "$_pc_bad" ] && [ "$c" = 0 ] \
  && ok "paths-private-list-unreadable-exit2 — 계약이 JSON 이 아니거나 값 타입이 틀리거나 목록 자리 키(local · dir · privatePatterns)가 없거나 비면 종료 2 · 출력 없음 · 계약을 못 읽었다는 한 줄" \
  || bad "paths-private-list-unreadable-exit2" "[$_pc_bad ] good=$c"

# ── 상태 전이 ──
_pc_mach '{"version": 1, "syncCheckout": "~/sync-clone"}'
c=$(_pc_run mval 'machine' 'syncCheckout')
[ "$c" = 0 ] && [ "$(_pc_out mval)" = "$_pc_home/sync-clone" ] \
  && ok "paths-machine-file-value-tilde — machine.json 값이 기본값보다 앞서고 ~ 는 홈으로 편다" \
  || bad "paths-machine-file-value-tilde" "exit=$c out=[$(_pc_out mval)]"

rm -rf "$_pc_home/.config"
mkdir -p "$_pc_home/.config/claude-dotfiles" && printf 'zorblat\n' > "$_pc_home/.config/claude-dotfiles/company-patterns"
c=$(_pc_run plegacy 'private-list')
[ "$c" = 0 ] && [ "$(_pc_out plegacy)" = "$_pc_home/.config/claude-dotfiles/company-patterns" ] \
  && grep -qF '~/.config/claude-harness/company-patterns' "$_pc_d/plegacy.err" \
  && ! grep -qF "$_pc_home" "$_pc_d/plegacy.err" \
  && ok "paths-private-list-legacy-notice — 옛 자리에만 있으면 옛 경로 + 새 자리로 옮기라는 안내(홈은 ~ 꼴)" \
  || bad "paths-private-list-legacy-notice" "exit=$c out=[$(_pc_out plegacy)] err=[$(cat "$_pc_d/plegacy.err")]"

mkdir -p "$_pc_home/.config/claude-harness" && printf 'zorblat\n' > "$_pc_home/.config/claude-harness/company-patterns"
c=$(_pc_run pnew 'private-list')
[ "$c" = 0 ] && [ "$(_pc_out pnew)" = "$_pc_home/.config/claude-harness/company-patterns" ] && [ ! -s "$_pc_d/pnew.err" ] \
  && ok "paths-private-list-new-wins — 둘 다 있으면 새 자리 · 안내 없음" \
  || bad "paths-private-list-new-wins" "exit=$c out=[$(_pc_out pnew)] err=[$(cat "$_pc_d/pnew.err")]"
rm -rf "$_pc_home/.config"
