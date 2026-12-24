"""워크트리의 환경 파일 — 만들 때 원본에서 복사하고, 새 작업을 시작할 때 원본과 견준다(하네스 레포 ADR-116).

환경 파일은 본 클론의 `.worktreeinclude`(문법은 `.gitignore`와 같다)에 맞고 git 이 무시하는 파일이다. 목록이 없으면 아무것도 하지 않는다.
원본: 역할 워크트리는 본 클론 · 임시 워크트리는 그 역할 워크트리 · phase 워크트리는 부모 워크트리. 못 찾으면 본 클론을 쓰고 알린다.
있는 파일은 덮어쓰지 않는다. 링크는 따라가지 않는다. 파일의 값 · 변수 이름 · 해시는 내지 않는다.

쓰는 법: python3 "$(claude-harness root)/scripts/worktree_files.py" 뒤에
    new <폴더> <새 브랜치> [<기준>]   # git worktree add 로 만들고 복사한다. <폴더>는 지금 폴더 기준, <기준>이 없으면 지금 HEAD
    copy [<폴더>]                     # 있는 워크트리에 빠진 파일만 복사한다. <폴더>가 없으면 지금 워크트리
    check [<폴더>]                    # 원본과 견줘 같음 · 다름 · 없음(원본에는 있는데 여기 없음)을 낸다
종료 코드: 0 문제없다 · 1 check 는 다름이나 없음이 있다, new · copy 는 못 복사한 파일이 있다 · 2 git 이나 목록을 못 읽었다
    new 에서 git worktree add 가 실패하면 git 의 종료 코드다. 복사가 실패해도 만든 워크트리는 남긴다
"""
import argparse
import hashlib
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks" / "lib"))
import worktree_session as ws  # noqa: E402  워크트리 목록과 종류를 가리는 규칙을 같이 쓴다

LIST = ".worktreeinclude"
KINDS = {"main": "본 클론", "role": "역할 워크트리", "temp": "임시 워크트리", "phase": "phase 워크트리", None: "종류를 못 가림"}
SAME, DIFF, MISSING, LINK = "같음", "다름", "없음", "링크"


class Stop(Exception):
    """더 할 수 없다. 글에는 까닭의 종류만 담는다(파일 내용이나 다른 예외의 글을 담지 않는다)."""


def git(cwd, *args, given=None, ok=(0,)):
    """git 출력을 NUL 로 나눈 목록. git 의 오류 글은 옮기지 않는다."""
    data = "\0".join(given).encode("utf-8", "surrogateescape") if given is not None else b""
    try:
        r = subprocess.run(["git", "-C", cwd, *args], input=data, capture_output=True)
    except OSError:
        raise Stop("git 을 못 불렀다")
    if r.returncode not in ok:
        raise Stop(f"git {args[0]} 이 실패했다")
    return [x for x in r.stdout.decode("utf-8", "surrogateescape").split("\0") if x]


def ignored(root, names):
    """names 가운데 root 의 git 이 무시하는 것."""
    return set(git(root, "check-ignore", "-z", "--stdin", given=names, ok=(0, 1))) if names else set()


def matched(root, which, listfile):
    """목록에 맞는 파일. which 는 --others(추적하지 않는 것) 나 --cached(추적하는 것)다."""
    return git(root, "ls-files", "-z", which, "--ignored", f"--exclude-from={listfile}")


def origin(path, wts):
    """워크트리의 원본 → (종류, 원본 폴더, 못 찾아 본 클론으로 대신했나). 본 클론이면 원본은 None."""
    kind, main = ws.worktree_kind(path, wts), wts[0][0]
    if kind == "main":
        return kind, None, False
    if kind == "role":
        return kind, main, False
    found = []
    if kind == "phase":
        parent = dict(wts)[path].rpartition(ws.PHASE_SEP)[0]
        found = [p for p, b in wts if b == parent and p != path]
    elif kind == "temp":
        head = os.path.basename(main) + "-"
        rest = os.path.basename(path)[len(head):]
        role = head + rest[:rest.index("-tmp-", 1)]
        found = [p for p, _ in wts[1:] if os.path.basename(p) == role]
    found = [p for p in found if os.path.isdir(p)]
    return (kind, found[0], False) if found else (kind, main, True)


def patterns(listfile):
    """목록의 무늬 줄. 빈 줄 · 주석 · 빼는 줄(!)은 뺀다."""
    with open(listfile, encoding="utf-8", errors="surrogateescape") as f:
        lines = [x if x.endswith("\\ ") else x.rstrip(" ") for x in f.read().split("\n")]  # 읽을 때 줄 끝은 \n 하나로 맞춰진다
    return [x for x in lines if x and x[0] not in "#!"]


