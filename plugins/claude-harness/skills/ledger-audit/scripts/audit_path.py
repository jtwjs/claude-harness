#!/usr/bin/env python3
"""ledger-audit 결과 파일 경로 — 세션이 경로를 짓지 않고 이 스크립트가 낸다 (하네스 레포 ADR-056 D2 · D4).

저장 폴더: 둘째 인자. 없으면 ~/.local/share/claude-harness/ledger-audit
대상 레포 안(레포 자신 포함)이거나 세컨드브레인 안이면 폴더도 만들지 않고 경로를 내지 않는다.
세컨드브레인 판정 · 같은 폴더 판정 · 빈 이름 찾기는 explain 의 learn_path.py 함수를 쓴다.
파일은 만들지 않는다. 있던 파일을 덮지 않게 같은 이름이 있으면 -2 부터 붙인다.

Usage:
    audit_path.py <대상 레포> [<저장 폴더>]   # 새 결과 파일 절대 경로 한 줄

stdout 에는 경로만, 이유 한 줄은 stderr 에 쓴다.
Exit: 0 성공 · 1 대상 레포 안 / 세컨드브레인 안 / 폴더를 만들 수 없음 · 2 사용법 오류 / 대상 레포가 폴더가 아님
"""
import datetime
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "explain" / "scripts"))
from learn_path import _first_free, _second_brain, _under  # noqa: E402


def _say(msg: str) -> None:
    print(f"audit_path: {msg}", file=sys.stderr)


def _resolve(p: str) -> Path:
    return Path(os.path.expanduser(p)).resolve()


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

    if _under(folder, repo):
        _say(f"저장 폴더({folder})가 대상 레포 안이다 — 경로를 내지 않는다")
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
    print(_first_free(folder, f"{datetime.date.today():%Y-%m-%d}-{repo.name}", ".md"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
