#!/usr/bin/env python3
"""막힌 장면을 추려 관측 에이전트를 부르는 글을 만든다 — 나온 글을 그대로 block-observer 에이전트에 준다(하네스 레포 ADR-136 D1).

에이전트가 세션 기록을 직접 읽으면 사용자가 친 글과 명령의 출력까지 읽는다. 그래서 막힌 호출과 그 뒤의 호출만 추려 준다.

  python3 observe_call.py        # 인자 없이, 작업 브랜치의 워크트리 안에서 부른다

- 이 일의 거절 줄: 규칙 기록에서 레포와 브랜치가 지금과 같고, 이 브랜치를 만든 때(git 브랜치 기록의 가장 오래된 줄) 뒤에 생긴 줄.
  브랜치 기록이 없으면 기준 브랜치와 갈라진 커밋의 시각을 쓰고 「시작 시각 추정」을 낸다
- 장면: 거절 줄의 부른 번호와 같은 호출 하나와, 같은 기록 파일에서 그 뒤에 온 정한 도구(TOOLS)의 호출 AFTER_CALLS 개.
  막힌 호출과 같은 메시지에서 나란히 낸 호출은 거절 글을 보기 전에 낸 것이라 with 칸에 따로 싣고, 뒤의 호출로 세지 않는다.
  메시지 번호가 없는 기록이면 가르지 않는다.
  같은 번호의 거절 줄은 장면 하나에 규칙을 여럿 단다. 세션 기록에 없으면 그 세션의 서브에이전트 기록에서 찾는다
  한계: 서브에이전트 기록은 subagents/ 바로 아래의 것만 본다. 그 아래 폴더(워크플로)의 기록에서 막힌 호출은 「장면 없음」으로 세어진다
- 싣는 것: 정한 도구는 TOOLS 의 입력 칸과 성공 여부. 목록에 없는 도구는 이름만. 결과의 글은 막힌 호출의 거절 글 하나만 싣고,
  막힌 호출의 결과가 오류가 아니면(도구가 돈 뒤에 막은 훅) 그 글은 도구의 출력이라 비워 둔다.
  사용자가 친 글은 읽지 않는다. 뜻(도움인지 방해인지)도 읽지 않는다

나오는 글(기록 훅 hooks/lib/rule_log.py 가 RUN: 줄을 읽는다. 꼴을 바꾸면 그 훅도 같이 고친다):
  RUN: <실행 표식> / SCENES: <장면 파일의 절대 경로> / PAIRS: 아래에 「- <부른 번호> | <규칙>」 줄들 / COUNTS: <수>
  넘길 장면이 없으면 「막힌 장면 없음 — 부르지 않는다」와 COUNTS: 줄만 낸다
COUNTS 의 수: 읽은 거절 줄(이 일의 거절 줄) · 브랜치로 뺀 줄(그 줄들이 나온 세션에서, 같은 때에 브랜치 칸이 비었거나 다른 줄)
  · 번호 없는 줄(부른 번호나 규칙 이름이 없거나 꼴이 다른 줄) · 이미 판정된 수(같은 번호와 규칙의 관측 줄이 있는 쌍)
  · 세션 기록 없음 · 장면 없음(기록은 있는데 번호가 없음) · 넘긴 장면 · 남은 장면(한 번에 넘기는 MAX_SCENES 를 넘어 다음에 넘길 것)

장면 파일: git 폴더 안 claude-harness/block-observe.json(워크트리마다 따로, 본인만 읽는다). 시작할 때 앞 실행의 것을 지운다.
  {"run", "made", "issue"?, "pr"?, "scenes": [{"call", "session", "t", "tool", "input"?, "deny_text",
    "rules": [{"rule", "repo", "branch", "harness"?, "origin"?}], "with": [{"tool", "input"?, "result"?}], "after": [with 와 같은 꼴]}]}
  issue · pr 은 이 브랜치의 PR 에서 구한 번호(JSON 숫자)다. 닫는 이슈가 여럿이면 첫째 하나다. 못 구하거나 0보다 큰 정수가 아니면 칸이 없다.
  브랜치를 만들기 앞에 닫힌 PR(같은 이름을 쓴 옛 일의 PR)이면 칸이 없다
환경 변수: CLAUDE_HARNESS_TRANSCRIPTS 가 있으면 세션 기록을 그 폴더에서 찾는다(장면 시험용)
종료 코드: 0 글을 냈거나 부를 일이 없음 · 2 git 레포 밖 · 브랜치가 없거나 이름을 규칙 기록이 못 적는 꼴 · 시작 시각을 못 구함
  · 규칙 기록 폴더를 못 읽음 · 장면 파일이 든 폴더가 링크 · 장면 파일을 못 지우거나 못 씀
"""
import datetime
import json
import os
import secrets
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PLUGIN / "hooks" / "lib"))
import paths  # noqa: E402
import rule_log  # noqa: E402
import stage_file  # noqa: E402

