# 스킬 안 원칙 경로는 ${CLAUDE_PLUGIN_ROOT}/docs/principles/ 형태만 — 상대 경로는 다른 레포 세션에서 그 레포 기준으로 풀려
# 첫 Read 가 실패한다(ADR-016 「결과」 실측 2/2). 문구가 아니라 다른 레포에서의 실행 동작이라 남긴다(ADR-028 결정 7, #155 리뷰). test.sh 가 source 한다.
printf '\n[plugin-paths] skills/ 의 원칙 경로는 플러그인 절대 경로\n'
_pp_root="$(cd "$HOOKS/.." && pwd)"
_pp_rel=$(grep -rnIF 'docs/principles/' "$_pp_root/skills" 2>/dev/null \
  | sed 's#\${CLAUDE_PLUGIN_ROOT}/docs/principles/##g' | grep -F 'docs/principles/' || true)
[ -z "$_pp_rel" ] && ok "skills/ 의 원칙 경로는 모두 \${CLAUDE_PLUGIN_ROOT}/docs/principles/" \
  || bad "상대 원칙 경로 남음" "$(echo "$_pp_rel" | head -3)"
