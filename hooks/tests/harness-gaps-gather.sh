# harness-gaps gaps.py config · gather — PRD AC1(config)·AC2·AC4(AC3 미위임은 ADR-028 결정 9로 뺐다). test.sh 가 source 한다.
printf '\n[harness-gaps-gather] config · gather\n'
OBS="$HOOKS/../skills/harness-gaps/scripts/gaps.py"
TOG="$TMP/tog"
rm -rf "$TOG"; mkdir -p "$TOG"
export CLAUDE_HARNESS_GAPS_CONFIG="$TOG/harness-gaps.json"
export CLAUDE_HARNESS_GAPS_PROJECTS="$TOG/projects"
export HARNESS_GAPS_NOW="2026-11-23T12:00:00+09:00"

# ── config (AC1 일부) ──
printf '{"ledger": "~/fake-vault/ledger/index.md"}' > "$CLAUDE_HARNESS_GAPS_CONFIG"
out=$(python3 "$OBS" config 2>&1); code=$?
[ "$code" = "0" ] && [ "$out" = "$HOME/fake-vault/ledger/index.md" ] && ok "config: ledger 경로 ~ 펼쳐 한 줄" || bad "config 경로" "exit=$code out=[$out]"
rm -f "$CLAUDE_HARNESS_GAPS_CONFIG"

# ── gather 픽스처: 레포 A(main + worktree) · 레포 B · git 아닌 폴더 · 없는 경로 ──
gq() { git -c user.email=t@t -c user.name=t "$@" >/dev/null 2>&1; }
mkdir -p "$TOG/repoA" "$TOG/repoB" "$TOG/plain"
(cd "$TOG/repoA" && gq init -q && gq commit -q --allow-empty -m init && gq worktree add -q "$TOG/repoA-wt" -b wt)
(cd "$TOG/repoB" && gq init -q && gq commit -q --allow-empty -m init)

# observations — repoA main: 범위 칸 있는 표(전역 후보 창 안 · 창 밖 · 레포 고유), repoA worktree: 전역 후보 한 행, repoB: 범위 칸 없는 옛 표
mkdir -p "$TOG/repoA/.claude" "$TOG/repoA-wt/.claude" "$TOG/repoB/.claude"
cat > "$TOG/repoA/.claude/observations.md" <<'EOF'
## 열린 것
| 패턴 | 종류 | 횟수 | 마지막 | 범위 | 근거 |
|---|---|---|---|---|---|
| 전역창안패턴 | 재지시 | 2 | 2026-11-20 | 전역 후보 | #1 |
| 전역창밖패턴 | 재교정 | 1 | 2026-10-01 | 전역 후보 | #2 |
| 고유패턴 | 재지시 | 3 | 2026-11-21 | 레포 고유 | #3 |

## 닫힌 것
| 패턴 | 횟수 | 판정 | 어디로 |
|---|---|---|---|
| 닫힌패턴 | 3 | 버림 | - |
EOF
cat > "$TOG/repoA-wt/.claude/observations.md" <<'EOF'
## 열린 것
| 패턴 | 종류 | 횟수 | 마지막 | 범위 | 근거 |
|---|---|---|---|---|---|
| 워크트리전역패턴 | 반복 절차 | 1 | 2026-11-22 | 전역 후보 | #9 |
EOF
cat > "$TOG/repoB/.claude/observations.md" <<'EOF'
## 열린 것
| 패턴 | 종류 | 횟수 | 마지막 | 근거 |
|---|---|---|---|---|
| 옛표패턴 | 재지시 | 2 | 2026-11-22 | #4 |
EOF

# phases — 있어도 재료에 안 들어간다(미위임 종류를 뺐다, ADR-028 결정 9)
mkdir -p "$TOG/repoA/phases/ph1"
cat > "$TOG/repoA/phases/ph1/index.json" <<'EOF'
{"phase": "ph1", "steps": [
  {"step": 1, "name": "s-blocked", "status": "blocked", "blocked_reason": "API 키 필요"}
]}
EOF