AFTER_CALLS = 5     # 막힌 호출 뒤에 싣는 호출 수. 같은 메시지의 호출을 빼고 세면, 실제 기록에서 같은 도구가 다시 성공한 장면 770개 가운데 719개가 이 안에 든다(2026-12 측정)
MAX_SCENES = 30     # 한 번에 넘기는 장면 수
GH_TIMEOUT = 5      # 초
# 입력을 싣는 도구와 그 칸. 여기 없는 이름은 늘 이름만 싣는다. 뺄 도구의 목록으로 바꾸지 않는다: 새 도구의 입력이 저절로 실린다
TOOLS = {"Bash": ("command",), "Read": ("file_path",), "Write": ("file_path",), "Edit": ("file_path",),
         "Grep": ("pattern", "path"), "Glob": ("pattern", "path")}


class Stop(Exception):
    pass


def git(root, *args):
    """git 의 출력 한 덩이. 실패하면 None."""
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    return os.fsdecode(r.stdout).strip() if r.returncode == 0 else None


def moment(epoch):
    return datetime.datetime.fromtimestamp(int(epoch)).astimezone()


def branch_start(root, branch):
    """(이 브랜치를 만든 때, 추정인지)"""
    born = git(root, "reflog", "show", "--date=unix", "--format=%gd", f"refs/heads/{branch}", "--")
    if born:
        stamp = born.splitlines()[-1].rpartition("@{")[2].rstrip("}")
        if stamp.isdigit():
            return moment(stamp), False
    r = subprocess.run(["bash", str(PLUGIN / "scripts" / "base-branch.sh"), str(root)], capture_output=True, text=True)
    base = r.stdout.strip()
    for ref in (f"origin/{base}", base) if r.returncode == 0 and base else ():
        fork = git(root, "merge-base", ref, "HEAD")
        stamp = fork and git(root, "show", "-s", "--format=%ct", fork)
        if stamp:
            return moment(stamp), True
    raise Stop("이 브랜치를 만든 때를 못 구함: 브랜치 기록도 기준 브랜치와 갈라진 커밋도 없다")


def log_rows(start):
    """브랜치를 만든 달부터 이번 달까지의 규칙 기록 줄. 줄마다 when(읽은 시각)을 단다."""
    try:
        folder = rule_log.log_dir()
        names = sorted(os.listdir(folder))
        first, last = start.strftime("%Y-%m"), rule_log.now().strftime("%Y-%m")
        rows = []
        for name in names:
            if not (name.endswith(".jsonl") and first <= name[:-len(".jsonl")] <= last):
                continue
            with open(os.path.join(folder, name), "rb") as f:
                for ln in f:
                    try:
                        row = json.loads(ln)
                        row["when"] = datetime.datetime.fromisoformat(row["t"]).astimezone()
                    except (ValueError, KeyError, TypeError):
                        continue
                    rows.append(row)
        return rows
    except (OSError, paths.ContractUnreadable) as e:
        raise Stop(f"규칙 기록 폴더를 못 읽음: {type(e).__name__}")


def text(value, pattern=None):
    return isinstance(value, str) and bool(pattern.fullmatch(value) if pattern else value and value.isprintable())


def pick(rows, repo, branch, start, counts):
    """이 일의 거절 줄 → (막힌 호출 {번호: [아직 판정 안 된 줄]}, 이 일에서 막힌 번호 전부)"""
    denied = [r for r in rows if r.get("at") == "거절" and r.get("repo") == repo and r["when"] >= start]
    mine = [r for r in denied if r.get("branch") == branch]
    sessions = {r.get("session") for r in mine} - {None}
    counts["읽은 거절 줄"] = len(mine)
    counts["브랜치로 뺀 줄"] = sum(r.get("branch") != branch and r.get("session") in sessions for r in denied)
    usable = [r for r in mine if text(r.get("call"), rule_log.CALL_ID) and text(r.get("rule"))]
    counts["번호 없는 줄"] = len(mine) - len(usable)
    judged = {(r.get("call"), r.get("rule")) for r in rows if r.get("at") == "관측"}
    done, calls = set(), {}
    for row in sorted(usable, key=lambda r: r["when"]):
        pair = row["call"], row["rule"]
        if pair in judged:
            done.add(pair)
        elif all(r["rule"] != row["rule"] for r in calls.get(row["call"], ())):
            calls.setdefault(row["call"], []).append(row)
    counts["이미 판정된 수"] = len(done)
    return calls, {r["call"] for r in usable}


