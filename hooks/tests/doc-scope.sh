# doc_scope.py — 쌓인 양 장치가 켜진 날 첫 세션에 doctor §9 가 볼 자동 범위(ADR-021 Q4 B). 훅 출력만 본다(ADR-030). test.sh 가 source 한다.
# 범위: CLAUDE.md + paths 없는 rules + 마지막 CLAUDE.md · rules 커밋 뒤 바뀐 파일에 paths 가 걸리는 rules.
# glob 은 Claude Code paths 꼴로 읽는다: `**/` 는 0개 이상 폴더, `*` · `?` 는 / 안에서만.
printf '\n[doc-scope] doctor §9 자동 범위 — 훅이 고르는 rules 목록\n'
_ds_d=$(mktemp -d "$TMP/_ds_XXXX")   # 새 이름으로 만든다 — 지우는 명령 없이(TMP 는 test.sh 가 끝에 정리한다)
_ds_git() { git -C "$_ds_r" -c user.email=t@t -c user.name=t "$@"; }
_ds_new() { # $1 이름 → 임시 레포 하나, CLAUDE.md · rules 커밋까지
  _ds_r="$_ds_d/$1"; mkdir -p "$_ds_r/.claude/rules/sub"
  git -C "$_ds_r" init -q
  printf '# c\n' > "$_ds_r/CLAUDE.md"
  printf '# 늘 뜬다\n' > "$_ds_r/.claude/rules/always.md"
  printf -- '---\npaths: ["**/*.ts"]\n---\n# ts\n' > "$_ds_r/.claude/rules/ts.md"
  printf -- '---\npaths: ["src/*.css"]\n---\n# css\n' > "$_ds_r/.claude/rules/css.md"
  printf -- '---\npaths:\n  - "docs/**"\n---\n# 목록 꼴\n' > "$_ds_r/.claude/rules/sub/docs.md"
  printf -- '---\npaths: ["src/**/*.{js,jsx}"]\n---\n# 모르는 꼴\n' > "$_ds_r/.claude/rules/brace.md"
  _ds_git add -A && _ds_git commit -qm "docs: 문서"
}

# 6. 훅 — 축 3(문서 크기)이 켜진 날 첫 세션: §9 와 고른 목록을 지시
_ds_new hook
printf '{}' > "$_ds_r/.claude/harness.json"
python3 -c "print('x\n'*100, end='')" > "$_ds_r/CLAUDE.md"; _ds_git add -A && _ds_git commit -qm "docs: 큼"
printf 'x' > "$_ds_r/a.ts"; _ds_git add -A && _ds_git commit -qm "feat: ts"
_ds_hook() { (cd "$_ds_r" && printf '{}' | env CLAUDE_SKILL_HINTS_DIR="$_ds_d/hints" CLAUDE_HARNESS_HOOK_LOG="$_ds_d/log.tsv" bash "$HOOKS/cadence-reminder.sh" 2>&1); }
_ds_out=$(_ds_hook)
printf '%s' "$_ds_out" | grep -q '오늘 이 레포 첫 세션' && printf '%s' "$_ds_out" | grep -qF '§9' && printf '%s' "$_ds_out" | grep -qF '.claude/rules/ts.md' \
  && ok "축 3 첫 세션 — §9 를 고른 목록에 먼저 돌리라고 한다" || bad "축 3 첫 세션" "[$_ds_out]"
