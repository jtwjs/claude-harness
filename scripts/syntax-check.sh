#!/usr/bin/env bash
# 문법 검사 — 레포가 추적하는 셸 · 파이썬 · JSON 파일이 읽히는지만 본다. 동작은 보지 않는다.
#
# 왜 (ADR-072 결정 3):
#   이 레포는 훅 · 규칙 재설계 전까지 테스트를 두지 않는다. 그동안 단계 판정 · 로컬 검증 · 릴리스는
#   「파일이 아예 안 읽히는」 고장만 이 검사로 막는다. kits/ 안은 kit CI(kits.yml)가 따로 본다.
#
# 대상: git ls-files 추적 파일 중 kits/ 밖의 *.sh(bash -n) · *.py(ast.parse, .pyc 안 만듦) · *.json(json.load)
#       격리 검사: plugins/claude-harness/hooks/ 아래 *.sh(hooks/lib/hook-log.sh 제외)에서 코드를 -c · 표준입력으로 넘기는
#       python3 호출에 -I 가 있는지 본다. 설치본 훅이 작업 폴더의 같은 이름 모듈을 불러오지 않게 하려는 것이다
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

# 격리 검사 — 훅 폴더의 셸 파일에서 -I 없이 코드를 넘기는 python3 호출을 찾는다. 주석 줄은 보지 않는다.
# 못 잡는 꼴: python3 뒤에 다른 선택(-X · -W)이 먼저 오는 호출, 줄을 이어 쓴 호출, 따옴표를 붙여 쓴 -c'…'.
# 본 파일 수를 같이 낸다. 0건과 시작도 못 한 검사가 똑같이 보이지 않게 하려는 것이다
HOOKS_DIR="plugins/claude-harness/hooks"
seen=0
loose=0
while IFS= read -r -d '' f; do
  if [[ "$f" != *.sh || "$f" == "$HOOKS_DIR/lib/hook-log.sh" ]]; then continue; fi
  [ -f "$f" ] || continue
  seen=$((seen + 1))
  hits="$(awk -v file="$f" '
    /^[[:space:]]*#/ { next }
    {
      line = $0
      while (match(line, /python3([[:space:]]|$)/)) {
        rest = substr(line, RSTART + RLENGTH)
        n = split(rest, w, /[[:space:]]+/)
        isolated = 0; passes = 0
        for (i = 1; i <= n; i++) {
          if (w[i] == "") continue
          if (w[i] ~ /^<</) { passes = 1; break }
          if (w[i] == "-") { passes = 1; break }
          if (w[i] ~ /^-[A-Za-z]+$/) {
            if (w[i] ~ /I/) isolated = 1
            if (w[i] ~ /c$/) { passes = 1; break }
            continue
          }
          break
        }
        if (passes && !isolated) printf "✗ %s:%d 격리하지 않은 python3 호출\n", file, NR
        line = rest
      }
    }' "$f")"
  if [ -n "$hits" ]; then
    printf '%s\n' "$hits"
    loose=$((loose + $(printf '%s\n' "$hits" | awk 'END{print NR}')))
  fi
done < <(git -c core.quotePath=false ls-files -z -- "$HOOKS_DIR")
printf '격리 검사: 파일 %d개 · 격리 안 한 호출 %d\n' "$seen" "$loose"

[ "$failed" -eq 0 ] && [ "$loose" -eq 0 ] && [ "$seen" -gt 0 ]