# 세션 기록 ─────────────────────────────────────────────────────────────

def talk_root():
    given = os.environ.get("CLAUDE_HARNESS_TRANSCRIPTS")
    return Path(given) if given else Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def entries(folder):
    """폴더 안의 것들(이름순). 링크는 뺀다. 못 읽으면 빈 목록."""
    try:
        return sorted(p for p in folder.iterdir() if not p.is_symlink())
    except OSError:
        return []


def talks(session):
    """세션 id → (세션 기록 파일들, 그 세션의 서브에이전트 기록 파일들). 링크는 따라가지 않는다."""
    if not text(session, rule_log.CALL_ID):   # 이름에 폴더를 옮기는 글자가 못 들어오게 한다
        return [], []
    mains, subs = [], []
    for folder in entries(talk_root()):
        main, own = folder / f"{session}.jsonl", folder / session
        if not folder.is_dir() or main.is_symlink() or not main.is_file():
            continue
        mains.append(main)
        if not own.is_symlink() and not (own / "subagents").is_symlink():
            subs += [p for p in entries(own / "subagents") if p.match("agent-*.jsonl") and p.is_file()]
    return mains, subs


def read_talk(path, wanted):
    """기록 파일 → (도구 호출 [(번호, 이름, 입력, 메시지 번호나 None)], 결과 {번호: 오류인지}, 거절 글 {번호: 글}). wanted 의 호출이 없으면 None.
    사용자가 친 글 조각은 보지 않고, 결과의 글은 wanted 의 오류 결과에서만 꺼낸다."""
    try:
        lines = path.read_bytes().splitlines()
    except OSError:
        return None
    ids = [c.encode() for c in wanted]
    if not any(i in ln for ln in lines for i in ids):
        return None
    calls, results, said = {}, {}, {}
    for ln in lines:
        if b'"tool_use' not in ln and b'"tool_result"' not in ln:
            continue
        try:
            row = json.loads(ln)
        except ValueError:
            continue
        message = row.get("message") if isinstance(row, dict) else None
        content = message.get("content") if isinstance(message, dict) else None
        sent = message.get("id") if isinstance(message, dict) and isinstance(message.get("id"), str) else None
        for part in content if isinstance(content, list) else ():
            kind = (row.get("type"), part.get("type")) if isinstance(part, dict) else None
            if kind == ("assistant", "tool_use") and isinstance(part.get("id"), str):
                calls.setdefault(part["id"], (part["id"], str(part.get("name")), part.get("input"), sent))
            elif kind == ("user", "tool_result") and isinstance(part.get("tool_use_id"), str):
                call, failed = part["tool_use_id"], part.get("is_error") is True
                results[call] = failed
                if failed and call in wanted:
                    body = part.get("content")
                    said[call] = body if isinstance(body, str) else "\n".join(
                        p["text"] for p in body if isinstance(p, dict) and isinstance(p.get("text"), str)) if isinstance(body, list) else ""
    return (list(calls.values()), results, said) if wanted & calls.keys() else None


def shown(name, tool_input):
    """도구 호출에서 싣는 칸. 목록에 없는 도구는 이름만."""
    if name not in TOOLS:
        return {"tool": name}
    given = tool_input if isinstance(tool_input, dict) else {}
    return {"tool": name, "input": {k: given[k] for k in TOOLS[name] if isinstance(given.get(k), str)}}


def scene(call, rows, talk, blocked):
    calls, results, said = talk
    at = [c[0] for c in calls].index(call)
    _, tool, given, sent = calls[at]

    def item(other, name, tool_input, _):
        result = "훅이 막음" if other in blocked else {True: "실패", False: "성공"}.get(results.get(other), "모름")
        return {**shown(name, tool_input), **({"result": result} if name in TOOLS else {})}
    beside = [c for c in calls if sent and c[3] == sent and c[0] != call]
    after, counted = [], 0
    for c in calls[at + 1:]:
        if c in beside:
            continue
        if counted == AFTER_CALLS:
            break
        counted += c[1] in TOOLS
        after.append(item(*c))
    rules = [{k: r[k] for k in ("rule", "repo", "branch", "harness", "origin") if r.get(k)} for r in rows]
    return {"call": call, "session": rows[0]["session"], "t": rows[0]["t"], **shown(tool, given),
            "deny_text": said.get(call, ""), "rules": rules, "with": [item(*c) for c in beside], "after": after}


