# project-new kit 고르기(ADR-071 결정 3 · 4) — skills/project-new/scripts/kit_source.py. test.sh 가 source 한다.
# 네트워크를 쓰지 않는다: PATH 앞에 가짜 gh 를 두고, 계약 파일은 $TMP 안 가짜(CLAUDE_HARNESS_PATHS)다.
printf '\n[kit-source] project-new kit 고르기 — list · tags · ref\n'
_ks_d="$TMP/_ks_"; rm -rf "$_ks_d"; mkdir -p "$_ks_d/bin"
_ks_py="$PLUGIN/skills/project-new/scripts/kit_source.py"
# 가짜 gh: 받은 인자를 calls 에 한 줄로 적고, 경로에 /contents 가 있으면 contents.json, /tags 면 tags.txt 를 낸다
cat > "$_ks_d/bin/gh" <<'SH'
#!/usr/bin/env bash
printf '%s\n' "$*" >> "$KS_DIR/calls"
[ -f "$KS_DIR/fail" ] && { echo "HTTP 404: Not Found" >&2; exit 1; }
case "$*" in
  */contents*) cat "$KS_DIR/contents.json" ;;
  */tags*) cat "$KS_DIR/tags.txt" ;;
  *) exit 9 ;;
esac
SH
chmod +x "$_ks_d/bin/gh"
printf '[{"name":"nextjs","type":"dir"},{"name":".github","type":"dir"},{"name":"README.md","type":"file"},{"name":"fullstack","type":"dir"}]' > "$_ks_d/contents.json"
printf 'v0.6.0\nv0.10.0\nkits-v0.7.0\nv1.2\nv0.5.0\n' > "$_ks_d/tags.txt"
_ks_contract() { # $1 repoPath $2 tagPrefix → 가짜 계약 파일
  printf '{"version":1,"kits":{"repoPath":"%s","tagPrefix":"%s"},"local":{"dir":"~/.config/claude-harness","machine":"machine.json","privatePatterns":"company-patterns","legacyDir":"~/.config/claude-dotfiles"},"machineDefaults":{"syncCheckout":"","vault":""}}' "$1" "$2" > "$_ks_d/paths.json"
}
_ks_run() { # $1 경우 · 나머지 = kit_source.py 인자 → 종료 코드. stdout · stderr 는 $_ks_d/<경우>.out · .err
  local k="$1"; shift
  rm -f "$_ks_d/calls"
  env PATH="$_ks_d/bin:$PATH" KS_DIR="$_ks_d" CLAUDE_HARNESS_PATHS="$_ks_d/paths.json" HOME="$_ks_d" \
    python3 "$_ks_py" "$@" >"$_ks_d/$k.out" 2>"$_ks_d/$k.err"; echo $?
}
_ks_out() { cat "$_ks_d/$1.out"; }
_ks_lines() { tr '\n' ' ' < "$_ks_d/$1.out"; }

# ── 본 동작 (지금 계약 꼴: stack-kits, 접두 v) ──
_ks_contract "jtwjs/stack-kits" "v"
c=$(_ks_run list list)
[ "$c" = 0 ] && [ "$(_ks_lines list)" = "nextjs fullstack " ] \
  && ok "kit-source-list-dirs — 폴더만 · 점으로 시작하는 폴더 빼고 받은 순서대로" \
  || bad "kit-source-list-dirs" "exit=$c out=[$(_ks_lines list)]"

c=$(_ks_run tags tags)
[ "$c" = 0 ] && [ "$(_ks_lines tags)" = "v0.10.0 v0.6.0 v0.5.0 " ] \
  && ok "kit-source-tags-prefix-desc — 접두 + X.Y.Z 꼴만, 버전 내림차순(숫자 비교)" \
  || bad "kit-source-tags-prefix-desc" "exit=$c out=[$(_ks_lines tags)]"

c=$(_ks_run ref ref nextjs v0.6.0)
[ "$c" = 0 ] && [ "$(_ks_out ref)" = "jtwjs/stack-kits/nextjs#v0.6.0" ] && [ ! -s "$_ks_d/calls" ] \
  && ok "kit-source-ref — <kits.repoPath>/<kit>#<태그>, 네트워크를 부르지 않는다" \
  || bad "kit-source-ref" "exit=$c out=[$(_ks_out ref)] calls=[$(cat "$_ks_d/calls" 2>/dev/null)]"

# ── 빈 값 · 경계 ──
_ks_contract "jtwjs/stack-kits" "nokit-v"
c=$(_ks_run tnone tags)
[ "$c" = 1 ] && [ ! -s "$_ks_d/tnone.out" ] && grep -qF 'nokit-v' "$_ks_d/tnone.err" \
  && ok "kit-source-tags-none-exit1 — 접두에 맞는 태그가 없으면 종료 1 · 접두를 알린다" \
  || bad "kit-source-tags-none-exit1" "exit=$c out=[$(_ks_lines tnone)] err=[$(cat "$_ks_d/tnone.err")]"

