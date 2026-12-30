#!/usr/bin/env python3
"""트랙 파일을 읽고 쓰고 지운다(하네스 레포 ADR-138). 파일의 꼴을 아는 파이썬은 여기 한 곳이다.

자리: 작업 폴더의 git 폴더 아래 claude-harness/track. 단계 파일(stage_file.py) 옆이고, 워크트리마다 다르고 커밋되지 않는다.
꼴: 한 줄 `<트랙>\\n`. 트랙은 지휘가 연 트랙의 이름이다. 줄 끝이 없거나 줄이 더 있으면 꼴이 다른 것이다.
  셸 쪽에서 읽는 곳은 hook-log.sh 의 hook_place 다. 두 답이 같아야 한다.
배경: 브랜치로만 묶으면 PR 이 여럿인 작업의 기록이 갈라진다. 단계를 지우거나 브랜치를 바꿔도 이름이 남게 단계 파일과 따로 둔다.
틀리면: 기록의 트랙만 틀린다. 못 읽거나 못 써도 예외를 내지 않고, 부른 쪽의 판정과 종료 코드는 그대로다.
링크: stage_file.py 와 같다. 파일이 링크면 안 읽고, 폴더가 링크면 읽지도 쓰지도 지우지도 않는다.
"""
import os
import re
import stat
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage_file  # noqa: E402

UNKNOWN = "모름"   # 지휘가 연 트랙이 아니거나 이름을 믿을 수 없다
NAME = re.compile(r"[a-z0-9][a-z0-9-]*")


def is_name(text):
    return isinstance(text, str) and NAME.fullmatch(text) is not None


def read(folder):
    """이 작업 폴더의 트랙 이름. 없거나 믿을 수 없거나 브랜치가 없는 상태면 「모름」."""
    path = stage_file._place(folder, "track")
    try:
        if path is None or not stat.S_ISREG(os.lstat(path).st_mode):
            return UNKNOWN
        with open(path, "rb") as f:
            text = f.read().decode("utf-8", "surrogateescape")
    except (OSError, ValueError):
        return UNKNOWN
    if not text.endswith("\n") or not is_name(text[:-1]) or not stage_file._branch(folder):
        return UNKNOWN
    return text[:-1]


def name_of(folder, full):
    """`<레포>-<트랙>` 에서 앞을 뗀 이름. 앞이 이 레포의 이름이 아니거나 뗀 글이 이름의 꼴이 아니면 None."""
    out = stage_file._git(folder, "rev-parse", "--path-format=absolute", "--git-common-dir", "--show-toplevel")
    lines = out.split("\n") if out else []
    if len(lines) != 2 or not isinstance(full, str):
        return None
    common, top = lines
    # 본 클론의 이름. hook-log.sh 의 HOOK_MAIN 과 같은 법이다
    repos = [os.path.basename(os.path.dirname(common) if os.path.basename(common) == ".git" else top)]
    url = stage_file._git(folder, "config", "--get", "remote.origin.url")
    if url:
        repo = re.split(r"[/:]", url.rstrip("/"))[-1]
        repos.append(repo[:-len(".git")] if repo.endswith(".git") else repo)
    heads = [repo + "-" for repo in repos if repo and full.startswith(repo + "-")]
    track = full[len(max(heads, key=len)):] if heads else ""
    return track if is_name(track) else None


def write(folder, track):
    """트랙 이름을 적는다. 적었으면 True. 브랜치는 보지 않는다."""
    path = stage_file._place(folder, "track") if is_name(track) else None
    return path is not None and stage_file._replace(path, track + "\n")


def clear(folder):
    """트랙 파일을 지운다. 지웠거나 원래 없으면 True."""
    return stage_file._remove(stage_file._place(folder, "track"))
