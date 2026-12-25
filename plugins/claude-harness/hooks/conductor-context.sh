#!/usr/bin/env bash
# conductor-context — SessionStart(시작·재개·압축 뒤). 지휘 자리에서만 지휘 장부의 현황과 대상 레포 현황을 additionalContext 로 넣는다.
#   맨 위는 장부 현황(track_ledger.py state 의 글 그대로, ADR-080). 상태를 가르는 규칙은 그 스크립트에만 있고 훅은 고치거나 다시 판정하지 않는다.
#   state 가 실패하거나 10초를 넘으면 「[지휘 장부] 못 읽음」 한 줄을 내고 나머지 현황은 그대로 낸다.
#   그 아래 대상 레포마다 트랙 한 줄(tracks_status.py --compact) + 열린 지휘 이슈(label conductor, 최대 10).
#   트랙 신호 · 릴리스와 템플릿 꼬리 · 열린 지휘 이슈가 모두 없는 레포는 「[레포] 손댈 것 없음: a · b」 한 줄에 모은다. 조회 실패는 모으지 않는다.
#   레포 템플릿(.claude/harness.json harness.version) ≠ 설치본(CLAUDE_PLUGIN_ROOT plugin.json version)이면 그 레포 줄 끝에 「템플릿 X → 설치본 Y」(#80). 하네스 원본 줄은 빼고(#95).
#   하네스 원본 줄에는 설치본 버전 뒤 원격 main 머지(gh api compare, 5초) 「릴리스 안 된 머지 n건」 · 못 세면 「릴리스 확인 실패」(#80).
#   현황 끝에 안 옮긴 explain 학습용 결과(learn_path.py list 의 .html)가 1개 이상이면 그 수와 목록 명령 한 줄. 스크립트가 없거나 실패하면 그 줄만 뺀다(ADR-033 결정 4).
# 지휘 설정(~/.claude/conductor.json)이 없거나 지휘 자리가 아니면 무출력 exit 0 (ADR-005, 2026-10-31).
# gh 는 레포당 5초 제한, 실패하면 (조회 실패). CLAUDE_CONDUCTOR_GH·CLAUDE_CONDUCTOR_TS·CLAUDE_EXPLAIN_LEARN_SCRIPT 로 gh·tracks_status·learn_path.py 를 바꿔 끼운다(테스트).
# 전체 마감 CLAUDE_CONDUCTOR_DEADLINE(기본 25초, hooks.json timeout 30 안) — 넘으면 남은 레포는 건너뛰고 모은 현황은 낸다(REVIEW 1회차).
HERE="$(cd "$(dirname "$0")" && pwd)"
. "$HERE/lib/hook-log.sh" 2>/dev/null || hook_log_on_exit() { :; }
hook_log_on_exit conductor-context   # 끝나는 모든 경로에서 기록 한 줄 — 경로마다 HOOK_RESULT 를 정하고 exit
REPO_ROOT="$PWD"   # 기록의 레포 칸 — 지휘 자리 폴더 이름
IFS= read -r -d '' HOOK_INPUT 2>/dev/null || true   # 훅 입력은 기록의 세션 칸에만 쓴다
command -v python3 >/dev/null 2>&1 || { HOOK_RESULT=nopython; exit 0; }
# 지휘 자리가 아니면 무출력 exit 0, 자리면 JSON 한 줄. 출력을 받아 그대로 내보낸다 — 기록에서 둘을 가르려고
out="$(HERE="$HERE" python3 -I - <<'PY' 2>/dev/null
import json, os, re, subprocess, sys, time
from pathlib import Path

here = Path(os.environ["HERE"])
sys.path.insert(0, str(here / "lib"))
import conductor

if not conductor.is_seat(os.getcwd()):
    sys.exit(0)
ts = os.environ.get("CLAUDE_CONDUCTOR_TS")
ts_cmd = [ts] if ts else [sys.executable, str(here.parent / "skills" / "conductor" / "scripts" / "tracks_status.py")]
gh = os.environ.get("CLAUDE_CONDUCTOR_GH") or "gh"
try:
    deadline = time.monotonic() + float(os.environ.get("CLAUDE_CONDUCTOR_DEADLINE", "25"))
except ValueError:
    deadline = time.monotonic() + 25


def run(args, cwd, timeout=10):
    timeout = min(timeout, max(0.1, deadline - time.monotonic()))
    try:
        r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def slug(repo):
    url = run(["git", "remote", "get-url", "origin"], repo) or ""
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", url)
    return m.group(1) if m else None


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) else None


