#!/usr/bin/env python3
"""고친 조각(git diff -U0의 덩어리 하나)을 뽑는다. 하나씩 되돌려 시험이 잡는지 보는 스크립트의 앞 절반이다.

지금 폴더의 레포를 본다. 작업 폴더의 파일은 바꾸지 않는다.

쓰는 법: python3 scripts/undo-check.py [<기준 커밋>]
  기준 커밋을 안 주면 기준 브랜치(origin/<이름>)와 갈라진 자리를 쓴다
종료 코드: 0 끝까지 돌았다 · 1 중간에 끊겼다 · 2 시작하지 못했다(까닭은 표준 오류)

못 잡는 것:
- 새로 쓴 블록 안의 안전장치. 블록째 되돌리면 다른 시험이 먼저 실패한다
- 처음부터 안 만든 안전장치. 되돌릴 조각이 없다
- 두 곳이 겹쳐 막는 것. 하나를 되돌려도 시험이 통과하지만 빈자리가 아니다
- 훅이 오류를 통째로 삼키는 곳. 깨진 코드가 「잡힘」으로 샐 수 있다
- 이름이 안 나오는 이어짐. 시험을 고를 때 놓친다
- yaml 문법. 표준 라이브러리로 읽지 못한다
"""
import os
import subprocess
import sys
from collections import Counter, namedtuple

BASE_BRANCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "plugins/claude-harness/scripts/base-branch.sh")
CODE_EXT = (".py", ".sh", ".yaml", ".yml", ".json")
TEST_PATHS = ("scripts/hook-scenes.py", "dotfiles/tests/")
# 경로로 가린다. 이름으로 가리면 버전 파일이 아닌 templates/.claude/harness.json도 빠진다.
VERSION_FILES = (".claude/harness.json", ".claude-plugin/marketplace.json",
                 "plugins/claude-harness/.claude-plugin/plugin.json")
# 사용자 git 설정이 덩어리를 합치거나 patch 꼴을 바꾸지 못하게 값을 다 적는다.
DIFF = ("-c", "core.quotePath=false", "diff", "-U0", "--no-renames", "--inter-hunk-context=0",
        "--diff-algorithm=myers", "--no-color", "--no-ext-diff", "--no-textconv",
        "--src-prefix=a/", "--dst-prefix=b/")

# old_line · new_line은 덩어리가 시작하는 줄 번호, patch는 이 조각만 든 patch 글
Piece = namedtuple("Piece", "path old_line new_line patch")


class CannotStart(Exception):
    """시작하지 못한 까닭. 종료 2가 된다."""


def git(cwd, *args, stdin=None):
    """(종료 코드, 출력, 오류). 줄바꿈 글자와 UTF-8이 아닌 바이트를 그대로 둔다."""
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                       input=None if stdin is None else stdin.encode("utf-8", "surrogateescape"))
    return (r.returncode, r.stdout.decode("utf-8", "surrogateescape"),
            r.stderr.decode("utf-8", "replace").strip())


def must_git(cwd, *args):
    code, out, err = git(cwd, *args)
    if code:
        raise CannotStart(f"git이 실패함: {err or f'종료 {code}'}")
    return out


def find_root():
    code, out, _ = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if code:
        raise CannotStart("지금 폴더가 git 레포가 아니다")
    return out.removesuffix("\n")


def find_base(root, arg):
    if arg:
        code, out, _ = git(root, "rev-parse", "--verify", "--quiet", "--end-of-options", arg + "^{commit}")
        if code:
            raise CannotStart(f"기준 커밋을 못 찾음: {arg}")
        return out.strip()
    r = subprocess.run(["bash", BASE_BRANCH, root], capture_output=True, text=True)
    if r.returncode:
        raise CannotStart(r.stderr.strip() or "기준 브랜치를 못 정함")
    ref = "origin/" + r.stdout.strip()
    code, out, _ = git(root, "merge-base", ref, "HEAD")
    if code:
        raise CannotStart(f"{ref}와 갈라진 자리를 못 찾음. 기준 커밋을 직접 준다")
    return out.strip()


