#!/usr/bin/env bash
# 훅 발화 집계 — plugins/claude-harness/hooks/lib/hook-log.sh 가 쌓은 기록을 훅·결과별로 센다(0.27.0).
# 덜어낼지 판단할 근거: 훅이 실제로 막았나 · 경고를 냈나와 그 대기 시간 합(ADR-018). 판단은 사람이 한다 — 이 스크립트는 숫자만 낸다.
# 사용: bash scripts/hook-usage.sh [일수=14]
set -uo pipefail
DAYS="${1:-14}"
# 읽는 파일: 환경변수 CLAUDE_HARNESS_HOOK_LOG 가 있으면 그 파일과 .1(시험용). 없으면 옛 두 파일(~/.claude/harness-hook-log.tsv.1 · .tsv)과
#   달 폴더(~/.claude/harness-hook-log/*.tsv, plugins/claude-harness/hooks/lib/hook-log.sh)를 이름 차례로 — 오래된 것부터
if [ -n "${CLAUDE_HARNESS_HOOK_LOG:-}" ]; then
  FILES=("$CLAUDE_HARNESS_HOOK_LOG.1" "$CLAUDE_HARNESS_HOOK_LOG"); WHERE="$CLAUDE_HARNESS_HOOK_LOG"
else
  FILES=("$HOME/.claude/harness-hook-log.tsv.1" "$HOME/.claude/harness-hook-log.tsv" "$HOME/.claude/harness-hook-log/"*.tsv)
  WHERE="$HOME/.claude/harness-hook-log/"
fi
FOUND=0; for f in "${FILES[@]}"; do [ -f "$f" ] && FOUND=1; done
[ "$FOUND" = 1 ] || { echo "기록 없음: $WHERE (훅이 돌면 달마다 <YYYY-MM>.tsv 로 쌓인다)"; exit 0; }
python3 - "$DAYS" "${FILES[@]}" <<'PY'
import os, sys, datetime, collections
days = int(sys.argv[1])
files = [f for f in sys.argv[2:] if os.path.isfile(f)]
cut = (datetime.datetime.now() - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
n = collections.Counter(); ms = collections.Counter(); timed = collections.Counter(); repos = collections.defaultdict(set); first = None; tests = 0
for line in (l for f in files for l in open(f, encoding="utf-8", errors="replace")):
    f = line.rstrip("\n").split("\t")
    if len(f) < 4 or f[0] < cut:
        continue
    if len(f) > 6 and f[6] == "test":  # 시험으로 돈 줄(lib/hook-log.sh 의 세션 칸)
        tests += 1
        continue
    first = first or f[0]
    n[(f[2], f[3])] += 1; repos[f[2]].add(f[1])
    if len(f) > 4 and f[4].isdigit():
        ms[(f[2], f[3])] += int(f[4]); timed[(f[2], f[3])] += 1  # 옛 줄은 시간 칸이 비어 있다
print(f"최근 {days}일 (첫 기록 {first or '없음'})")
print(f"{'훅':<22}{'결과':<9}{'건수':>6}{'합계 초':>9}{'평균 초':>8}{'잰 줄':>7}  레포")
for (h, o), c in sorted(n.items()):
    t = ms[(h, o)] / 1000
    k = timed[(h, o)]; mean = f"{t / k:.1f}" if k else "-"
    print(f"{h:<22}{o:<9}{c:>6}{t:>9.0f}{mean:>8}{k:>7}  {len(repos[h])}")
print(f"시험으로 돈 줄 {tests}개(위에서 뺌)")
PY