def pick(source, listfile):
    """원본에서 → (복사할 파일들, 목록에 맞지만 뺀 것 [(까닭, 파일 이름)])."""
    files, notes = [], []
    others = [f for f in matched(source, "--others", listfile) if not f.endswith("/")]  # / 로 끝나면 안에 든 다른 레포다
    ign = ignored(source, others)
    for f in others:
        mode = os.lstat(os.path.join(source, f)).st_mode
        if stat.S_ISLNK(mode):
            notes.append(("링크", f))
        elif f not in ign:
            notes.append(("git 이 무시하지 않는 파일", f))
        elif not stat.S_ISREG(mode):
            notes.append(("보통 파일이 아님", f))
        else:
            files.append(f)
    return sorted(files), notes


def remarks(source, listfile):
    """목록에서 더 알릴 것 [(까닭, 파일 이름이나 무늬 줄)]. 무늬 줄마다 원본을 훑어서 느리다. 복사할 때만 부른다."""
    notes = [("git 이 추적하는 파일", f) for f in sorted(set(matched(source, "--cached", listfile)))]
    for p in patterns(listfile):
        if p.startswith("~") or ".." in p.split("/"):
            notes.append(("레포 밖을 가리키는 줄", p))
        elif not git(source, "ls-files", "-z", "--others", "--cached", "--ignored", f"--exclude={p}"):
            outside = p.startswith("/") and os.path.lexists(p)
            notes.append(("레포 밖을 가리키는 줄" if outside else "아무 파일에도 안 맞는 무늬", p))
    return notes


def opened(path):
    """링크를 따라가지 않고 읽기로 연다."""
    return os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb")


def digest(path):
    h = hashlib.sha256()
    with opened(path) as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.digest()


def state(source, dest, name):
    """원본과 견준 결과: 같음 · 다름 · 없음. 받는 자리나 그 위 폴더가 링크면 읽지 않고 링크다."""
    path, parts = dest, name.split("/")
    for i, part in enumerate(parts):
        path = os.path.join(path, part)
        try:
            mode = os.lstat(path).st_mode
        except (FileNotFoundError, NotADirectoryError):
            return MISSING
        if stat.S_ISLNK(mode):
            return LINK
        if i == len(parts) - 1 and not stat.S_ISREG(mode):
            return DIFF
    return SAME if digest(os.path.join(source, name)) == digest(path) else DIFF


def copy_one(source, dest, name):
    """빠진 파일 하나를 원본의 권한 그대로 복사한다. 실패하면 까닭의 종류, 됐으면 None."""
    target = os.path.join(dest, name)
    try:
        src = opened(os.path.join(source, name))
    except OSError:
        return "원본을 못 읽음"
    with src:
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            # 있는 파일이면 실패한다(덮어쓰지 않는다). 다 쓸 때까지는 나만 읽는다
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        except OSError:
            return "새 파일을 못 만듦"
        try:
            with os.fdopen(fd, "wb") as out:
                shutil.copyfileobj(src, out)
                os.fchmod(out.fileno(), stat.S_IMODE(os.fstat(src.fileno()).st_mode))
        except OSError:
            os.unlink(target)  # 쓰다 만 파일을 남기면 다음 copy 가 있는 파일로 본다
            return "복사하다 실패함"
    return None


def include_list(main):
    """본 클론의 목록 파일 경로. 없으면 None."""
    path = os.path.join(main, LIST)
    if os.path.islink(path):
        raise Stop(f"본 클론의 {LIST} 이 링크다. 링크는 읽지 않는다")
    return path if os.path.isfile(path) else None


def compare(path, wts):
    """워크트리 하나를 원본과 견준다 → {파일 이름: 같음 · 다름 · 없음}. 본 클론이거나 목록이 없으면 None. 현황도 이것을 부른다."""
    source, listfile = origin(path, wts)[1], include_list(wts[0][0])
    if source is None or listfile is None:
        return None
    out = {}
    for f in pick(source, listfile)[0]:
        try:
            s = state(source, path, f)
        except OSError:
            s = DIFF  # 못 읽으면 같다고 말할 수 없다
        out[f] = DIFF if s == LINK else s
    return out


def fill(path, wts):
    """빠진 파일을 복사하고 결과를 낸다. 못 복사한 것이 있으면 1."""
    source, listfile = origin(path, wts)[1], include_list(wts[0][0])
    files, notes = pick(source, listfile)
    notes += remarks(source, listfile)
    tracked, failed = set(matched(path, "--cached", listfile)), []
    for f in files:
        try:
            s = state(source, path, f)
        except OSError:
            failed.append(("못 읽어 견주지 못함", f))
            continue
        if s == LINK:
            notes.append(("받는 자리가 링크", f))
        elif s != MISSING:
            print(f"{s}  {f}" + ("  (있는 파일이라 덮어쓰지 않았다)" if s == DIFF else ""))
        elif f in tracked:
            notes.append(("받는 쪽 git 이 추적하는 파일", f))
        elif not ignored(path, [f]):
            notes.append(("받는 쪽 git 이 무시하지 않는 파일", f))
        else:
            why = copy_one(source, path, f)
            if why:
                failed.append((why, f))
            else:
                print(f"복사함  {f}")
    for why, name in notes:
        print(f"복사하지 않음  {name}  ({why})")
    for why, name in failed:
        print(f"✗ 못 복사함  {name}  ({why})", file=sys.stderr)
    return 1 if failed else 0


