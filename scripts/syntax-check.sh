#!/usr/bin/env bash
# 문법 검사 — 레포가 추적하는 셸 · 파이썬 · JSON 파일이 읽히는지만 본다. 동작은 보지 않는다.
#
# 왜 (ADR-072 결정 3):
#   이 레포는 훅 · 규칙 재설계 전까지 테스트를 두지 않는다. 그동안 단계 판정 · 로컬 검증 · 릴리스는
#   「파일이 아예 안 읽히는」 고장만 이 검사로 막는다. kits/ 안은 kit CI(kits.yml)가 따로 본다.
#
# 대상: git ls-files 추적 파일 중 kits/ 밖의 *.sh(bash -n) · *.py(ast.parse, .pyc 안 만듦) · *.json(json.load)
# 쓰는 법: bash scripts/syntax-check.sh   (인자 없음)
# 종료 코드: 0 전부 읽힘 · 1 하나라도 실패(실패한 파일마다 「✗ 경로」와 오류 첫 줄)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

total=0
failed=0
# 비ASCII · 공백 경로도 맞게 -z 로 받아 NUL 로 나눈다(.claude/rules/non-obvious-patterns.md)
while IFS= read -r -d '' f; do
  if [[ "$f" == kits/* ]]; then continue; fi
  if [[ "$f" == *.sh ]]; then
    cmd=(bash -n "$f")
  elif [[ "$f" == *.py ]]; then
    cmd=(python3 -c 'import ast,sys; ast.parse(open(sys.argv[1],encoding="utf-8").read(), sys.argv[1])' "$f")
  elif [[ "$f" == *.json ]]; then
    cmd=(python3 -c 'import json,sys; json.load(open(sys.argv[1],encoding="utf-8"))' "$f")
  else
    continue
  fi
  [ -f "$f" ] || continue   # 추적 중이지만 작업 폴더에서 지운 파일은 건너뛴다
  total=$((total + 1))
  if ! err="$("${cmd[@]}" 2>&1)"; then
    failed=$((failed + 1))
    printf '✗ %s\n' "$f"
    # 파이썬 오류는 Traceback 머리 대신 마지막 줄(SyntaxError: …)이 뜻을 담는다
    if [[ "$f" == *.sh ]]; then
      first="$(printf '%s\n' "$err" | awk 'NF{print; exit}')"
    else
      first="$(printf '%s\n' "$err" | awk 'NF{l=$0} END{print l}')"
    fi
    printf '  %s\n' "${first:-(오류 출력 없음)}"
  fi
done < <(git -c core.quotePath=false ls-files -z)

printf '문법 검사: 파일 %d개 · 실패 %d\n' "$total" "$failed"
[ "$failed" -eq 0 ]