def nonempty_str(v):
    return v if isinstance(v, str) and v else None


plugin_root = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or here.parent)
installed = read_json(plugin_root / ".claude-plugin" / "plugin.json") or {}
inst_ver = nonempty_str(installed.get("version"))


# 하네스 원본 레포 안 plugin.json 자리. 앞이 지금 자리(ADR-028 O5), 뒤는 옮기기 전 커밋 · 그 커밋을 아직 안 받은 체크아웃
SOURCE_PLUGIN_JSON = ("plugins/claude-harness/.claude-plugin/plugin.json", ".claude-plugin/plugin.json")


def source_plugin_json(top):
    # 이 체크아웃의 plugin.json 경로. 둘 다 없으면 None
    return next((p for p in (Path(top) / rel for rel in SOURCE_PLUGIN_JSON) if p.is_file()), None)


READ_FAIL = object()   # git 읽기 실패(시간 초과 · 오류) — 「파일 없음」과 가른다


def version_at(top, rev):
    # rev 의 plugin.json version. 파일 없음 → None, git 읽기 실패 → READ_FAIL
    listed = run(["git", "ls-tree", "--name-only", rev, "--", *SOURCE_PLUGIN_JSON], top)
    if listed is None:
        return READ_FAIL
    if not listed:
        return None
    found = next(p for p in SOURCE_PLUGIN_JSON if p in listed.splitlines())
    raw = run(["git", "show", f"{rev}:{found}"], top)
    if raw is None:
        return READ_FAIL
    try:
        d = json.loads(raw)
    except ValueError:
        return None
    return d.get("version") if isinstance(d, dict) else None


def release_base(top):
    # origin/main first-parent 에서 version 이 설치본 버전이 된 가장 최근 커밋(태그가 없어서, #80 D2). 로컬 ref 는 읽기만.
    # 버전 그대로 plugin.json 다른 칸만 고치거나 자리만 옮긴 커밋은 건너뛴다. 읽기 실패는 기준점 실패(너무 최근 커밋을 잡아 적게 세지 않게)
    log = run(["git", "log", "--first-parent", "--format=%H", "refs/remotes/origin/main",
               "--", *SOURCE_PLUGIN_JSON], top)
    if log is None:
        return None
    for sha in log.split():
        v = version_at(top, sha)
        if v is READ_FAIL:
            return None
        if v != inst_ver:
            continue
        parents = run(["git", "rev-list", "--parents", "-n", "1", sha], top)
        if parents is None:
            return None
        ps = parents.split()[1:]
        pv = version_at(top, ps[0]) if ps else None
        if pv is READ_FAIL:
            return None
        if pv != inst_ver:
            return sha
    return None


def pr_number(message):
    m = re.search(r"\(#(\d+)\)\s*$", (message or "").split("\n", 1)[0])
    return m.group(1) if m else None


def release_suffix(top):
    # 하네스 원본(레포 plugin.json name = 설치본 name, #80 D1)만 원격 main 을 센다. 실패는 0건과 다른 글로
    path = source_plugin_json(top)
    if path is None:
        return ""
    name = nonempty_str(installed.get("name"))
    if name is None:
        return " · 릴리스 확인 실패(설치본)"
    mine = read_json(path)
    if mine is None:   # 있는데 못 읽음(JSON 깨짐 · 충돌 표시) — 조용히 사라지지 않는다
        return " · 릴리스 확인 실패(레포 plugin.json)"
    if mine.get("name") != name:
        return ""
    if inst_ver is None:
        return " · 릴리스 확인 실패(설치본)"
    base = release_base(top)
    if base is None:
        return " · 릴리스 확인 실패(기준점)"
    s = slug(top)
    out = run([gh, "api", f"repos/{s}/compare/{base}...main"], top, timeout=5) if s else None
    try:
        d = json.loads(out) if out is not None else None
    except ValueError:
        d = None
    commits = d.get("commits") if isinstance(d, dict) else None
    if not isinstance(commits, list):
        return " · 릴리스 확인 실패(원격)"
    total = d.get("total_commits")
    n = total if isinstance(total, int) and not isinstance(total, bool) else len(commits)
    if n <= 0:
        return ""
    nums = [x for x in (pr_number(((c or {}).get("commit") or {}).get("message"))
                        for c in commits if isinstance(c, dict)) if x][:5]
    shown = "".join(f" #{x}" if i == 0 else f" · #{x}" for i, x in enumerate(nums))
    rest = n - len(nums)
    more = f" 외 {rest}건" if nums and rest > 0 else ""
    return f" · 릴리스 안 된 머지 {n}건{shown}{more} (설치본 {inst_ver})"