def check(path, wts):
    result = compare(path, wts)
    for f, s in result.items():
        print(f"{s}  {f}")
    if not result:
        print("원본에 견줄 환경 파일이 없다")
    if MISSING in result.values():
        print("빠진 파일은 copy 로 채운다. copy 가 복사하지 않고 까닭을 내면 그 까닭을 알린다")
    if DIFF in result.values():
        print("다른 파일은 덮어쓰지 않는다. 일부러 다르게 둔 값인지 보고 정한다")
    return 1 if set(result.values()) - {SAME} else 0


def here(folder):
    """폴더가 든 워크트리의 최상위 실제 경로."""
    try:
        r = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"], capture_output=True)
    except OSError:
        raise Stop("git 을 못 불렀다")
    top = os.fsdecode(r.stdout).rstrip("\n")
    if r.returncode != 0 or not top:
        raise Stop("git 워크트리가 아니다")
    return os.path.realpath(top)


def run(path, act):
    """종류와 원본을 한 줄로 내고 act(fill 이나 check)를 돌린다."""
    wts = ws.worktrees(path)
    if path not in dict(wts):
        raise Stop("워크트리 목록에서 이 폴더를 못 찾았다")
    kind, source, instead = origin(path, wts)
    if source is None:
        print("본 클론이다. 원본이라 견주거나 복사할 것이 없다")
        return 0
    print(f"종류: {KINDS[kind]} · 원본: {source}" + (" (맞는 원본을 못 찾아 본 클론을 원본으로 썼다)" if instead else ""))
    if include_list(wts[0][0]) is None:
        print(f"본 클론에 {LIST} 이 없다. 견주거나 복사할 것이 없다")
        return 0
    return act(path, wts)


def new(folder, branch, base):
    # 환경 파일은 git 이 끝난 뒤에만 읽는다. 그래서 git 의 오류 글을 그대로 보여도 값이 섞이지 않는다
    cmd = ["git", "worktree", "add", "-b", branch, "--", folder] + ([base] if base else [])
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True)
    except OSError:
        raise Stop("git 을 못 불렀다")
    if r.returncode != 0:
        sys.stderr.write(r.stderr.decode("utf-8", "backslashreplace"))
        print("✗ git worktree add 가 실패했다. 환경 파일은 복사하지 않았다. 워크트리가 만들어져 있으면 copy 로 채운다", file=sys.stderr)
        return r.returncode
    path = os.path.realpath(folder)
    print(f"만들었다: {path} · 브랜치 {branch}")
    try:
        rc = run(path, fill)
    except (Stop, OSError):
        print("✗ 워크트리는 만들었는데 환경 파일을 복사하지 못했다. 워크트리는 남겨 두었다", file=sys.stderr)
        raise
    if rc:
        print("워크트리는 남겨 두었다. 까닭을 고친 뒤 copy 로 다시 한다", file=sys.stderr)
    return rc


def main():
    for out in (sys.stdout, sys.stderr):
        out.reconfigure(errors="backslashreplace")
    ap = argparse.ArgumentParser(description="워크트리의 환경 파일을 복사하고 견준다")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new", help="워크트리를 만들고 환경 파일을 복사한다")
    p.add_argument("folder", metavar="폴더")
    p.add_argument("branch", metavar="새 브랜치")
    p.add_argument("base", metavar="기준", nargs="?")
    for name, text in (("copy", "빠진 환경 파일만 복사한다"), ("check", "환경 파일을 원본과 견준다")):
        sub.add_parser(name, help=text).add_argument("folder", metavar="폴더", nargs="?", default=".")
    a = ap.parse_args()
    if a.cmd == "new":
        return new(a.folder, a.branch, a.base)
    return run(here(a.folder), fill if a.cmd == "copy" else check)


if __name__ == "__main__":
    try:
        rc = main()
    except Stop as e:
        print(f"✗ {e}", file=sys.stderr)
        rc = 2
    except Exception as e:  # 예외의 글에는 파일 내용이 섞일 수 있어 종류만 낸다
        print(f"✗ 멈췄다({type(e).__name__})", file=sys.stderr)
        rc = 2
    sys.exit(rc)
