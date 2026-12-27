#!/usr/bin/env bash
# 하네스 릴리스 — push → 마켓플레이스 갱신 → 플러그인 갱신 → 실제 반영 확인 → 상시 비용 출력. 끝나면 gh 계정을 되돌린다.
#
# 왜 스크립트인가 (2026-10-11):
#   이 레포는 jtwjs 계정의 공개 레포다. 이 스크립트를 만들 때(2026-10-11)는 private 이어서, 평소 active 계정(회사)으로
#   push 하면 404, 마켓플레이스 갱신은 clone 실패를 경고로만 띄우고 "0.2.2 → 0.2.3 업데이트 성공"으로 보고했다
#   (내용은 그대로, 캐시에 가짜 버전 폴더). 공개가 된 지금도 push 는 jtwjs 계정 쓰기 권한이 있어야 해서 계정 전환은 남긴다.
#   다섯 단계를 매번 손으로 밟다 계정 전환·원복·반영 확인을 빠뜨린 적이 있어 한 줄로 묶었다.
#
# 쓰는 법: scripts/release.sh [--dry-run]
#   RELEASE_GH_USER(기본 jtwjs) · RESTORE_GH_USER(기본: 실행 전 active 계정) · MARKETPLACE(기본 jtwjs-plugins)
set -euo pipefail

DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PLUGIN="claude-harness"
PLUGIN_DIR="plugins/$PLUGIN"   # 설치되는 폴더. marketplace.json source 를 바꾸면 같이 바꾼다(ADR-028 O5)
MARKETPLACE="${MARKETPLACE:-jtwjs-plugins}"
RELEASE_GH_USER="${RELEASE_GH_USER:-jtwjs}"

