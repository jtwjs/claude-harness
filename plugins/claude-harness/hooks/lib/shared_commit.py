"""[shared-commit] 판정 본체(ADR-116). shared-commit.sh 가 연결된 worktree 세션일 때만 부른다.

입력: 표준 입력의 PreToolUse(Bash) 훅 JSON. 막으면 stderr 안내 · stdout 첫 줄에 걸린 종류(commit · commit-path) · 종료 2.
판단할 자료(설정 · git 상태 · 폴더)를 못 읽으면 종료 0 이다. 예외는 종료 1(껍데기가 통과로 바꾼다).
표준 라이브러리만 쓴다.
"""
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commit_sweep as cs  # noqa: E402  git commit 에서 값을 받는 옵션 목록을 같이 쓴다
import worktree_session as ws  # noqa: E402
from shell_parse import commands_only, git_sub  # noqa: E402
from worktree_guard import _nonopts  # noqa: E402

RECEIVING = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "rebase-merge", "rebase-apply")  # git 폴더에 있으면 받는 중이다
RECEIVE = {"merge", "cherry-pick", "rebase", "pull"}  # 같은 호출에서 받기를 시작하는 명령
SHOWN = 10  # 거절문에 보일 파일 수
FROM_FILE = "--pathspec-from-file"
PREVIEW = {"--dry-run", "--short", "--porcelain", "--long"}  # 커밋을 만들지 않고 상태만 보인다


class Unknown(Exception):
    """판단할 자료를 못 읽었거나 커밋을 만들지 않는 명령이다. 그 커밋은 판정하지 않는다."""