def scenes_of(calls, blocked, counts):
    """막힌 호출마다 장면 하나. 오래된 것부터. 못 찾은 것은 까닭별로 센다."""
    sessions = {}
    for call, rows in calls.items():
        sessions.setdefault(rows[0].get("session"), set()).add(call)
    found = {}
    counts["세션 기록 없음"] = counts["장면 없음"] = 0
    for session, wanted in sessions.items():
        mains, subs = talks(session)
        if not mains:
            counts["세션 기록 없음"] += len(wanted)
            continue
        left = set(wanted)
        for path in mains + subs:
            talk = read_talk(path, left) if left else None
            for call in left & {c[0] for c in talk[0]} if talk else ():
                found[call] = scene(call, calls[call], talk, blocked)
                left.discard(call)
        counts["장면 없음"] += len(left)
    return [found[c] for c in calls if c in found]


# 내기 ──────────────────────────────────────────────────────────────────

def closed_before(stamp, start):
    """PR 이 닫힌 때가 start 보다 앞인지. 열린 PR(None)이면 아니다. 시각으로 못 읽으면 앞으로 본다: 모르는 번호는 싣지 않는다."""
    if stamp is None:
        return False
    try:
        return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone() < start   # 3.11 앞의 파이썬은 Z 를 못 읽는다
    except (AttributeError, ValueError, OverflowError):
        return True


def pull_request(root, branch, start):
    """이 브랜치의 PR → {"pr", "issue"}. 못 구한 칸은 없다. start(브랜치를 만든 때) 앞에 닫힌 PR 은 이름이 같은 옛 일의 것이다."""
    try:
        r = subprocess.run(["gh", "pr", "view", branch, "--json", "number,closingIssuesReferences,closedAt"], cwd=root,
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=GH_TIMEOUT)
        data = json.loads(r.stdout) if r.returncode == 0 else {}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {}
    if not isinstance(data, dict) or closed_before(data.get("closedAt"), start):
        return {}
    closes = data.get("closingIssuesReferences")
    first = closes[0] if isinstance(closes, list) and closes and isinstance(closes[0], dict) else {}
    found = {"issue": first.get("number"), "pr": data.get("number")}
    return {k: n for k, n in found.items() if type(n) is int and n > 0}   # bool 은 int 의 하위 형이라 isinstance 로 보지 않는다


def write_scenes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.parent.chmod(0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)   # 앞의 것은 이미 지웠다. 그 사이 생긴 파일이나 링크에는 쓰지 않는다
    with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def run():
    top = git(None, "rev-parse", "--show-toplevel")
    if not top:
        raise Stop("git 레포 안에서 부른다")
    root = Path(top)
    stage_file.by_script(root, "회고")   # 뒤에서 멈춰도 단계는 적힌다(하네스 레포 ADR-137)
    repo = rule_log.Repo(top)
    place = repo.scene_path()
    if not place:
        raise Stop("장면 파일의 자리를 못 구했거나 그 폴더가 링크다")
    path = Path(place)
    path.unlink(missing_ok=True)   # 링크면 링크만 지운다
    branch = repo.branch()
    if not branch:
        raise Stop("브랜치가 없는 상태이거나 브랜치 이름이 규칙 기록에 적히지 않는 꼴이다")
    start, guessed = branch_start(root, branch)
    counts = {}
    calls, blocked = pick(log_rows(start), repo.name, branch, start, counts)
    found = scenes_of(calls, blocked, counts)
    sent = found[:MAX_SCENES]
    counts["넘긴 장면"], counts["남은 장면"] = len(sent), len(found) - len(sent)
    if sent:
        mark = secrets.token_hex(8)
        write_scenes(path, {"run": mark, "made": rule_log.now().isoformat(timespec="seconds"), **pull_request(root, branch, start), "scenes": sent})
        print(f"RUN: {mark}\nSCENES: {path}\nPAIRS:")
        for s in sent:
            for r in s["rules"]:
                print(f"- {s['call']} | {r['rule']}")
    else:
        print("막힌 장면 없음 — 부르지 않는다")
    print("COUNTS: " + " · ".join(f"{k} {n}" for k, n in counts.items()))
    if guessed:
        print("시작 시각 추정: 브랜치 기록이 없어 기준 브랜치와 갈라진 커밋의 시각부터 봤다")


def main():
    if sys.argv[1:]:
        print("쓰는 법: python3 observe_call.py (인자 없음)", file=sys.stderr)
        return 2
    try:
        run()
    except Stop as e:
        print(f"observe_call: {e}", file=sys.stderr)
        return 2
    except OSError as e:   # 이 줄은 회고로 옮겨진다. 오류의 글에는 파일의 경로가 들어 있어 종류만 낸다
        print(f"observe_call: 파일 오류: {type(e).__name__}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
