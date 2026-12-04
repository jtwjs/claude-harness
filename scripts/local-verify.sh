#!/usr/bin/env bash
# 로컬 검증 체크 — 평소 검증(--since 브랜치 시작점)이 통과했을 때만 머리 커밋에 GitHub 커밋 상태 local-test 를 올린다.
#
# 왜 스크립트인가 (ADR-034 결정 1, 2026-12-04):
#   이 레포는 PR · main push CI를 끈다. 머지 확인 훅은 지금 코드 그대로 「체크 전부 통과」를 보므로,
#   평소 검증이 통과한 커밋에만 local-test 체크를 붙인다. 실패 · 변경 남음 · 검증 중 머리 바뀜이면
#   체크를 올리지 않고 끝나, 머지 확인 훅이 확인 창으로 보낸다.
#
# 쓰는 법: scripts/local-verify.sh   (인자 없음. PR 브랜치를 push한 뒤 돌린다. git fetch 는 하지 않는다)
# 종료 코드: 0 체크를 올렸다 · 1 체크를 올리지 않았다(변경 남음 · 시작점 없음 · 검증 실패 · 머리 바뀜 · gh 실패)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

die() { printf '✗ %s\n' "$*" >&2; exit 1; }

OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT

# 2. 커밋 안 된 변경이 있으면 테스트를 돌리지 않는다
[ -z "$(git status --porcelain)" ] || die "커밋 안 된 변경이 있다 — 검증한 내용과 커밋이 달라진다"

# 3. 머리 sha · 브랜치 시작점
HEAD_SHA="$(git rev-parse HEAD)"
BASE="$(git merge-base HEAD origin/main 2>/dev/null)" || die "브랜치 시작점(git merge-base HEAD origin/main)을 못 구했다"
[ -n "$BASE" ] || die "브랜치 시작점(git merge-base HEAD origin/main)을 못 구했다"

# 4. 평소 검증
if ! bash hooks/test.sh --since "$BASE" >"$OUT" 2>&1; then
  tail -n 10 "$OUT"
  die "평소 검증 실패 — 체크를 올리지 않는다"
fi

# 5. 검증 중 머리 커밋이나 트리가 바뀌지 않았는지
[ "$(git rev-parse HEAD)" = "$HEAD_SHA" ] && [ -z "$(git status --porcelain)" ] \
  || die "검증 중 머리 커밋이나 트리가 바뀌었다"

# 6. 커밋 상태 — 설명에는 시작점 7자와 출력 마지막 줄만 넣는다(이름 · 경로 · 출력 원문 금지)
LAST="$(tail -n 1 "$OUT")"
gh api -X POST "repos/{owner}/{repo}/statuses/$HEAD_SHA" \
  -f state=success -f context=local-test \
  -f description="평소 검증 --since ${BASE:0:7} · $LAST" >/dev/null \
  || die "체크를 못 올렸다 — 이 레포에 쓰기 권한이 있는 gh 계정으로 다시"

# 7. PR 본문에 붙일 끝
printf 'PR 본문에 붙일 끝:\n'
tail -n 10 "$OUT"