def git(folder, *args):
    """git 출력을 NUL 로 나눈 목록. 실패하면 Unknown. 색인을 새로 쓰지 않는다(같이 도는 git 과 잠금이 겹치지 않게)."""
    try:
        r = subprocess.run(["git", "--no-optional-locks", "-C", folder, *args], capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        raise Unknown
    if r.returncode != 0:
        raise Unknown
    return [x for x in os.fsdecode(r.stdout).split("\0") if x]


def shared_paths(top):
    """그 워크트리의 공유 파일 목록 → (무늬들, 버린 항목 수)."""
    try:
        with open(os.path.join(top, ".claude", "harness.json"), encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return [], 0
    section = cfg.get("worktree") if isinstance(cfg, dict) else None
    paths = section.get("sharedPaths") if isinstance(section, dict) else None
    if paths is None:
        return [], 0
    if not isinstance(paths, list):
        return [], 1
    good = [p for p in paths if isinstance(p, str) and p and not p.startswith("/") and ".." not in p.split("/")]
    return good, len(paths) - len(good)


def pattern_re(pat):
    """레포 기준 패턴 → 정규식. `**` 는 깊이를 가리지 않고, `*` · `?` 는 한 칸 안에서만 맞는다."""
    out, i = [], 0
    while i < len(pat):
        if pat.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif pat[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    return re.compile("".join(out))


def matches(rel, pats):
    return any(pattern_re(p).fullmatch(rel) for p in pats)


def changed(folder, args):
    """경로 인자에 걸리는 바뀐 파일 → (추적하는 파일, 추적하지 않는 파일). 레포 최상위 기준. 이름 바꾸기는 옛 경로와 새 경로로 나온다."""
    if not args:
        return set(), set()
    rows = git(folder, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", "--", *args)
    return ({r[3:] for r in rows if not r.startswith("??")}, {r[3:] for r in rows if r.startswith("??")})


def literal(folder, top, arg):
    """경로 인자의 글자 → 레포 최상위 기준 경로. 위 폴더의 링크만 푼다(절대 경로 인자가 top 과 맞게). 파일 자신이 링크면 그대로 둔다."""
    path = os.path.normpath(os.path.join(os.path.realpath(folder), arg))
    return os.path.relpath(os.path.join(os.path.realpath(os.path.dirname(path)), os.path.basename(path)), top)


def spelled(folder, top, args):
    """경로 인자 중 파일 하나를 글자 그대로 적은 것 → {레포 최상위 기준 경로: 인자}. 변수 · 별표 · 폴더 · 못 푼 낱말은 뺀다."""
    return {literal(folder, top, a): a for a in args
            if a and a[0] not in ":~" and not a.endswith("/") and not set(a) & set("$`*?[{")
            and not os.path.isdir(os.path.join(folder, a))}


def tracked_files(folder, arg):
    """경로 인자에 걸리는 추적 파일(레포 최상위 기준). git 에서 못 얻으면 빈 목록(그 인자는 판정하지 않는다)."""
    try:
        return git(folder, "ls-files", "-z", "--full-name", "--", arg)
    except Unknown:
        return []


def renamed(folder, top, paths):
    """git mv 의 경로 인자들 → 옛 경로와 새 경로. 새 경로는 아직 없는 파일이라 받는 쪽 글자에 옮기는 이름을 붙여 만든다."""
    if len(paths) < 2:
        return set()
    into_dir = paths[-1].endswith("/") or os.path.isdir(os.path.join(folder, paths[-1]))
    target, out = literal(folder, top, paths[-1]), set()
    for a in paths[:-1]:
        source = literal(folder, top, a)
        depth = source.count("/") + 1
        for f in tracked_files(folder, a):
            parts = f.split("/")
            # 별표는 셸이 한 칸 안에서 푼다. git 이 더 깊이 푼 파일은 옮겨지지 않는다
            if not matches("/".join(parts[:depth]), [source]):
                continue
            out |= {f, os.path.normpath("/".join([target] + parts[depth - 1 if into_dir else depth:]))}
    return out


def commit_paths(args):
    """git commit 인자 → 경로 인자들. 경로를 파일에서 읽는 꼴이거나 미리 보기면 Unknown."""
    out, i = [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            return out + args[i + 1:]
        if a in PREVIEW or a == FROM_FILE or a.startswith(FROM_FILE + "="):
            raise Unknown
        if a in cs.COMMIT_LONG_VALUE:
            i += 1
        elif a.startswith("-") and not a.startswith("--") and len(a) > 1:
            for k, c in enumerate(a[1:], 1):
                if c in cs.COMMIT_VALUE_NEXT:
                    if k == len(a) - 1:
                        i += 1  # 다음 낱말은 값이다
                    break
                if c in cs.COMMIT_VALUE_ATTACHED:
                    break
        elif not a.startswith("-"):
            out.append(a)
        i += 1
    return out


def git_call(p, late):
    """조각 → (git 이 도는 폴더, 하위 명령, 인자들, late). late 는 같은 호출에 앞선 명령이 있고 받는 중이 아닌가다. git 이 아니거나 폴더를 모르면 None."""
    g = git_sub(p.words)
    if g is None or p.base is None or g[1] >= len(p.words):
        return None
    folder = p.base if g[0] is None else ws.resolve(g[0], p.base)
    return (folder, p.words[g[1]], p.words[g[1] + 1:], late) if folder else None


def staged_before(calls, top):
    """같은 호출에서 커밋보다 앞선 add · rm · mv 가 이 워크트리에 담을 것 → (add 의 추적 파일, add 의 새 파일, rm · mv 가 건드리거나 add 에 글자로 적힌 파일)."""
    tracked, new, moved = set(), set(), set()
    for folder, sub, args, late in calls:
        if sub not in ("add", "rm", "mv") or cs.toplevel(folder) != top:
            continue
        paths = _nonopts(args)
        if sub == "add":
            try:
                t, u = changed(folder, paths)
            except Unknown:  # 이 add 만 뺀다. 이미 담긴 파일은 그대로 본다
                continue
            tracked |= t
            update = bool({"-u", "--update"} & set(args))
            if not update:
                new |= u
            # 앞선 명령이 바꿀 파일은 아직 git status 에 없다. 글자로 적힌 파일은 바뀐 것으로 본다
            if late and not {"-n", "--dry-run"} & set(args):
                moved |= {f for f, a in spelled(folder, top, paths).items() if not update or tracked_files(folder, a)}
        elif sub == "rm":
            moved |= {f for a in paths for f in tracked_files(folder, a)}
        else:
            moved |= renamed(folder, top, paths)
    return tracked, new, moved


def going_in(calls, folder, args, late, top):
    """이 커밋에 들어갈 파일 → (종류, 레포 최상위 기준 경로 집합)."""
    paths = commit_paths(args)
    tracked, new, moved = staged_before(calls, top)
    if not paths:
        staged = set(git(top, "diff", "--cached", "--name-only", "--no-renames", "-z"))
        return "commit", staged | tracked | new | moved
    now, untracked = changed(folder, paths)
    if late:  # 추적하지 않는 파일은 앞에서 담았을 때만 커밋된다. 그것은 moved 가 센다
        now |= {f for f, a in spelled(folder, top, paths).items() if tracked_files(folder, a)}
    named = [literal(folder, top, a) for a in paths]
    # 새 파일은 같은 호출에서 담았을 때만 커밋에 들어간다. rm · mv 는 아직 안 돌아 git status 에 안 보인다.
    # 「.」은 레포 맨 위라 모든 파일이 그 아래다
    return "commit-path", now | (untracked & new) | {m for m in moved if "." in named or ws.under(m, named)}


def judge(calls, folder, args, late):
    """커밋 하나 → 막을 것이면 (종류, 걸린 파일들), 아니면 None."""
    top = cs.toplevel(folder)
    if top is None:
        return None
    pats, dropped = shared_paths(top)
    if not pats and not dropped:
        return None
    wts = ws.worktrees(top)
    if not wts or top == wts[0][0] or ws.is_shared(top, wts) or not any(ws.is_shared(p, wts) for p, _ in wts[1:]):
        return None
    gitdir = git(top, "rev-parse", "--absolute-git-dir")[0].rstrip("\n")
    if any(os.path.exists(os.path.join(gitdir, n)) for n in RECEIVING):
        return None
    if dropped:
        sys.stderr.write(f"[shared-commit] ⚠️ `.claude/harness.json`의 `worktree.sharedPaths`에서 틀린 항목 {dropped}개를 버렸다. "
                         "레포 최상위 기준 상대 경로 글자만 쓴다(절대 경로와 `..`는 안 된다)\n")
    if not pats:
        return None
    kind, files = going_in(calls, folder, args, late, top)
    hits = sorted(f for f in files if matches(f, pats))
    return (kind, hits) if hits else None


def block(kind, hits):
    names = " · ".join(hits[:SHOWN]) + (f" 외 {len(hits) - SHOWN}개" if len(hits) > SHOWN else "")
    sys.stderr.write(
        f"[shared-commit] 🚫 차단됨: 공유 파일을 `shared`가 아닌 워크트리에서 커밋하려 한다 — {names}\n"
        "대신 할 일: `shared` 워크트리에서 고치고 먼저 머지한다. 거기서 연 세션이 아니면 지휘에 부탁한다\n"
        "이미 담긴 공유 파일은 `git restore --staged <파일>`로 빼고, 커밋은 다음 호출에서 따로 부른다\n"
        "안 바뀐 공유 파일을 적어서 막혔으면 그 경로를 빼고 다시 부른다\n"
        "여전히 되는 것: 공유 파일을 뺀 경로만 주는 `git commit <경로> -m`\n"
    )
    print(kind)
    return 2


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict) or data.get("tool_name") != "Bash" or not isinstance(data.get("tool_input"), dict):
        return 0
    cmd, cwd = data["tool_input"].get("command"), data.get("cwd")
    if not isinstance(cmd, str) or not isinstance(cwd, str) or not os.path.isabs(cwd):
        return 0
    calls, late, receiving = [], False, False
    for p in ws.pieces(commands_only(cmd), cwd) or []:
        c = git_call(p, late and not receiving)
        if c:
            calls.append(c)
            receiving = receiving or c[1] in RECEIVE
        late = True
    for i, (folder, sub, args, late) in enumerate(calls):
        if sub != "commit":
            continue
        try:
            found = judge(calls[:i], folder, args, late)
        except Unknown:
            continue
        if found:
            return block(*found)
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    except Exception as e:  # 훅은 문제가 생기면 지나간다. 껍데기가 0 · 2 가 아닌 코드를 통과로 바꾸고 기록에 error 를 남긴다
        sys.stderr.write(f"⚠️ shared-commit 오류({type(e).__name__}) — 통과시킨다\n")
        rc = 1
    sys.exit(rc)