def template_suffix(top):
    # 하네스 원본 줄에는 붙이지 않는다 — 버전 올림이 템플릿 · plugin.json 을 같이 올려 릴리스 전엔 거꾸로 보이고, 그 정보는 릴리스 꼬리에 있다(#95)
    # 원본인지 모르면(설치본 name 없음 · 레포 plugin.json 못 읽음) 꼬리를 그대로 붙인다. 같은 줄에 「릴리스 확인 실패」가 같이 뜬다
    name = nonempty_str(installed.get("name"))
    path = source_plugin_json(top)
    if name and path and (read_json(path) or {}).get("name") == name:
        return ""
    h = (read_json(Path(top) / ".claude" / "harness.json") or {}).get("harness")
    repo_ver = nonempty_str(h.get("version")) if isinstance(h, dict) else None
    if repo_ver and inst_ver and repo_ver != inst_ver:
        return f" · 템플릿 {repo_ver} → 설치본 {inst_ver}"
    return ""


ledger = here.parent / "skills" / "conductor" / "scripts" / "track_ledger.py"
repos = conductor.repos()
lines = [run([sys.executable, str(ledger), "state"], os.getcwd()) or "[지휘 장부] 못 읽음",
         f"[지휘 현황] 대상 레포 {len(repos)} — conductor.json. 판정 전에 그 레포 CLAUDE.md·tracks.md 를 읽는다"]
quiet, busy = [], []   # 손댈 것 없는 레포 이름 · 나머지 레포의 줄
for r in repos:
    if time.monotonic() >= deadline:
        busy.append(f"- {r.name} (시간 초과 — 건너뜀)")
        continue
    top = run(["git", "rev-parse", "--show-toplevel"], r) if r.is_dir() else None
    if not top:
        busy.append(f"- {r.name} (경로 없음)")
        continue
    track = run(ts_cmd + ["--compact"], top)
    try:
        rel = release_suffix(top)
    except Exception:   # 한 레포의 실패가 다른 레포 줄을 막지 않는다
        rel = " · 릴리스 확인 실패"
    tail = rel + template_suffix(top)
    s = slug(top)
    out = run([gh, "issue", "list", "-R", s, "--label", "conductor", "--state", "open",
               "--limit", "10", "--json", "number,title"], top, timeout=5) if s else None
    try:
        issues = json.loads(out) if out is not None else None
    except ValueError:
        issues = None
    if track == "" and not tail and issues == []:
        quiet.append(r.name)
        continue
    track = "(조회 실패)" if track is None else track or "트랙 손댈 것 없음"   # 실패를 「할 일 없음」으로 보이지 않는다
    busy.append(f"- {r.name} — {track}{tail}")
    if issues is None:
        busy.append(f"  열린 지휘 이슈 ({s or 'origin 없음'}): (조회 실패)")
    elif issues:
        busy.append(f"  열린 지휘 이슈 ({s}): " + " · ".join(f"#{i['number']} {i['title']}" for i in issues))
    else:
        busy.append(f"  열린 지휘 이슈 ({s}): 없음")
if quiet:
    lines.append("[레포] 손댈 것 없음: " + " · ".join(quiet))
lines += busy
try:   # 학습용 줄이 실패해도 나머지 현황은 나간다
    learn = os.environ.get("CLAUDE_EXPLAIN_LEARN_SCRIPT") or str(here.parent / "skills" / "explain" / "scripts" / "learn_path.py")
    listed = run([sys.executable, learn, "list"], os.getcwd()) if time.monotonic() < deadline else None
    n = sum(1 for x in listed.splitlines() if x.strip().endswith(".html")) if listed is not None else 0
    if n >= 1:
        lines.append(f"[explain] 안 옮긴 학습용 결과 {n}개 — 목록: python3 {learn} list · 경로만 세컨드브레인 세션에 넘긴다")
except Exception:
    pass
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                         "additionalContext": "\n".join(lines)}}, ensure_ascii=False))
PY
)"; rc=$?
if [ "$rc" -ne 0 ]; then HOOK_RESULT=error HOOK_DETAIL="exit $rc"
elif [ -z "$out" ]; then HOOK_RESULT=noseat
else HOOK_RESULT=shown
fi
[ -n "$out" ] && printf '%s\n' "$out"
exit 0
