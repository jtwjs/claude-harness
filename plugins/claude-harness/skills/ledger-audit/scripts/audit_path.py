#!/usr/bin/env python3
"""ledger-audit 결과 파일 경로 — 세션이 경로를 짓지 않고 이 스크립트가 낸다 (하네스 레포 ADR-056 D2 · D4).

저장 폴더: 둘째 인자. 없으면 ~/.local/share/claude-harness/ledger-audit
대상 레포 안(레포 자신 포함)이거나 세컨드브레인 안이면 폴더도 만들지 않고 경로를 내지 않는다.
대상 레포가 git 안이면 「안」 판정은 git 최상위 기준이다(하위 폴더를 줘도 같은 레포의 옆 폴더를 막는다).
세컨드브레인 판정 · 같은 폴더 판정 · 빈 이름 찾기는 explain 의 learn_path.py 함수를 쓴다.
낸 경로에 빈 파일을 만들어 자리를 잡는다. 쓰기 전에 나란히 부른 다른 실행이 같은 경로를 받지 않게 하려는 것이다.
있던 파일을 덮지 않게 같은 이름이 있으면 -2 부터 붙인다. 있던 파일은 열지도 덮지도 않는다.

Usage:
    audit_path.py <대상 레포> [<저장 폴더>]   # 자리를 잡은 새 빈 결과 파일 절대 경로 한 줄

stdout 에는 경로만, 이유 한 줄은 stderr 에 쓴다.
Exit: 0 성공 · 1 대상 레포 안 / 세컨드브레인 안 / 폴더 · 파일을 만들 수 없음 · 2 사용법 오류 / 대상 레포가 폴더가 아님
"""
import datetime
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "explain" / "scripts"))
from learn_path import _first_free, _second_brain, _under  # noqa: E402


def _say(msg: str) -> None:
    print(f"audit_path: {msg}", file=sys.stderr)


def _resolve(p: str) -> Path:
    return Path(os.path.expanduser(p)).resolve()


def _repo_root(repo: Path) -> Path:
    """git 안이면 git 최상위(실제 경로), 아니면 받은 대상 레포."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return repo
    top = r.stdout.strip()
    return _resolve(top) if r.returncode == 0 and top else repo


def _claim(folder: Path, stem: str) -> Path:
    """빈 파일을 배타적으로 만들어 자리를 잡는다. 이미 있으면 다음 빈 이름으로 다시."""
    while True:
        p = _first_free(folder, stem, ".md")
        try:
            with open(p, "x"):
                return p
        except FileExistsError:
            continue


def main(argv) -> int:
    if len(argv) not in (1, 2):
        _say("사용법: audit_path.py <대상 레포> [<저장 폴더>]")
        return 2
    repo = _resolve(argv[0])
    if not repo.is_dir():
        _say(f"대상 레포가 폴더가 아니다: {argv[0]}")
        return 2
    if len(argv) == 2:
        folder = _resolve(argv[1])
    else:
        folder = (Path.home() / ".local" / "share" / "claude-harness" / "ledger-audit").resolve()

    root = _repo_root(repo)
    if _under(folder, root):
        _say(f"저장 폴더({folder})가 대상 레포({root}) 안이다 — 경로를 내지 않는다")
        return 1
    sb = _second_brain()
    if sb is not None and _under(folder, sb):
        _say(f"저장 폴더({folder})가 세컨드브레인 안이다 — 경로를 내지 않는다")
        return 1

    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        _say(f"폴더를 만들 수 없다({folder}): {e}")
        return 1
    try:
        p = _claim(folder, f"{datetime.date.today():%Y-%m-%d}-{repo.name}")
    except OSError as e:
        _say(f"결과 파일을 만들 수 없다({folder}): {e}")
        return 1
    print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