# 대화 기록
mkdir -p "$CLAUDE_HARNESS_GAPS_PROJECTS/p1" "$CLAUDE_HARNESS_GAPS_PROJECTS/p2"
LONG=$(python3 -c 'print("가"*600)')
python3 - "$TOG" "$LONG" > "$CLAUDE_HARNESS_GAPS_PROJECTS/p1/s1.jsonl" <<'PY'
import json, sys
tog, long = sys.argv[1], sys.argv[2]
def u(cwd, ts, content, **kw):
    d = {"type": "user", "cwd": cwd, "timestamp": ts, "message": {"role": "user", "content": content}}
    d.update(kw); return json.dumps(d, ensure_ascii=False)
def a(cwd, ts, cmd):
    return json.dumps({"type": "assistant", "cwd": cwd, "timestamp": ts,
        "message": {"role": "assistant", "content": [{"type": "tool_use", "name": "Bash", "input": {"command": cmd}}]}})
A, W, B = tog + "/repoA", tog + "/repoA-wt", tog + "/repoB"
lines = [
    u(A, "2026-11-20T01:00:00.000Z", "A메인말"),
    u(W, "2026-11-21T01:00:00.000Z", [{"type": "text", "text": "A워크트리말"}]),
    u(A, "2026-11-21T02:00:00.000Z", [{"type": "tool_result", "content": "툴결과말"}]),
    u(A, "2026-11-21T03:00:00.000Z", "<command-name>/clear</command-name>"),
    u(A, "2026-11-21T04:00:00.000Z", long),
    u(A, "2026-11-01T01:00:00.000Z", "창밖말"),
    a(A, "2026-11-21T05:00:00.000Z", "git status\necho 두번째줄"),
    a(W, "2026-11-21T06:00:00.000Z", "x" * 500),
    u(B, "2026-11-22T01:00:00.000Z", "B말"),
    u(tog + "/plain", "2026-11-22T01:00:00.000Z", "플레인말"),
    u(tog + "/nowhere", "2026-11-22T01:00:00.000Z", "없는경로말"),
    "{broken json line",
    json.dumps({"type": "user", "timestamp": "2026-11-22T01:00:00Z", "message": {"content": "cwd없음"}}),
    json.dumps({"type": "user", "cwd": A, "timestamp": "not-a-date", "message": {"content": "날짜깨짐"}}),
    json.dumps([1, 2, 3]),
]
print("\n".join(lines))
PY
printf 'garbage\n' > "$CLAUDE_HARNESS_GAPS_PROJECTS/p2/s2.jsonl"

G="$TOG/gather.json"
python3 "$OBS" gather --days 7 > "$G" 2>"$TOG/gather.err"; code=$?

tog_py() { # $1=이름  $2=파이썬 단언(변수 d=JSON, R=레포 dict)
  python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
R = {r["name"]: r for r in d["repos"]}
exec(sys.argv[2])
' "$G" "$2" 2>"$TOG/assert.err" && ok "$1" || bad "$1" "$(tail -n1 "$TOG/assert.err")"
}
tog_py "gather: 레포 2개(A main+worktree 합침 · B), git 아닌 폴더 제외 · 이름 순" \
  'assert [r["name"] for r in d["repos"]] == ["repoA", "repoB"], [r["name"] for r in d["repos"]]'
tog_py "gather: tool_result 제외" 'assert "툴결과말" not in json.dumps(d, ensure_ascii=False)'
tog_py "gather: observations 는 전역 후보 · 창 안 행만(AC4, worktree 포함)" \
  's = json.dumps(R["repoA"]["observations"], ensure_ascii=False); assert "전역창안패턴" in s and "워크트리전역패턴" in s and "전역창밖패턴" not in s and "고유패턴" not in s and "닫힌패턴" not in s, s'

# gather 는 아무 파일도 쓰지 않는다
before=$(cd "$TOG" && find . -type f -not -name gather.json -not -name gather.err -not -name assert.err | LC_ALL=C sort | xargs cksum 2>/dev/null | cksum)
python3 "$OBS" gather --days 7 >/dev/null 2>&1
after=$(cd "$TOG" && find . -type f -not -name gather.json -not -name gather.err -not -name assert.err | LC_ALL=C sort | xargs cksum 2>/dev/null | cksum)
[ "$before" = "$after" ] && ok "gather: 픽스처 폴더에 아무 파일도 쓰지 않음" || bad "gather 쓰기" "파일이 바뀜"

unset CLAUDE_HARNESS_GAPS_CONFIG CLAUDE_HARNESS_GAPS_PROJECTS HARNESS_GAPS_NOW