_ks_contract "jtwjs/stack-kits" "v"
c=$(_ks_run lroot list)
grep -qE '(^| )repos/jtwjs/stack-kits/contents( |$)' "$_ks_d/calls" 2>/dev/null; _ks_hit=$?
[ "$c" = 0 ] && [ "$_ks_hit" = 0 ] \
  && ok "kit-source-list-root-dir — 계약 kit 주소에 폴더가 없으면 레포 최상위 contents 를 읽는다" \
  || bad "kit-source-list-root-dir" "exit=$c calls=[$(cat "$_ks_d/calls" 2>/dev/null)]"

# ── 비정상 입력 ──
c=$(_ks_run rbad ref '../etc' v0.6.0)
_ks_g=$(_ks_run rgood ref nextjs v0.6.0)   # 같은 꼴의 바른 kit 이름은 0 — 파일이 없어 나는 종료 2와 가른다
[ "$c" = 2 ] && [ ! -s "$_ks_d/rbad.out" ] && [ "$_ks_g" = 0 ] \
  && ok "kit-source-ref-bad-kit-exit2 — kit 이름 꼴이 틀리면 종료 2" \
  || bad "kit-source-ref-bad-kit-exit2" "exit=$c out=[$(_ks_out rbad)] good=$_ks_g"

c=$(_ks_run rforeign ref nextjs main)
[ "$c" = 1 ] && [ ! -s "$_ks_d/rforeign.out" ] \
  && ok "kit-source-ref-foreign-tag-exit1 — 접두로 시작하지 않는 ref(브랜치 이름)는 종료 1" \
  || bad "kit-source-ref-foreign-tag-exit1" "exit=$c out=[$(_ks_out rforeign)]"

# 접두 뒤가 X.Y.Z 가 아니면 태그가 아니다 — tags 가 내는 꼴만 받는다(PR-1 리뷰 🟢: 접두만 보면 vnext · v1.2 · v0.6.0#x 가 통과했다)
_ks_bad=""
for _ks_t in vnext v1.2 'v0.6.0#x'; do
  [ "$(_ks_run rsem ref nextjs "$_ks_t")" = 1 ] && [ ! -s "$_ks_d/rsem.out" ] || _ks_bad="$_ks_bad $_ks_t"
done
[ -z "$_ks_bad" ] && [ "$_ks_g" = 0 ] \
  && ok "kit-source-ref-non-semver-exit1 — 접두 + X.Y.Z 가 아닌 ref 는 종료 1(바른 v0.6.0 은 0)" \
  || bad "kit-source-ref-non-semver-exit1" "통과해 버린 ref:[$_ks_bad] good=$_ks_g"

# ── 실패 경로 ──
touch "$_ks_d/fail"
c=$(_ks_run gfail list)
rm -f "$_ks_d/fail"
[ "$c" = 1 ] && [ ! -s "$_ks_d/gfail.out" ] && grep -qF '404' "$_ks_d/gfail.err" \
  && ok "kit-source-gh-fail-exit1 — gh 가 실패하면 그 끝 줄을 붙여 종료 1" \
  || bad "kit-source-gh-fail-exit1" "exit=$c out=[$(_ks_lines gfail)] err=[$(cat "$_ks_d/gfail.err")]"

# ── 상태 전이 (kits PR 뒤 꼴: 레포 안 폴더 kits, 접두 kits-v) ──
_ks_contract "jtwjs/claude-harness/kits" "kits-v"
c=$(_ks_run lsub list)
grep -qE '(^| )repos/jtwjs/claude-harness/contents/kits( |$)' "$_ks_d/calls" 2>/dev/null; _ks_hit=$?
c2=$(_ks_run tsub tags)
c3=$(_ks_run rsub ref fullstack kits-v0.7.0)
[ "$c" = 0 ] && [ "$_ks_hit" = 0 ] && [ "$c2" = 0 ] && [ "$(_ks_lines tsub)" = "kits-v0.7.0 " ] \
  && [ "$c3" = 0 ] && [ "$(_ks_out rsub)" = "jtwjs/claude-harness/kits/fullstack#kits-v0.7.0" ] \
  && ok "kit-source-list-subdir — 계약 kit 주소에 폴더가 붙으면 그 폴더 · 그 접두로 읽는다(AC-4 꼴)" \
  || bad "kit-source-list-subdir" "list=$c calls=[$(cat "$_ks_d/calls" 2>/dev/null)] tags=$c2[$(_ks_lines tsub)] ref=$c3[$(_ks_out rsub)]"
