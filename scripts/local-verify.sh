#!/usr/bin/env bash
# 로컬 검증 체크 — 플러그인 공용 스크립트(plugins/claude-harness/scripts/local_verify.py)를 부르는 껍데기.
# 공용 스크립트가 .claude/harness.json verify 의 test(브랜치 시작점이 있으면 $step.test)를 돌리고,
# 통과했을 때만 머리 커밋에 GitHub 커밋 상태 local-test 를 올린다.
#
# 왜 껍데기인가 (ADR-034 결정 1 · ADR-039 결정 5):
#   같은 일을 하는 스크립트가 둘이면 한쪽이 낡는다. 명령 글자 `bash scripts/local-verify.sh` 는 그대로 두고 일은 공용 스크립트가 한다.
#
# 쓰는 법: bash scripts/local-verify.sh   (인자 없음. PR 브랜치를 push한 뒤 돌린다. git fetch 는 하지 않는다)
# 종료 코드: 0 체크를 올렸다 · 1 체크를 올리지 않았다. 3(PR CI가 있어 건너뜀)은 이 레포에 PR CI가 없어 나지 않는다
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

exec python3 plugins/claude-harness/scripts/local_verify.py