def check_clean(root):
    out = must_git(root, "--no-optional-locks", "status", "--porcelain", "-z", "--no-renames",
                   "--untracked-files=all")
    dirty = [e for e in out.split("\0") if e]
    if dirty:
        raise CannotStart("커밋하지 않은 변경이나 추적하지 않는 파일이 있다. 커밋하거나 치운 뒤 돌린다\n"
                          + "\n".join("  " + e for e in dirty))


def changed_files(root, base):
    """바뀐 파일마다 (옛 권한, 새 권한, 옛 blob, 새 blob, 상태, 경로)."""
    out = must_git(root, "diff", "--raw", "-z", "--no-abbrev", "--no-renames", base, "HEAD")
    parts = out.split("\0")
    return [(*meta.lstrip(":").split(" "), path) for meta, path in zip(parts[::2], parts[1::2])]


def is_target(path):
    return path.endswith(CODE_EXT) and not path.startswith(TEST_PATHS) and path not in VERSION_FILES


def split_hunks(path, diff):
    """파일 하나의 diff를 덩어리마다 patch 하나로 나눈다."""
    lines = diff.split("\n")  # splitlines는 \r · \f에서도 끊어 patch를 깨뜨린다
    starts = [i for i, ln in enumerate(lines) if ln.startswith("@@ ")]
    if not starts:
        return []
    # 권한 줄은 뺀다. 남기면 조각을 되돌릴 때 권한도 같이 돌아간다.
    head = [ln for ln in lines[:starts[0]] if not ln.startswith(("old mode ", "new mode ", "index "))]
    found = []
    for start, end in zip(starts, starts[1:] + [len(lines) - 1]):  # 맨 끝은 마지막 줄바꿈 뒤의 빈 글이다
        mark, old, new, rest = lines[start].split(" ", 3)
        old_line, new_line = int(old[1:].split(",")[0]), int(new[1:].split(",")[0])
        # git apply -R은 옛 줄 번호를 되돌릴 자리로 쓴다. 이 조각만 되돌리면 앞 조각이 민 만큼 어긋나, 오류 없이
        # 다른 줄에 되돌린다. 그래서 옛 줄 번호를 지금 파일의 자리로 바꾼다. 새 파일(-0,0)은 그대로 둔다.
        if old != "-0,0":
            here = new_line + 1 if new.endswith(",0") else new_line
            old = f"-{here}" + old[len(str(old_line)) + 1:]
        header = " ".join((mark, old, new, rest))
        found.append(Piece(path, old_line, new_line, "\n".join([*head, header, *lines[start + 1:end]]) + "\n"))
    return found


def pieces(root, base):
    """(조각 목록, 안 본 파일 목록). 바뀐 파일은 둘 가운데 한 곳에 꼭 나온다."""
    files = changed_files(root, base)
    removed = Counter(old for _, _, old, _, status, _ in files if status == "D")
    found, unseen = [], []
    for old_mode, new_mode, old, new, status, path in files:
        renamed = status == "A" and removed[new] > 0
        if renamed:
            removed[new] -= 1
        regular = new_mode.startswith("100") and (status == "A" or old_mode.startswith("100"))
        hunks = []
        if regular and not renamed and old != new and is_target(path):
            hunks = split_hunks(path, must_git(root, *DIFF, base, "HEAD", "--", ":(top,literal)" + path))
        found += hunks
        if not hunks:
            unseen.append(path)
    if not found:
        raise CannotStart("바뀐 조각이 0개다" + "".join(f"\n  안 본 파일: {p}" for p in unseen))
    return found, unseen


def undo(copy, piece):
    """사본에서 이 조각만 되돌린다. 되돌렸으면 빈 글, 못 되돌렸으면 까닭."""
    code, _, err = git(copy, "apply", "-R", "--unidiff-zero", "--whitespace=nowarn", "-", stdin=piece.patch)
    return "" if code == 0 else f"되돌리지 못함: {err or f'종료 {code}'}"


def main(argv):
    if len(argv) > 1 or any(a.startswith("-") for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        root = find_root()
        base = find_base(root, argv[0] if argv else "")
        check_clean(root)
        found, unseen = pieces(root, base)
    except CannotStart as e:
        print(f"시작하지 못함: {e}", file=sys.stderr)
        return 2
    print(f"조각 {len(found)}개")
    if unseen:
        print("\n안 본 파일")
        for path in unseen:
            print(f"- {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