die() { printf '✗ %s\n' "$*" >&2; exit 1; }
step() { printf '\n▶ %s\n' "$*"; }
run() { if [ "$DRY" = 1 ]; then printf '  (dry-run) %s\n' "$*"; else "$@"; fi; }
# 설치본 Always-on 을 읽어 화면에 낸다 — 읽기 전용, 파일은 고치지 않는다
always_on() {
  step "상시 비용"
  command -v claude >/dev/null 2>&1 || { printf '  claude 없음 — 상시 비용 출력 건너뜀\n'; return 0; }
  local d v tok s a per
  d="$(claude plugin details "$PLUGIN@$MARKETPLACE" 2>&1)" || { printf '  claude plugin details 실패 — 상시 비용 출력 건너뜀\n'; return 0; }
  v="$(printf '%s\n' "$d" | awk -v p="$PLUGIN" '$1==p{print $2; exit}')"
  tok="$(printf '%s\n' "$d" | awk '$1=="Always-on:"{sub(/^~/,"",$2); print $2; exit}')"
  s="$(printf '%s\n' "$d" | awk '$1=="Skills"{gsub(/[()]/,"",$2); print $2; exit}')"
  a="$(printf '%s\n' "$d" | awk '$1=="Agents"{gsub(/[()]/,"",$2); print $2; exit}')"
  [ -n "$tok" ] || { printf '  Always-on 줄을 못 찾음 — 상시 비용 출력 건너뜀\n'; return 0; }
  per="$(awk -v t="${tok//,/}" -v n="$(( ${s:-0} + ${a:-0} ))" 'BEGIN{if(n>0)printf "%.1f",t/n; else printf "?"}')"
  printf '  Always-on ~%s tok · 스킬 %s + 에이전트 %s (설치본 %s)\n' "$tok" "${s:-?}" "${a:-?}" "${v:-?}"
  local idir="$HOME/.claude/plugins/cache/$MARKETPLACE/$PLUGIN/${v:-?}" chars
  [ -d "$idir" ] || idir="$PLUGIN_DIR"   # 설치본 폴더가 없으면 레포의 플러그인 폴더를 잰다
  chars="$(python3 scripts/always-on.py "$idir" 2>/dev/null | awk -F'\t' '$1=="total"{print $2" 자 · "$3}')"
  printf '  모델이 보는 설명 %s (자동 입구 스킬 + 에이전트 description, scripts/always-on.py %s)\n' "${chars:-? (always-on.py 실패)}" "$idir"
  printf '  버전 %s · 스킬 %s + 에이전트 %s · 상시 %s tok · 하나당 %s tok\n' "${v:-?}" "${s:-?}" "${a:-?}" "$tok" "$per"
}

# ── 0. 사전 확인 — 하나라도 어긋나면 아무것도 바꾸기 전에 멈춘다 ─────────────
step "사전 확인"
[ "$(git rev-parse --abbrev-ref HEAD)" = "main" ] || die "main 브랜치가 아니다"
[ -z "$(git status --porcelain)" ] || die "커밋 안 된 변경이 있다"
ver="$(python3 -c 'import json;print(json.load(open("'"$PLUGIN_DIR"'/.claude-plugin/plugin.json"))["version"])')"
mver="$(python3 -c 'import json;d=json.load(open(".claude-plugin/marketplace.json"));print(next(p["version"] for p in d["plugins"] if p["name"]=="'"$PLUGIN"'"))')"
[ "$ver" = "$mver" ] || die "버전 불일치: plugin.json $ver · marketplace.json $mver"
# 깔린 버전과 올릴 버전이 같으면 플러그인 갱신이 아무것도 바꾸지 않는데 마지막 확인은 통과한다. push 전에 멈춘다.
# push 뒤 끊긴 릴리스를 다시 돌릴 때는 깔린 것이 아직 옛 버전이라 걸리지 않는다
installed="$(claude plugin details "$PLUGIN@$MARKETPLACE" 2>/dev/null | awk -v p="$PLUGIN" '$1==p && !v{v=$2} END{print v}' || true)"
[ -n "$installed" ] || die "깔린 플러그인의 버전을 못 읽었다 — claude plugin details $PLUGIN@$MARKETPLACE 를 직접 돌려 까닭을 본다"
[ "$installed" != "$ver" ] || die "깔린 버전이 이미 $ver 다 — 같은 버전으로는 깔린 것이 안 바뀐다. 내용이 다르면 버전을 올린다. 깔린 것 보기: claude plugin details $PLUGIN@$MARKETPLACE"
skills=$(ls -d "$PLUGIN_DIR"/skills/*/ | wc -l | tr -d ' ')
# 문법 검사는 main 머리에서 로컬로 돌린다. 이 레포는 테스트를 두지 않는다(ADR-072 결정 3). PR · main push CI 는 없다.
# 그 전에 로컬 main 이 원격 main 과 같은지 본다 — push 안 된 커밋을 릴리스하지 않게
head_sha="$(git rev-parse HEAD)"
gh_ci() { gh api "$@" 2>/dev/null || die "원격 main 을 못 읽었다 — gh 계정이 이 레포를 못 보면 $RELEASE_GH_USER 로 로그인한 뒤 다시"; }
remote_sha="$(gh_ci "repos/{owner}/{repo}/commits/main" -q .sha)"
[ "$remote_sha" = "$head_sha" ] || die "main 머리 커밋 ${head_sha:0:7} 이 원격 main(${remote_sha:0:7})과 다르다 — push 안 된 커밋이면 PR 로 넣는다"
full_res=""
if [ "$DRY" = 1 ]; then
  printf '  (dry-run) 문법 검사(bash scripts/syntax-check.sh)를 로컬에서 돌린다\n'
  full_res="dry-run 안 돌림"
else
  full_out="$(mktemp)"
  if ! bash scripts/syntax-check.sh >"$full_out" 2>&1; then
    tail -n 20 "$full_out" >&2
    rm -f "$full_out"
    die "문법 검사 실패 — 먼저 고친다"
  fi
  full_res="$(tail -n 1 "$full_out")"
  rm -f "$full_out"
fi
ahead=$(git rev-list --count '@{u}..HEAD' 2>/dev/null || echo '?')
printf '  버전 %s · 스킬 %s개 · push 할 커밋 %s건 · 문법 검사 %s\n' "$ver" "$skills" "$ahead" "$full_res"

# ── 1. 계정 전환 — 어떤 이유로 끝나든 원래 계정으로 되돌린다 ─────────────────
step "gh 계정 → $RELEASE_GH_USER"
prev="$(gh api user -q .login 2>/dev/null || true)"
RESTORE_GH_USER="${RESTORE_GH_USER:-$prev}"
switched=0
restore() { [ "$switched" = 1 ] && [ -n "$RESTORE_GH_USER" ] && [ "$DRY" = 0 ] && gh auth switch -u "$RESTORE_GH_USER" >/dev/null 2>&1 && printf '\n↩ gh 계정 → %s\n' "$RESTORE_GH_USER"; return 0; }
trap restore EXIT
# 이미 릴리스 계정이면 전환을 건너뛴다 — 옛 gh(2.21 등)는 `gh auth switch` 가 없어 여기서 죽었다(2026-11-13)
if [ "$prev" = "$RELEASE_GH_USER" ]; then
  printf '  이미 %s — 전환 생략\n' "$RELEASE_GH_USER"
else
  run gh auth switch -u "$RELEASE_GH_USER" || die "gh auth switch 실패 — gh 가 옛 버전이면 직접 'gh auth login' 으로 $RELEASE_GH_USER 로 로그인한 뒤 다시"
  switched=1
fi
[ "$DRY" = 1 ] || [ "$(gh api user -q .login)" = "$RELEASE_GH_USER" ] || die "계정 전환 실패"

# ── 2~4. push → 마켓플레이스 → 플러그인 ───────────────────────────────────
step "push"
run git push origin main
step "마켓플레이스 갱신"
run claude plugin marketplace update "$MARKETPLACE"
step "플러그인 갱신"
run claude plugin update "$PLUGIN@$MARKETPLACE"

# ── 5. 실제 반영 확인 — "업데이트 성공" 문구를 믿지 않고 버전과 스킬 수를 본다 ──
step "반영 확인"
if [ "$DRY" = 1 ]; then
  printf '  (dry-run) claude plugin details %s@%s → "%s %s" · Skills (%s) 기대\n' "$PLUGIN" "$MARKETPLACE" "$PLUGIN" "$ver" "$skills"
  always_on
  exit 0
fi
details="$(claude plugin details "$PLUGIN@$MARKETPLACE" 2>&1)"
got_ver="$(printf '%s\n' "$details" | awk -v p="$PLUGIN" '$1==p{print $2; exit}')"
got_skills="$(printf '%s\n' "$details" | sed -n 's/.*Skills (\([0-9]*\)).*/\1/p' | head -1)"
[ "$got_ver" = "$ver" ] || die "설치본 버전 $got_ver ≠ $ver — 가짜 갱신일 수 있다. 다음 버전 번호는 $got_ver 와 겹치지 않게"
[ "$got_skills" = "$skills" ] || die "설치본 스킬 ${got_skills}개 ≠ 레포 ${skills}개"
printf '  ✓ 설치본 %s · 스킬 %s개. 새 세션부터 적용된다\n' "$got_ver" "$got_skills"

# ── 6. 상시 비용 — 반영 확인 뒤에 재야 새 버전의 값이다 ─────────────────────
always_on
