#!/usr/bin/env python3
"""지휘 자리 연결 검사(links) · 레포의 허브 확인(hub). 파일을 쓰지 않는다. 하네스 레포 ADR-029.

Usage:
    seat_check.py links [<폴더>]   # 폴더 기본값은 지금 폴더. 보드를 한 번 실행한다(훅은 실패를 가린다)
                                   # 0 이상 없음 · 건너뜀   1 ⚠️ 있음   2 인자 오류
    seat_check.py hub <레포 폴더>   # 0 있음 · 건너뜀   1 없음   2 확인 못 함

    보드 제한 시간은 CLAUDE_SEAT_BOARD_TIMEOUT(초, 기본 15). 허브의 위치 · 내용 · 다른 레포의 값은 출력하지 않는다.
"""
import contextlib
import os
import re
import signal
import subprocess
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seat_setup as setup  # noqa: E402  설정 · 연결 목록을 읽고 비교하는 함수
from seat_setup import Stop, conductor  # noqa: E402

REINSTALL = "harness-init 지휘 자리 모드를 다시 돌린다"
GITHUB = re.compile(r"(?:^|[/@])github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", re.I)


def one_line(e) -> str:
    return " ".join(str(e).splitlines())


def skip(why: str) -> int:
    print(f"건너뜀: {why}")
    return 0


def config_or_skip():
    """(설정, 건너뛸 이유). 둘 중 하나만 있다."""
    try:
        doc = setup.load_config()
    except (Stop, OSError) as e:
        return None, f"지휘 설정을 읽을 수 없다 — {one_line(e)}"
    if doc.raw is None:
        return None, "지휘 설정이 없다"
    return doc.data, None


def brain_path(cfg: dict) -> Optional[Path]:
    raw = cfg["secondBrain"].get("path", "")
    path = setup.absolute(raw) if raw.strip() else None
    return path if path and os.path.isdir(path) else None


# ── links ──

def board_timeout() -> float:
    try:
        seconds = float(os.environ.get("CLAUDE_SEAT_BOARD_TIMEOUT", ""))
    except ValueError:
        return setup.BOARD_TIMEOUT
    return seconds if 0 < seconds < float("inf") else setup.BOARD_TIMEOUT


def run_board(board: Path, seat: Path) -> Optional[str]:
    """훅과 같은 명령으로 한 번 돌린다(`|| true` 만 뺀다). 문제가 없으면 None. 출력은 버린다."""
    limit = board_timeout()
    quiet = subprocess.DEVNULL
    proc = subprocess.Popen(setup.board_command(board), shell=True, cwd=seat, stdin=quiet, stdout=quiet, stderr=quiet,
                            env={**os.environ, "CLAUDE_PROJECT_DIR": str(seat)}, start_new_session=True)
    try:
        code = proc.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        return f"보드가 {limit:g}초 안에 끝나지 않는다"
    finally:
        if proc.poll() is None:  # 따로 묶은 프로세스 묶음이라 자식까지 같이 끝난다
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
    return f"보드가 실패한다(종료 {code})" if code else None


def links(folder: Path) -> int:
    if not folder.is_dir():
        raise Stop(f"폴더가 없다: {folder}")
    cfg, why = config_or_skip()
    if cfg is None:
        return skip(why)
    if not conductor.is_seat(folder):
        return skip("이 폴더는 지휘 자리가 아니다")
    if "secondBrain" not in cfg:
        return skip("설정에 secondBrain 칸이 없다")
    seat = conductor.seat()
    warned = False

    def report(key, value, problem=None):
        """problem 은 (무엇이 끊겼나, 고칠 방법). 없으면 이상 없음."""
        nonlocal warned
        if problem:
            warned = True
            print(f"⚠️ {key}: {value} — {problem[0]}. 고칠 방법: {problem[1]}")
        else:
            print(f"✅ {key}: {value}")

    raw = cfg["secondBrain"].get("path", "")
    brain = brain_path(cfg)
    if brain is None:
        report("secondBrain.path", raw, ("그 폴더가 없다", f"세컨드브레인을 clone 하거나, 옮겼으면 새 경로로 {REINSTALL}"))
        return 1
    report("secondBrain.path", raw)
    try:
        manifest = setup.load_manifest(brain).data
    except (Stop, OSError) as e:
        report("연결 목록", brain / setup.MANIFEST, (one_line(e), "세컨드브레인에서 그 파일을 고친다"))
        return 1
    report("연결 목록", brain / setup.MANIFEST)

    claude, settings = seat / "CLAUDE.md", {}
    found, claude_error, settings_error = [], None, None
    try:
        found = setup.import_links(claude, setup.decode(claude, setup.read_bytes(claude) or b""))
    except (Stop, OSError) as e:
        claude_error = (one_line(e), "그 파일을 고친다")
    try:
        settings = setup.load_settings(seat).data
    except (Stop, OSError) as e:
        settings_error = (one_line(e), "그 파일을 고친다")

    def check(key, value):
        problem = setup.target_problem(brain, key, value)
        if problem:
            return problem, f"연결 목록의 {key} 값이나 세컨드브레인의 그 자리를 고친 뒤 {REINSTALL}"
        dest = setup.target(brain, value)
        if key == "imports":
            if claude_error or any(setup.same(dest, link) for _, link in found):
                return claude_error
            return "CLAUDE.md 에서 이 문서를 가져오지 않는다", REINSTALL
        if key == "skills":
            slot = setup.skills_dir(seat) / dest.name
            if setup.same(slot, dest):
                return None
            if os.path.lexists(slot):
                return f"스킬 링크 자리에 다른 것이 있다: {slot}", f"그 자리를 확인해 옮긴 뒤 {REINSTALL}"
            return "스킬 링크가 없다", REINSTALL
        if key == "board":
            if settings_error:
                return settings_error
            if not setup.has_board(settings, seat, dest):
                return "보드를 돌리는 SessionStart 훅이 없다", REINSTALL
            failed = run_board(dest, seat)
            return (failed, "지휘 폴더에서 보드를 직접 돌려 원인을 본다") if failed else None
        return None

    for key in setup.KEYS:
        if key not in manifest:
            print(f"연결 안 함: {key}")
        for value in setup.values(manifest, key):
            report(key, value, check(key, value))
    try:
        for kind, path in setup.leftovers(seat, manifest, brain, [brain], found, settings):
            print(f"알림: 연결 목록에 없는 {kind}이(가) 남아 있다: {path}")
    except OSError as e:
        print(f"알림: 남은 연결을 다 보지 못했다 — {one_line(e)}")
    return 1 if warned else 0


