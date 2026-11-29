#!/usr/bin/env bash
# eval 대상 임시 사본을 만들고 그 폴더 경로를 출력한다: 플러그인 폴더(plugins/claude-harness/) 내용 + evals/.
# 왜 사본인가: eval 은 case 를 플러그인 폴더 안에서만 읽는데(`--eval-dir` 은 .. 를 거절한다) evals/ 는 설치본에 넣지 않으려고 레포 루트에 있다(ADR-028 O5).
#   레포 루트를 대상으로 주면 플러그인 없이 조용히 돈다(「Plugin under test: none resolved」).
# 사용: bash scripts/eval-variant.sh               # 통째
#       bash scripts/eval-variant.sh <부품 경로>    # 부품 하나를 뺀 변형(ADR-018 A3). 플러그인 폴더 기준, 예: agents/code-reviewer.md
# 레포 파일은 건드리지 않는다. 사본 = git 이 아는 파일(추적 + 무시 안 된 새 파일)에서 evals/results/ 와 뺄 부품을 거른 것.
# 사본은 지우지 않는다(실패한 것도). 실행마다 새 이름이라 겹치지 않는다(evals/README.md 「돌린 뒤 정리」).
# 쓰는 법은 evals/README.md 「eval 대상 사본」 — 출력 경로를 `claude plugin eval <경로>` 의 대상으로 준다.
set -euo pipefail

part="${1:-}"
part="${part%/}"; part="${part#./}"
[ "$#" -eq 0 ] || case "$part" in
  ""|.|/*|..|../*|*/../*|*/..) echo "플러그인 폴더 안 상대 경로만 받는다: $part" >&2; exit 2 ;;
esac

root="$(cd "$(dirname "$0")/.." && pwd)"
plugin="$root/plugins/claude-harness"
# 빼기는 git 이 낸 경로와 글자로 맞춘다. 맞는 파일이 0개면 멈춘다 — 표기만 다른 경로(a//b · 대소문자)가 안 뺀 사본으로 성공하지 않게
if [ -n "$part" ]; then
  hit=""
  while IFS= read -r -d '' f; do
    case "$f" in "$part"|"$part"/*) if [ -e "$plugin/$f" ]; then hit=1; break; fi ;; esac
  done < <(cd "$plugin" && git ls-files -co --exclude-standard -z)
  [ -n "$hit" ] || { echo "뺄 파일이 0개다(없거나 git 표기와 다른 경로): plugins/claude-harness/$part" >&2; exit 2; }
fi

dest="$(mktemp -d "${TMPDIR:-/tmp}/harness-variant.XXXXXX")/claude-harness"
mkdir -p "$dest"

copy() { # $1 기준 폴더 · $2 그 안에서 고를 경로 · $3 뺄 경로(없으면 빈 값) — 상대 경로 그대로 사본에 넣는다
  (
    cd "$1"
    git ls-files -co --exclude-standard -z -- "$2" |
      while IFS= read -r -d '' f; do
        case "$f" in evals/results/*) continue ;; esac
        if [ -n "$3" ]; then case "$f" in "$3"|"$3"/*) continue ;; esac; fi
        if [ -e "$f" ]; then printf '%s\0' "$f"; fi
      done |
      tar --null -T - -cf - | tar -xf - -C "$dest"
  )
}
copy "$plugin" . "$part"
copy "$root" evals ""

printf '%s\n' "$dest"
