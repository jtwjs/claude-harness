#!/usr/bin/env python3
"""단계 파일을 읽고 쓰고 지운다(하네스 레포 ADR-137). 파일의 꼴을 아는 파이썬은 여기 한 곳이다.

자리: 작업 폴더의 git 폴더 아래 claude-harness/stage. 워크트리마다 다르고 커밋되지 않는다.
꼴: 한 줄 `<브랜치>\\t<단계>\\t<어떻게>\\n`. 줄 끝이 없거나 줄이 더 있으면 꼴이 다른 것이다.
  칸이 셋보다 많으면 앞 세 칸만 읽는다. 나중에 칸을 더해도 옛 판으로 열린 세션이 읽는다.
  셸 쪽에서 읽는 곳은 hook-log.sh 의 hook_place 다. 두 답이 같아야 한다.
  어떻게: script(흐름의 스크립트) · command(명령 stage.py) · moved(호출을 보고 고침) · conflict(적힌 단계와 하는 일이 어긋나 보임)
배경: 훅 · 게이트의 기록에 단계가 없어, 어느 단계에서 어긋났는지 알 수 없었다.
틀리면: 기록의 단계만 틀린다. 못 읽거나 못 써도 예외를 내지 않고, 부른 쪽의 판정과 종료 코드는 그대로다.
링크: 파일이 링크면 안 읽고, 폴더가 링크면 읽지도 쓰지도 지우지도 않는다. 따라가면 레포 밖의 파일이 바뀌거나 새어 든다.

작업 기록: 단계를 적을 때 할 일과 이유도 work_log.py 로 한 줄 남긴다(ADR-138). 못 남겨도 단계는 적힌 것이다.

부르는 법: python3 stage_file.py write <폴더> <단계> <어떻게> [세션 번호] — 단계를 적었으면 종료 0, 아니면 1. 글은 내지 않는다.
"""
import os
import stat
import subprocess
import sys
import time

STAGES = ("설계", "계획", "구현", "리뷰", "회고", "마무리")
BYS = ("script", "command", "moved", "conflict")
UNKNOWN = "모름"      # 하네스가 깔린 레포인데 지금 브랜치의 단계가 적혀 있지 않다
OUTSIDE = "단계 밖"   # 하네스가 없는 레포이거나 git 레포 밖이다
GIT_TIMEOUT = 3       # git 호출 하나의 상한(초)
HEADS = "refs/heads/"