# ── hub ──

def front_repos(path: str) -> list:
    """맨 위 설정(frontmatter)의 repo 값. 닫는 --- 가 없으면 맨 위 설정이 없는 것이다."""
    found = []
    with open(path, encoding="utf-8-sig") as f:
        if f.readline().rstrip() != "---":
            return []
        for line in f:
            if line.rstrip() == "---":
                return found
            m = re.match(r"repo:\s+(.*)", line)
            if m:
                quoted = re.fullmatch(r"""(["'])(.*?)\1\s*(?:#.*)?""", m[1])
                found.append(quoted[2] if quoted else re.sub(r"(?:^|\s)#.*", "", m[1]).strip())
    return []


def find_hub(hubs: Path, slug: str) -> Optional[bool]:
    """있으면 True, 없으면 False, 못 읽은 것이 있어 모르면 None."""
    unreadable = []
    for folder, dirs, files in os.walk(hubs, onerror=unreadable.append):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in files:
            if not name.lower().endswith(".md"):
                continue
            try:
                if any(r.lower() == slug.lower() for r in front_repos(os.path.join(folder, name))):
                    return True
            except (OSError, UnicodeDecodeError) as e:
                unreadable.append(e)
    return None if unreadable else False


def hub(repo: Path) -> int:
    def unknown(why: str) -> int:
        print(f"확인 못 함: {why}")
        return 2

    cfg, why = config_or_skip()
    if cfg is None:
        return skip(why)
    if "secondBrain" not in cfg:
        return skip("설정에 secondBrain 칸이 없다")
    brain = brain_path(cfg)
    if brain is None:
        return unknown("세컨드브레인 폴더가 없다")
    try:
        manifest = setup.load_manifest(brain).data
    except (Stop, OSError) as e:
        return unknown(one_line(e))
    if "hubs" not in manifest:
        return skip("연결 목록에 hubs 칸이 없다")
    if setup.target_problem(brain, "hubs", manifest["hubs"]):
        return unknown("연결 목록의 hubs 가 가리키는 폴더를 읽을 수 없다")
    m = GITHUB.search(setup.git(repo, "remote", "get-url", "origin"))
    if not m:
        return unknown("레포의 origin 이 GitHub 주소가 아니다")  # 주소에 토큰이 있을 수 있어 보이지 않는다
    slug = m[1]
    exists = find_hub(setup.target(brain, manifest["hubs"]), slug)
    if exists is None:
        return unknown("맞는 허브를 찾지 못했는데 읽지 못한 파일이나 폴더가 있다")
    if exists:
        print(f"허브 있음: {slug}")
        return 0
    print(f"허브 없음: {slug}\n지휘에 「허브 만들기」를 알린다")
    return 1


# ── 명령 ──

def main(argv: list) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    ap = setup.Parser(prog="seat_check.py", description="지휘 자리 연결과 허브를 확인한다(하네스 레포 ADR-029)")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("links").add_argument("folder", nargs="?", default=".", help="지휘 폴더. 기본은 지금 폴더")
    sub.add_parser("hub").add_argument("folder", help="레포 폴더")
    command = ""
    try:
        args = ap.parse_args(argv)
        command = args.command
        folder = setup.absolute(args.folder)
        return links(folder) if command == "links" else hub(folder)
    except (Stop, OSError, ValueError) as e:  # 그냥 죽으면 종료 1 이라 ⚠️ · 허브 없음과 섞인다
        if command == "hub":
            print(f"확인 못 함: 확인하다가 실패했다({type(e).__name__})")
        else:
            print("멈춤: " + one_line(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
