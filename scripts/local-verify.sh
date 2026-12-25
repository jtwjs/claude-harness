#!/usr/bin/env bash
# 로컬 검증 체크 — 플러그인 공용 스크립트(plugins/claude-harness/scripts/local_verify.py)를 부르는 껍데기.
# 공용 스크립트가 .claude/harness.json verify 의 test(브랜치 시작점이 있으면 $step.test)를 돌리고,
# 통과했을 때만 머리 커밋에 GitHub 커밋 상태 local-test 를 올린다.
# 그 앞에서 추적 중인 phases/ 가 남았는지 본다. 남았으면 공용 스크립트를 부르지 않고 멈춘다(ADR-074 결정 3).
# 이어 장면 · 사본 검사(scripts/hook-scenes.py)를 돌린다. 어긋남이 있으면 공용 스크립트를 부르지 않고 종료 1이다.
# 그다음 상태판이 바뀐 PR에서만 상태판 시험(dotfiles/tests/test_seat.py)을 돌린다. 바뀌었는지 모르면 돌린다. 실패하면 공용 스크립트를 부르지 않고 종료 1이다.
#
# 왜 껍데기인가 (ADR-034 결정 1 · ADR-039 결정 5):
#   같은 일을 하는 스크립트가 둘이면 한쪽이 낡는다. 명령 글자 `bash scripts/local-verify.sh` 는 그대로 두고 일은 공용 스크립트가 한다.
#
# 쓰는 법: bash scripts/local-verify.sh   (인자 없음. PR 브랜치를 push한 뒤 돌린다. git fetch 는 하지 않는다)
# 종료 코드: 0 체크를 올렸다 · 1 체크를 올리지 않았다(phases/ 가 남았을 때 · 상태판 시험이 실패했을 때 포함). 3(PR CI가 있어 건너뜀)은 이 레포에 PR CI가 없어 나지 않는다
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

left="$(git ls-files phases)" || exit 1
if [ -n "$left" ]; then
  echo "phases/가 남았다. 지운 뒤 다시 돌린다(ADR-074)" >&2
  exit 1
fi

python3 scripts/hook-scenes.py

# 0(안 바뀜)은 기준 브랜치와 견준 결과가 같을 때만이다. 기준을 못 찾거나 견주지 못하면 1이다.
seat_unchanged() {
  local name base
  name="$(bash plugins/claude-harness/scripts/base-branch.sh "$ROOT")" || return 1
  [ -n "$name" ] || return 1
  if git rev-parse --verify --quiet "origin/$name^{commit}" >/dev/null; then
    base="origin/$name"
  elif git rev-parse --verify --quiet "$name^{commit}" >/dev/null; then
    base="$name"
  else
    return 1
  fi
  git diff --quiet --no-renames "$base...HEAD" -- dotfiles/herdr/seat dotfiles/tests/test_seat.py scripts/local-verify.sh || return 1
}

if seat_unchanged; then
  echo "상태판이 안 바뀌어 시험을 건너뜀"
else
  # SEAT_UNDER_TEST가 셸에 남아 있으면 레포의 seat.py가 아닌 파일을 시험하고 통과할 수 있다
  env -u SEAT_UNDER_TEST python3 -m unittest discover -s dotfiles/tests -p 'test_seat.py' || exit 1
fi

exec python3 plugins/claude-harness/scripts/local_verify.py
