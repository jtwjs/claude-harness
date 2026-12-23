#!/usr/bin/env python3
"""트랙 현황 — 지휘 세션이 디스패치·예외 판정 전에 보는 표 한 장. 읽기만 한다.

worktree 하나 = 트랙 작업 하나(`.claude/references/tracks.md`). worktree마다
  브랜치 → 트랙(브랜치 `feature/<트랙>-…` 로 매칭, 폴더 이름은 트랙과 다를 수 있다)
  진행   → 그 worktree 의 phases/*/index.json (phases 는 git 에 있어 worktree 마다 따로다)
  마지막 신호 → 최신 커밋 시각과 index.json 수정 시각 중 늦은 것. --stale 분(기본 30)을 넘으면 💤
  막힘   → error·blocked step
  후속 이슈 → 열린 `track:<트랙>` + `follow-up` 이슈 수(gh 실패 시 ?)
  겹침   → 기준 브랜치가 아닌 worktree 둘 이상이 같이 바꾸고 있는 파일(기준 브랜치와 갈라진 지점 이후 커밋 + 안 올린 변경).
           병합하면 충돌할 자리다. 표 아래에 파일별로 낸다(2026-10-21 병렬 PR 충돌 3건)
           phase worktree(`<트랙 브랜치>-<phase>`)는 그 트랙 worktree와 겹침으로 세지 않는다. 같은 트랙이라도 별개 PR끼리는 센다
           (하네스 레포 ADR-038). 진행 중 worktree끼리 브랜치 앞부분 + `-` 로만 묶는다(`feature/zed-ph` 는 `feature/zed` 에 묶이고 `feature/zedx` 는 아니다)
  뒤처짐 → 기준 브랜치에는 있고 그 worktree 에는 없는 커밋 수(`git rev-list --count HEAD..<기준>`). 못 세면 ?
           fetch 하지 않는다. 마지막 fetch 때의 기준 브랜치와 견준 값이다. 지울 worktree 목록과 --compact 에는 내지 않는다
정렬: ⛔ → 💤 → 진행 중 → 끝남.
git 은 잠금을 잡지 않게 부른다(GIT_OPTIONAL_LOCKS=0). 읽기만 하는 스크립트가 색인 파일을 다시 써서 그 worktree 의 git 명령을 막지 않게 한다.

아이디어 출처: 동료 레포 레인 보드(작업 × 단계 · 멈춤 감지, MIT — 코드는 가져오지 않음). 2026-10-18.

Usage:
    tracks_status.py [--stale MIN] [--no-gh] [--base BRANCH]
    tracks_status.py --compact     # 상태줄용 한 줄: 트랙 ⛔admin 💤renderer 진행1 겹침2 — 손댈 것만(하네스 레포 ADR-006). 끝난 worktree 는 안 센다.
                                   # 셋 다 0 이거나 트랙 표가 없으면 빈 출력. gh 안 부름
    지휘 자리(conductor.json seat)에서 부르면 대상 레포마다: compact 는 `사내 레포 A ⛔fe 진행1 · dash (경로 없음)`, 표는 레포마다 `## 이름` 절
    --base 기본값은 origin/HEAD 가 가리키는 브랜치, 없으면 origin/main
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
try:
    import conductor  # noqa: E402  지휘 설정(하네스 레포 ADR-001). 없으면 레포 하나만 본다
except ImportError:
    conductor = None

DONE = {"completed", "done"}  # done 은 허용 밖이지만 옛 기록에 있어 완료로 센다


def load_phases(phases_dir: Path) -> dict:
    """{phase 이름: index.json} — 읽지 못한 파일은 {"_error": 이유}."""
    out = {}
    for f in sorted(phases_dir.glob("*/index.json")):
        try:
            out[f.parent.name] = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            out[f.parent.name] = {"_error": f"index.json 을 읽지 못함: {e}"}
    return out


def sh(args, cwd=None):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    return r.stdout.strip() if r.returncode == 0 else None


def worktrees(root: Path) -> list:
    out = sh(["git", "worktree", "list", "--porcelain"], cwd=root) or ""
    items, cur = [], {}
    for line in out.splitlines() + [""]:
        if not line:
            if cur:
                items.append(cur)
            cur = {}
        elif line.startswith("worktree "):
            cur["path"] = Path(line[9:])
        elif line.startswith("branch "):
            cur["branch"] = line[7:].replace("refs/heads/", "")
    return items


def tracks_of(root: Path) -> list:
    f = root / ".claude" / "references" / "tracks.md"
    if not f.exists():
        return []
    names = []
    for line in f.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*`([^`]+)`\s*\|", line)
        if m:
            names.append(m.group(1))
    return names


def track_for(branch: str, tracks: list) -> str:
    b = (branch or "").split("/", 1)[-1]
    for t in sorted(tracks, key=len, reverse=True):
        if b == t or b.startswith(t + "-"):
            return t
    return ""


def progress(wt: Path, track: str) -> tuple:
    """(표시 문자열, 막힘 여부, index.json 최신 mtime). 트랙 접두 phase 를 먼저, 미완료 중 최근 것."""
    phases = load_phases(wt / "phases")
    newest = 0.0
    cands = []
    for name, idx in phases.items():
        if "_error" in idx:
            continue
        mt = (wt / "phases" / name / "index.json").stat().st_mtime
        newest = max(newest, mt)
        steps = [s for s in idx.get("steps", []) if s.get("status") != "obsolete"]
        left = [s for s in steps if s.get("status") not in DONE]
        if left:
            cands.append((not (track and name.startswith(track + "-")), -mt, name, steps, left))
    if not cands:
        return ("—", False, newest)
    _, _, name, steps, left = sorted(cands)[0]
    done = len(steps) - len(left)
    stuck = [s for s in steps if s.get("status") in ("error", "blocked")]
    if stuck:
        return (f"⛔ {name} {done}/{len(steps)} {stuck[0].get('name', '')}", True, newest)
    return (f"◆ {name} {done}/{len(steps)} ▶ {left[0].get('name', '')}", False, newest)


def followups(root: Path, track: str):
    if not track:
        return ""
    out = sh(["gh", "issue", "list", "--label", f"track:{track}", "--label", "follow-up",
              "--state", "open", "--json", "number", "--jq", "length"], cwd=root)
    return out if out is not None and out.isdigit() else "?"


def base_ref(root: Path, argv: list) -> str:
    if "--base" in argv:
        b = argv[argv.index("--base") + 1]
        return b if b.startswith("origin/") else f"origin/{b}"
    head = sh(["git", "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD"], cwd=root)
    return head or "origin/main"


def changed(wt: Path, base: str) -> set:
    """기준 브랜치와 갈라진 뒤 바뀐 파일 + 안 올린 변경. 기준을 못 찾으면 안 올린 변경만."""
    files = set()
    mb = sh(["git", "merge-base", base, "HEAD"], cwd=wt)
    if mb:
        files |= set((sh(["git", "diff", "--name-only", mb, "HEAD"], cwd=wt) or "").splitlines())
    for line in (sh(["git", "status", "--porcelain", "-uall"], cwd=wt) or "").splitlines():   # -uall: 새 폴더를 폴더 하나로 접지 않는다
        files.add(line[3:].split(" -> ")[-1].strip('"'))
    return {f for f in files if f}


def overlaps(by_track: dict, rows: list = ()) -> list:
    """[(파일, [worktree…])] — 진행 중 worktree 둘 이상이 같이 바꾸는 파일. 트랙 이름으로는 묶지 않고 브랜치로만 묶는다.
    phase worktree(`<트랙 브랜치>-<phase>`)는 그 트랙 worktree와 겹침으로 세지 않는다. 같은 트랙이라도 별개 PR끼리는 센다
    (하네스 레포 ADR-038). 열쇠는 겹침 대상 브랜치 중 내 브랜치와 같거나 내 브랜치가 `<그것>-` 로 시작하는 것 가운데 가장 짧은 것.
    기준 · 끝난 worktree(by_track 밖)는 열쇠가 되지 않는다. `(detached)` 는 worktree 마다 따로 센다."""
    branch_of = {r[3]: r[4] for r in rows}
    branches = {branch_of[w] for w in by_track if branch_of.get(w) not in (None, "(detached)")}

    def key(w: str) -> str:
        b = branch_of.get(w)
        if b in (None, "(detached)"):
            return "\0" + w
        return min((o for o in branches if b == o or b.startswith(o + "-")), key=len)

    seen = {}
    for name, files in by_track.items():
        for f in files:
            seen.setdefault(f, []).append(name)
    return sorted((f, ws) for f, ws in seen.items() if len({key(w) for w in ws}) > 1)


def ago(sec: float) -> str:
    m = int(sec // 60)
    return f"{m}분 전" if m < 120 else f"{m // 60}시간 전"


def collect(root: Path, argv: list, stale: int, use_gh: bool) -> tuple:
    """(rows, touched, tracks, base). rows = (rank, mark, track, worktree, branch, 진행, 마지막 신호, 안 올린 변경, 후속 이슈, 뒤처짐).
    자리 번호로 읽는 곳이 있어 새 칸은 끝에 더한다."""
    tracks = tracks_of(root)
    base = base_ref(root, argv)
    base_br = base.split("/", 1)[-1]
    touched, rows = {}, []
    now = time.time()
    for n, w in enumerate(worktrees(root)):
        wt, br = w["path"], w.get("branch", "(detached)")
        if not wt.exists():
            continue
        track = track_for(br, tracks)
        prog, stuck, idx_mt = progress(wt, track)
        ct = sh(["git", "log", "-1", "--format=%ct"], cwd=wt)
        last = max(float(ct) if ct else 0.0, idx_mt)
        dirty = len((sh(["git", "status", "--porcelain"], cwd=wt) or "").splitlines())
        is_stale = last and (now - last) > stale * 60 and prog != "—"
        rank = 0 if stuck else 1 if is_stale else 2 if prog != "—" else 3
        main_tree = n == 0   # git worktree list 첫 줄 = 본 트리. worktree remove 로 못 지운다
        mark = "기준" if br == base_br or (main_tree and not stuck and prog == "—") else "⛔" if stuck else "💤" if is_stale else "…" if prog != "—" else "✓"
        if mark not in ("기준", "✓"):   # 겹침은 진행 중 worktree 끼리만(하네스 레포 ADR-006). 지휘가 앉은 기준 worktree·끝난 worktree 는 뺀다
            touched[wt.name] = changed(wt, base)
        behind = ""   # 표에 나오는 줄만 센다
        if mark != "✓" and "--compact" not in argv:
            behind = sh(["git", "rev-list", "--count", f"HEAD..{base}"], cwd=wt) or "?"
        rows.append((rank, mark, track or "-", wt.name, br, prog,
                     ago(now - last) if last else "-", str(dirty),
                     followups(root, track) if use_gh else "", behind))
    return rows, touched, tracks, base


def compact_line(rows: list, touched: dict) -> str:
    """손댈 것만: ⛔·💤 이름 · 진행N · 겹침N. 없으면 빈 문자열."""
    live = sorted(r for r in rows if r[2] != "-" and r[1] in ("⛔", "💤", "…"))
    named = [f"{r[1]}{r[2]}" for r in live if r[1] in ("⛔", "💤")]
    n = sum(1 for r in live if r[1] == "…")
    ov = overlaps(touched, rows)
    parts = named + ([f"진행{n}"] if n else []) + ([f"겹침{len(ov)}"] if ov else [])
    return " ".join(parts)


def print_table(rows: list, touched: dict, tracks: list, base: str, stale: int) -> None:
    keep = sorted(r for r in rows if r[1] != "✓")
    done = sorted(r for r in rows if r[1] == "✓")
    if not keep and not done:
        print("worktree 가 없다")
        return
    print("| | 트랙 | worktree | 브랜치 | 진행 | 마지막 신호 | 안 올린 변경 | 후속 이슈 | 뒤처짐 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in keep:
        print("| " + " | ".join(r[1:]) + " |")
    print(f"\n⛔ 막힌 step · 💤 {stale}분 넘게 신호 없음 · … 진행 중 · 기준 지휘가 앉은 기준 브랜치")
    print(f"뒤처짐은 마지막 fetch 기준이다({base}에는 있고 그 worktree 에는 없는 커밋 수. 못 세면 ?)")
    if done:
        print(f"\n지울 worktree {len(done)} — 남은 SDD step 없음. PR 병합을 확인하고 `git worktree remove` (conductor §7)")
        for r in done:
            print(f"- {r[3]} ({r[4]}, 안 올린 변경 {r[7]})")
    ov = overlaps(touched, rows)
    if ov:
        print(f"\n겹침 {len(ov)} — 진행 중 worktree 둘 이상이 같이 바꾸는 파일(기준 {base}). 병합하면 충돌한다. conductor §5")
        for f, ws in ov:
            print(f"- `{f}` — {', '.join(ws)}")
    if not tracks:
        print("(.claude/references/tracks.md 트랙 표가 없어 트랙 칸은 비어 있다)")


def seat_repos(cwd: Path):
    """지휘 자리면 대상 레포 경로 목록, 아니면 None."""
    if conductor is None or not conductor.is_seat(cwd):
        return None
    return conductor.repos()


def main(argv: list) -> int:
    stale = 30
    if "--stale" in argv:
        stale = int(argv[argv.index("--stale") + 1])
    compact = "--compact" in argv
    use_gh = "--no-gh" not in argv and not compact
    repos = seat_repos(Path.cwd())
    if repos is not None:
        frags = []
        for r in repos:
            top = sh(["git", "rev-parse", "--show-toplevel"], cwd=r) if r.is_dir() else None
            if not top:
                frags.append(f"{r.name} (경로 없음)")
                if not compact:
                    print(f"## {r.name} (경로 없음)\n")
                continue
            rows, touched, tracks, base = collect(Path(top), argv, stale, use_gh)
            if compact:
                line = compact_line(rows, touched) if tracks else ""
                if line:
                    frags.append(f"{r.name} {line}")
            else:
                print(f"## {r.name}\n")
                print_table(rows, touched, tracks, base, stale)
                print()
        if compact and frags:
            print(" · ".join(frags))
        return 0
    root = Path(sh(["git", "rev-parse", "--show-toplevel"]) or ".")
    if compact and not tracks_of(root):
        return 0
    rows, touched, tracks, base = collect(root, argv, stale, use_gh)
    if compact:
        line = compact_line(rows, touched)
        if line:
            print("트랙 " + line)
        return 0
    print_table(rows, touched, tracks, base, stale)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
