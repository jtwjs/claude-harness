# scripts/release.sh 사전 확인 — main 머리에서 로컬 전체 테스트(bash hooks/test.sh)를 돌리고, 실패하면 계정 전환 · push 전에 멈춘다(ADR-034 결정 6). test.sh 가 source 한다.
# 임시 레포(main, 버전 맞춤)에서 /bin/bash 로 돌린다 — macOS 기본 bash 3.2 에서만 나는 파싱 오류를 잡으려고(B1 리뷰 🔴).
# 가짜 gh(원격 main = 머리 커밋, 나머지 호출은 거절) · 가짜 hooks/test.sh(실패) · 가짜 claude(거절). 진짜 gh · CI · 테스트는 부르지 않는다.
printf '\n[release-local-full] release.sh — 로컬 전체 테스트 실패면 계정 전환 · push 전에 멈춤\n'
_rf_d="$TMP/_rf_"; mkdir -p "$_rf_d/bin" "$_rf_d/r/scripts" "$_rf_d/r/hooks" "$_rf_d/r/.claude-plugin" "$_rf_d/r/plugins/claude-harness/.claude-plugin" "$_rf_d/r/plugins/claude-harness/skills/a"
cp "$ROOT/scripts/release.sh" "$_rf_d/r/scripts/"
printf '{"version":"9.9.9"}\n' > "$_rf_d/r/plugins/claude-harness/.claude-plugin/plugin.json"
printf '{"plugins":[{"name":"claude-harness","version":"9.9.9"}]}\n' > "$_rf_d/r/.claude-plugin/marketplace.json"
: > "$_rf_d/r/plugins/claude-harness/skills/a/SKILL.md"
# 가짜 전체 테스트: 불린 것을 남기고 실패한다
cat > "$_rf_d/r/hooks/test.sh" <<FAKE
printf 'called %s\n' "\$*" >> "$_rf_d/test.log"
printf '──────────────\n통과 1 · 실패 1\n'
exit 1
FAKE
(cd "$_rf_d/r" && git init -q -b main && git add -A && git -c user.email=t@t -c user.name=t commit -qm i)
_rf_head="$(git -C "$_rf_d/r" rev-parse HEAD)"
cat > "$_rf_d/bin/gh" <<FAKE
#!/bin/sh
printf '%s\n' "\$*" >> "$_rf_d/gh.log"
case "\$*" in
  *commits/main*) echo "$_rf_head" ;;
  *) exit 1 ;;
esac
FAKE
printf '#!/bin/sh\nexit 1\n' > "$_rf_d/bin/claude"   # 멈추지 않고 넘어가도 실제 설치본을 건드리지 않게
chmod +x "$_rf_d/bin/gh" "$_rf_d/bin/claude"
rm -f "$_rf_d/gh.log" "$_rf_d/test.log"
_rf_c=$(cd "$_rf_d/r" && PATH="$_rf_d/bin:$PATH" /bin/bash scripts/release.sh >"$_rf_d/out" 2>&1; echo $?)

# AC-4 전체 테스트가 실패하면 멈춘다 — 전체 테스트는 인자 없이 불렸고, 계정 전환 · push 단계에 닿지 않는다
[ "$_rf_c" = 1 ] && grep -qx 'called ' "$_rf_d/test.log" 2>/dev/null && grep -q '전체 테스트 실패' "$_rf_d/out" \
  && ! grep -q 'auth switch' "$_rf_d/gh.log" && ! grep -qF '▶ gh 계정' "$_rf_d/out" && ! grep -qF '▶ push' "$_rf_d/out" \
  && ok "release_full_test_fail_stops — 로컬 전체 테스트 실패면 계정 전환 · push 전에 멈춤" \
  || bad "release_full_test_fail_stops" "exit=$_rf_c test=[$(cat "$_rf_d/test.log" 2>/dev/null)] gh=[$(tr '\n' ' ' < "$_rf_d/gh.log")] $(tr '\n' ' ' < "$_rf_d/out")"