def _git(folder, *args):
    """git 출력. 실패하면 None. 이름에 UTF-8 이 아닌 글자가 있어도 그대로 되돌려 쓸 수 있게 푼다."""
    try:
        r = subprocess.run(["git", "-C", folder, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, timeout=GIT_TIMEOUT)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return r.stdout.decode("utf-8", "surrogateescape").rstrip("\n") if r.returncode == 0 else None


def _branch(folder):
    """지금 브랜치. 브랜치가 없는 상태면 None. --short 는 같은 이름의 태그가 있으면 앞에 heads/ 를 붙여서 쓰지 않는다."""
    ref = _git(folder, "symbolic-ref", "-q", "HEAD")
    return ref[len(HEADS):] if ref and ref.startswith(HEADS) else None


def _place(folder, name="stage"):
    """단계 파일의 자리. 트랙 파일(track_file.py)도 이 옆에 둔다. git 레포 밖이거나 claude-harness 폴더가 링크면 None."""
    git_dir = _git(folder, "rev-parse", "--absolute-git-dir")
    return _beside(git_dir, name) if git_dir else None


def _beside(git_dir, name):
    """git 폴더 안의 자리. claude-harness 폴더가 링크면 None."""
    home = os.path.join(git_dir, "claude-harness")
    return None if os.path.islink(home) else os.path.join(home, name)


def _cells(path):
    """단계 파일의 (브랜치, 단계, 어떻게). 없거나 꼴이 다르면 None. 지금 브랜치의 것인지는 부른 쪽이 본다."""
    try:
        if path is None or not stat.S_ISREG(os.lstat(path).st_mode):
            return None
        with open(path, "rb") as f:
            text = f.read().decode("utf-8", "surrogateescape")
    except (OSError, ValueError):
        return None
    if not text.endswith("\n") or text.count("\n") != 1:
        return None
    cells = text[:-1].split("\t")
    if len(cells) < 3:
        return None
    branch, stage, by = cells[:3]
    return (branch, stage, by) if stage in STAGES and by in BYS else None


def read(folder):
    """지금 브랜치의 (단계, 어떻게). 없거나 믿을 수 없으면 None."""
    cells = _cells(_place(folder))
    return cells[1:] if cells and cells[0] == _branch(folder) else None


def main_repo(common, top):
    """본 클론의 이름. 받는 것은 git 의 공통 폴더와 작업 폴더의 절대 경로다. hook-log.sh 의 HOOK_MAIN · rule_log.py 의 Repo 와 같은 법이다."""
    return os.path.basename(os.path.dirname(common) if os.path.basename(common) == ".git" else top)


def repo_name(folder):
    """이 폴더가 든 본 클론의 이름. git 레포 밖이면 None."""
    out = _git(folder, "rev-parse", "--path-format=absolute", "--git-common-dir", "--show-toplevel")
    places = out.split("\n") if out else []
    return main_repo(*places) if len(places) == 2 else None


def write(folder, stage, by, do=None, why=None, session=None):
    """지금 브랜치의 단계를 적는다. 적었으면 True. 브랜치나 단계가 바뀌었거나 할 일이나 이유를 받았으면 작업 기록에도 한 줄 남긴다."""
    if stage not in STAGES or by not in BYS:
        return False
    # 성공 뒤 훅이 이 길을 기다린다. 작업 기록에 쓸 값까지 한 번에 묻는다
    out = _git(folder, "rev-parse", "--path-format=absolute", "--absolute-git-dir", "--git-common-dir", "--show-toplevel")
    places, branch = out.split("\n") if out else [], _branch(folder)
    if len(places) != 3 or not branch:
        return False
    path = _beside(places[0], "stage")
    before = _cells(path)
    if path is None or not _replace(path, f"{branch}\t{stage}\t{by}\n"):
        return False
    if before is None or before[:2] != (branch, stage) or any(text and text.strip() for text in (do, why)):
        try:
            import track_file
            import work_log
            track = track_file.name_at(_beside(places[0], "track"))
            work_log.stage_row(main_repo(*places[1:]), branch, track, stage, by, do, why, session)
        except Exception:   # 단계는 이미 적었다. 작업 기록 때문에 답을 바꾸지 않는다
            pass
    return True


def _replace(path, line):
    """파일을 이 한 줄로 바꾼다. 바꿨으면 True. 읽는 쪽이 반만 쓴 줄을 보지 않게 임시 파일에 쓰고 이름을 바꾼다."""
    temp = None
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # tempfile 은 불러오는 데 10ms 넘게 걸린다. 성공 뒤 훅(stage-follow.sh)이 이 길을 기다린다
        name = f"{path}-{os.getpid()}-{time.time_ns()}"
        fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        temp = name
        with os.fdopen(fd, "wb") as f:
            f.write(line.encode("utf-8", "surrogateescape"))
        os.replace(temp, path)
        return True
    except (OSError, ValueError):
        if temp is not None:
            try:
                os.remove(temp)
            except OSError:
                pass
        return False


def clear(folder):
    """단계 파일을 지운다. 지웠거나 원래 없으면 True."""
    return _remove(_place(folder))


def _remove(path):
    """파일을 지운다. 지웠거나 원래 없으면 True. 자리가 None 이면 False."""
    if path is None:
        return False
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    except OSError:
        return False
    return True


def by_script(folder, stage):
    """흐름의 스크립트가 자기 단계를 적는다. 다시 돈 스크립트가 뒤 단계를 되돌리지 않게, 아래의 때에는 그대로 둔다."""
    current = read(folder)
    if current:
        now = current[0]
        if now in ("회고", "마무리") or (now == "리뷰" and stage == "구현"):
            return
        if now == stage:   # 다시 적으면 「어긋나 보임」 표시가 지워진다
            return
    write(folder, stage, "script")


if __name__ == "__main__":
    sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I 로 불리면 이 폴더가 빠져 있다
    args = sys.argv[1:]
    sys.exit(0 if len(args) in (4, 5) and args[0] == "write" and write(*args[1:4], session="".join(args[4:])) else 1)
