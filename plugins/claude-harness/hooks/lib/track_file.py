#!/usr/bin/env python3
"""트랙 파일을 읽고 쓰고 지운다(하네스 레포 ADR-138). 파일의 꼴을 아는 파이썬은 여기 한 곳이다.

자리: 작업 폴더의 git 폴더 아래 claude-harness/track. 단계 파일(stage_file.py) 옆이고, 워크트리마다 다르고 커밋되지 않는다.
꼴: 한 줄 `<트랙>\\n`. 트랙은 지휘가 연 트랙의 이름이다. 줄 끝이 없거나 줄이 더 있으면 꼴이 다른 것이다.
  셸 쪽에서 읽는 곳은 hook-log.sh 의 hook_place 다. 두 답이 같아야 한다.
배경: 브랜치로만 묶으면 PR 이 여럿인 작업의 기록이 갈라진다. 단계를 지우거나 브랜치를 바꿔도 이름이 남게 단계 파일과 따로 둔다.
틀리면: 기록의 트랙만 틀린다. 못 읽거나 못 써도 예외를 내지 않고, 부른 쪽의 판정과 종료 코드는 그대로다.
링크: stage_file.py 와 같다. 파일이 링크면 안 읽고, 폴더가 링크면 읽지도 쓰지도 지우지도 않는다.

부르는 법(scripts/session_open.py 가 낸 줄이 부른다):
  python3 track_file.py open <폴더> <레포>-<트랙>   앞 이름을 표준 출력에 내고(없으면 빈 줄) 새 이름을 적는다. 적었으면 종료 0
      못 적었으면 앞 이름을 지우고 까닭 한 줄을 표준 오류에 내고 종료 1. 앞 이름이 남으면 새 트랙의 기록이 앞 트랙의 것이 된다
  python3 track_file.py back <폴더> <앞 이름>       앞 이름으로 되돌린다. 빈 글이면 지운다. 못 되돌리면 표준 오류에 한 줄을 내고 종료 1
"""
import os
import re
import stat
import sys

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_file  # noqa: E402

UNKNOWN = "모름"   # 지휘가 연 트랙이 아니거나 이름을 믿을 수 없다
NAME = re.compile(r"[a-z0-9][a-z0-9-]*")


def is_name(text):
    return isinstance(text, str) and NAME.fullmatch(text) is not None


def name_at(path):
    """그 자리의 트랙 이름. 없거나 믿을 수 없으면 「모름」. git 을 부르지 않는다. 브랜치가 있는지는 부른 쪽이 본다."""
    try:
        if path is None or not stat.S_ISREG(os.lstat(path).st_mode):
            return UNKNOWN
        with open(path, "rb") as f:
            text = f.read().decode("utf-8", "surrogateescape")
    except (OSError, ValueError):
        return UNKNOWN
    return text[:-1] if text.endswith("\n") and is_name(text[:-1]) else UNKNOWN


def read(folder):
    """이 작업 폴더의 트랙 이름. 없거나 믿을 수 없거나 브랜치가 없는 상태면 「모름」."""
    track = name_at(stage_file._place(folder, "track"))
    return track if track == UNKNOWN or stage_file._branch(folder) else UNKNOWN


def after_repo(folder, full):
    """`<레포>-…` 에서 앞을 뗀 글. 앞이 이 레포의 이름(본 클론의 폴더 이름 · 원격 레포 이름)이 아니면 None. 둘 다 맞으면 긴 쪽을 뗀다."""
    repos = [stage_file.repo_name(folder)]
    if repos[0] is None or not isinstance(full, str):
        return None
    url = stage_file._git(folder, "config", "--get", "remote.origin.url")
    if url:
        repo = re.split(r"[/:]", url.rstrip("/"))[-1]
        repos.append(repo[:-len(".git")] if repo.endswith(".git") else repo)
    heads = [repo + "-" for repo in repos if repo and full.startswith(repo + "-")]
    return full[len(max(heads, key=len)):] if heads else None


def name_of(folder, full):
    """`<레포>-<트랙>` 의 트랙 이름. 앞이 이 레포의 이름이 아니거나 뗀 글이 이름의 꼴이 아니면 None."""
    track = after_repo(folder, full)
    return track if is_name(track) else None


def write(folder, track):
    """트랙 이름을 적는다. 적었으면 True. 브랜치는 보지 않는다."""
    path = stage_file._place(folder, "track") if is_name(track) else None
    return path is not None and stage_file._replace(path, track + "\n")


def clear(folder):
    """트랙 파일을 지운다. 지웠거나 원래 없으면 True."""
    return stage_file._remove(stage_file._place(folder, "track"))


def _open(folder, full):
    path = stage_file._place(folder, "track")
    before = name_at(path)
    print("" if before == UNKNOWN else before)
    track = name_of(folder, full)
    if track and write(folder, track):
        return 0
    why = ("이 폴더에는 트랙 파일을 둘 수 없다" if path is None else
           "파일에 못 썼다" if track else "이름이 <이 레포의 이름>-<트랙> 꼴이 아니다")
    clear(folder)
    left = "기록의 트랙은 「모름」이 된다" if name_at(path) == UNKNOWN else f"앞 이름도 못 지워서 기록에 앞 트랙({before})이 남는다"
    print(f"track_file: 트랙 이름을 못 적었다. {why}. {left}", file=sys.stderr)
    return 1


def _back(folder, before):
    write(folder, before) if before else clear(folder)
    if name_at(stage_file._place(folder, "track")) == (before or UNKNOWN):
        return 0
    print("track_file: 트랙 이름을 앞의 것으로 못 되돌렸다", file=sys.stderr)
    return 1


if __name__ == "__main__":
    calls = {"open": _open, "back": _back}
    if len(sys.argv) != 4 or sys.argv[1] not in calls:
        print("쓰는 법: track_file.py open <폴더> <레포>-<트랙> | back <폴더> <앞 이름>", file=sys.stderr)
        sys.exit(2)
    sys.exit(calls[sys.argv[1]](*sys.argv[2:]))
