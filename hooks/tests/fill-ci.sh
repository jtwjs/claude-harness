# harness-init CI 플레이스홀더는 plugins/claude-harness/skills/harness-init/scripts/fill_ci.py 가 채운다(REVIEW §2-3). test.sh 가 source 한다.
# $TMP 안에 <레포>/.claude/harness.json · <레포>/.github/workflows/ci.yml(템플릿 사본)을 만들고 스크립트를 돌린다. 레포 파일은 건드리지 않는다.
printf '\n[fill-ci] verify 플레이스홀더 채움 · 빈 단계 삭제 · 남은 것 있으면 exit 1\n'
_fc_root="$(cd "$HOOKS/.." && pwd)"
_fc_py="$_fc_root/skills/harness-init/scripts/fill_ci.py"
_fc_tpl="$_fc_root/templates/.github/workflows/ci.yml"
_fc_skill="$_fc_root/skills/harness-init/SKILL.md"
_fc_mk() { # $1=레포 폴더  $2=harness.json 내용
  mkdir -p "$1/.claude" "$1/.github/workflows" && printf '%s' "$2" > "$1/.claude/harness.json" && cp "$_fc_tpl" "$1/.github/workflows/ci.yml"
}
_fc_run() { python3 "$_fc_py" "$1/.claude/harness.json" "$1/.github/workflows/ci.yml" >"$TMP/fc.out" 2>"$TMP/fc.err"; }

# ② 다 채움 — verify 5개를 채우고, 다시 돌려도 그대로
_fc_d="$TMP/fc-full"
_fc_mk "$_fc_d" '{"git":{"baseBranch":"develop"},"verify":{"format":"pnpm exec prettier --check .","lint":"pnpm lint","typecheck":"pnpm exec tsc --noEmit","test":"pnpm test","build":"pnpm build"},"ci":{"test":""}}'
_fc_run "$_fc_d"; _fc_code=$?
_fc_y="$_fc_d/.github/workflows/ci.yml"
grep -qxF '        run: pnpm exec prettier --check .' "$_fc_y" && grep -qxF '        run: pnpm lint' "$_fc_y" \
  && grep -qxF '        run: pnpm exec tsc --noEmit' "$_fc_y" && grep -qxF '        run: pnpm test' "$_fc_y" && grep -qxF '        run: pnpm build' "$_fc_y" \
  && ok "{{VERIFY_*}} 5개 ← verify.format · lint · typecheck · test · build" || bad "VERIFY 채움" "$(grep -n 'run:' "$_fc_y")"
grep -qF '${{ github.workflow }}' "$_fc_y" && ok "GitHub 식 \${{ … }} 는 건드리지 않음" || bad "GitHub 식" "concurrency 줄이 바뀜"
cp "$_fc_y" "$TMP/fc-full.before"
_fc_run "$_fc_d"; _fc_code=$?
[ "$_fc_code" = "0" ] && cmp -s "$_fc_y" "$TMP/fc-full.before" && ok "채운 파일에 다시 돌리면 exit 0 · 그대로" || bad "다시 돌림" "exit=$_fc_code"

# ③ 빈 단계는 스텝째 삭제 · test 는 지우지 않고 ci.test=deferred 면 echo 줄
_fc_d="$TMP/fc-sparse"
_fc_mk "$_fc_d" '{"git":{"baseBranch":"main"},"verify":{"format":"","lint":"echo lint: ok","test":""},"ci":{"test":"deferred"}}'
_fc_run "$_fc_d"; _fc_code=$?
_fc_y="$_fc_d/.github/workflows/ci.yml"
! grep -qE -- '- name: (format|typecheck|build)$' "$_fc_y" && grep -qE -- '- name: lint$' "$_fc_y" \
  && ok "verify 빈 값(format · typecheck · build) → 그 - name: 스텝 통째로 삭제" || bad "스텝 삭제" "$(grep -n -- '- name:' "$_fc_y")"
grep -qE -- '- name: test$' "$_fc_y" && grep -qxF '        run: echo "test deferred — .claude/harness.json ci.test 참고"' "$_fc_y" \
  && ok "verify.test 빈 값 + ci.test=deferred → test 스텝 유지 · echo 줄" || bad "deferred" "$(grep -n -A1 -- '- name: test' "$_fc_y")"

# ④ 빈 값이면 exit 1 — verify.test 가 비었는데 ci.test 가 deferred 가 아니면 {{VERIFY_TEST}} 를 남긴다
_fc_d="$TMP/fc-notest"
_fc_mk "$_fc_d" '{"git":{"baseBranch":"main"},"verify":{"lint":"npm run lint","test":""},"ci":{"test":""}}'
_fc_run "$_fc_d"; _fc_code=$?
_fc_y="$_fc_d/.github/workflows/ci.yml"
[ "$_fc_code" = "1" ] && grep -qF '{{VERIFY_TEST}}' "$_fc_y" && grep -qF '{{VERIFY_TEST}}' "$TMP/fc.err" \
  && ok "verify.test 빈 값 · deferred 아님 → exit 1 · {{VERIFY_TEST}} 남김 · stderr 에 이름" || bad "빈 test" "exit=$_fc_code err=[$(cat "$TMP/fc.err")]"

# ⑦ verify 가 앱별이면 VERIFY_* 를 건드리지 않는다(빈 값으로 보고 스텝을 지우면 안 된다) — jobs 를 앱별 형태로 바꾼 뒤 다시 돌린다
_fc_d="$TMP/fc-apps"
_fc_mk "$_fc_d" '{"git":{"baseBranch":"main"},"verify":{"apps/api":{"test":"./gradlew test"},"apps/web":{"lint":"pnpm lint","test":"pnpm test"}}}'
_fc_run "$_fc_d"; _fc_code=$?
_fc_y="$_fc_d/.github/workflows/ci.yml"
[ "$_fc_code" = "1" ] && grep -qF '{{VERIFY_FORMAT}}' "$_fc_y" && grep -qF '{{VERIFY_TEST}}' "$_fc_y" && grep -qE -- '- name: format$' "$_fc_y" \
  && grep -qF '앱별' "$TMP/fc.err" && ok "앱별 verify → VERIFY_* 그대로 · exit 1 · stderr 에 앱별" || bad "앱별" "exit=$_fc_code err=[$(cat "$TMP/fc.err")]"

# ⑨ harness-init 은 표 대신 스크립트를 부른다
grep -qF 'python3 "$(claude-harness root)/skills/harness-init/scripts/fill_ci.py"' "$_fc_skill" \
  && ok "harness-init 이 fill_ci.py 를 부른다" || bad "harness-init 에 fill_ci.py 호출 없음" "$_fc_skill"
