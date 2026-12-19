#!/usr/bin/env python3
"""묶음 기록 복사 — `phases/<묶음>/index.json` 을 레포 밖 데이터 폴더로 바이트 그대로 복사한다(하네스 레포 ADR-074).

마무리 PR 전에, `phases/` 를 지우는 커밋을 만들기 앞서 부른다. 복사만 하고 지우지 않는다.

  python3 phases_archive.py <묶음> [<묶음>…]

받는 곳: <데이터 폴더>/phases/<레포>/<묶음>.json
  - 데이터 폴더는 환경 변수 CLAUDE_HARNESS_DATA, 없거나 비면 ~/.claude/harness-data
  - 레포 이름은 git 공용 폴더의 부모 폴더 이름(worktree 에서도 본 레포 이름)
먼저 전부 검사하고, 하나라도 걸리면 아무것도 쓰지 않는다:
  - 원본이 없거나 깨짐 · 최상위가 객체가 아님 · steps 가 목록이 아님
  - 받는 곳의 파일이 깨졌거나 docs 값이 원본과 다름(이름이 같은 다른 작업). docs 가 같으면 덮어쓴다
종료 코드: 0 복사 끝 · 1 복사 안 함(검사에 걸림 · 쓰기 실패) · 2 쓰는 법이나 git 오류
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def git_out(*args):
    """git 출력(끝 줄바꿈 뺌), 실패하면 None."""
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True)
    except OSError:
        return None
    return r.stdout.rstrip("\n") if r.returncode == 0 else None


def parse(raw: bytes) -> dict:
    """JSON 객체. 아니면 ValueError."""
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("최상위가 객체가 아니다")
    return data


def check(src: Path, dst: Path):
    """(원본 바이트, steps, 걸린 이유 또는 None)"""
    try:
        raw = src.read_bytes()
        data = parse(raw)
    except FileNotFoundError:
        return None, None, "phases/ 에 index.json 이 없다"
    except (OSError, ValueError) as e:
        return None, None, f"index.json 을 읽을 수 없다 — {e}"
    steps = data.get("steps")
    if not isinstance(steps, list):
        return None, None, "index.json 의 steps 가 목록이 아니다"
    try:
        old = parse(dst.read_bytes())
    except FileNotFoundError:
        return raw, steps, None
    except (OSError, ValueError) as e:
        return None, None, f"받는 곳의 파일을 읽을 수 없다({show(dst)}) — {e}"
    if old.get("docs") != data.get("docs"):
        return None, None, (f"이름이 같은 다른 작업이 있다({show(dst)}) — "
                            f"docs {old.get('docs')!r} ≠ {data.get('docs')!r}. 묶음 이름을 바꾼다")
    return raw, steps, None


def write(dst: Path, raw: bytes) -> None:
    """임시 파일에 쓰고 바꾼 뒤 다시 읽어 비교한다. 실패하면 OSError."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dst.parent, prefix=f".{dst.name}.")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
        os.replace(tmp, dst)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise
    if dst.read_bytes() != raw:
        raise OSError("쓴 파일이 원본과 다르다")


def show(path: Path) -> str:
    """홈 아래면 ~ 로 줄인 경로."""
    try:
        return f"~/{path.relative_to(Path.home())}"
    except ValueError:
        return str(path)


def main(argv) -> int:
    if not argv:
        print("사용: phases_archive.py <묶음> [<묶음>…]", file=sys.stderr)
        return 2
    names = list(dict.fromkeys(argv))
    bad = [n for n in names if n in (".", "..") or not re.fullmatch(r"[A-Za-z0-9._-]+", n)]
    if bad:
        print(f"묶음 복사: 묶음 이름이 틀렸다 — {' · '.join(map(repr, bad))}", file=sys.stderr)
        return 2
    root = git_out("rev-parse", "--show-toplevel")
    common = git_out("rev-parse", "--path-format=absolute", "--git-common-dir")
    if not root or not common:
        print("묶음 복사: git 레포가 아니거나 git 을 부를 수 없다", file=sys.stderr)
        return 2
    data_dir = os.environ.get("CLAUDE_HARNESS_DATA")
    base = Path(data_dir) if data_dir else Path.home() / ".claude/harness-data"
    out_dir = base / "phases" / Path(common).parent.name

    jobs, failed = [], False
    for name in names:
        dst = out_dir / f"{name}.json"
        raw, steps, why = check(Path(root) / "phases" / name / "index.json", dst)
        if why:
            print(f"묶음 복사: {name} — {why}", file=sys.stderr)
            failed = True
        else:
            jobs.append((name, dst, raw, steps))
    if failed:
        print("묶음 복사: 아무것도 복사하지 않았다", file=sys.stderr)
        return 1

    for name, dst, raw, steps in jobs:
        try:
            write(dst, raw)
        except OSError as e:
            print(f"묶음 복사: {name} — 쓰지 못했다({show(dst)}) — {e}. phases/ 를 지우지 않는다", file=sys.stderr)
            return 1
        done = sum(1 for s in steps if isinstance(s, dict) and s.get("status") == "completed")
        left = len(steps) - done
        print(f"{name} · {done}/{len(steps)} · {show(dst)}" + (f" · 안 끝난 step {left}" if left else ""))
    print("다음: git rm -r -q " + " ".join(f"phases/{n}" for n in names))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
