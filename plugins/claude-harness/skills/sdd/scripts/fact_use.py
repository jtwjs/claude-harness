#!/usr/bin/env python3
"""받은 사실을 쓴 기록 — 지휘가 지시문에 넘긴 사실 가운데 안 쓴 것과 틀린 것을 번호로 한 줄 남긴다(하네스 레포 ADR-136).

  python3 fact_use.py <지시문 경로> [--unused 2,4] [--wrong 3]      일한 레포 안에서 부른다

- 받은 번호: 「개인 기록 관련 사실」 절(다음 `## ` 줄 앞까지)에서 줄 맨 앞이 번호와 마침표인 줄의 번호.
  HTML 주석 안과 들여 쓴 줄은 세지 않는다. 마침표 바로 뒤가 숫자면(1.5배) 번호가 아니다. 코드 블록 안은 가르지 않는다
- 줄: 하네스 폴더의 fact-use.jsonl 에 덧붙인다. 키의 뜻은 플러그인 폴더의 records.json 이 정본이다. 사실의 글과 까닭은 담지 않는다
- 출력: 「받은 사실 기록: 받음 5 · 안 씀 1 · 틀림 1」. 번호 줄이 없는데 절에 글이 있으면 「번호 줄 0 · 글 줄 3」을 붙인다

종료 코드: 0 한 줄을 썼다 · 2 쓰지 않았다. 까닭을 오류 출력에 한 줄로 낸다(경로와 사실의 글은 내지 않는다):
  받은 번호에 없는 번호 · 안 쓴 번호와 틀린 번호에 같이 든 번호 · 번호가 아닌 인자 · 지시문이나 사실 절을 못 찾음 · 지금 폴더를 못 읽음 · 기록 파일에 못 씀
"""
import argparse
import errno
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import handoff  # noqa: E402
import paths  # noqa: E402
import rule_log  # noqa: E402

USAGE = "쓰는 법: fact_use.py <지시문 경로> [--unused 2,4] [--wrong 3]"
HEAD = "## 개인 기록 관련 사실"
CODE_OR_COMMENT = re.compile(r"(`[^`\n]*`)|<!--.*?-->", re.S)   # 백틱 안의 <!-- 는 주석이 아니다. 안 닫힌 주석은 글로 둔다
NUMBERED = re.compile(r"([0-9]{1,9})\.(?![0-9])")
NUMBER = re.compile(r"[0-9]{1,9}")


class Stop(Exception):
    """줄을 쓰지 않고 끝낼 까닭. 경로와 사실의 글을 담지 않는다."""


class Args(argparse.ArgumentParser):
    def error(self, message):   # argparse 의 글은 넘긴 인자를 그대로 옮긴다
        raise Stop(USAGE)


def numbers(values):
    """--unused · --wrong 의 값들 → 번호 묶음. 같은 옵션을 여러 번 주면 합친다."""
    parts = [p.strip() for v in values for p in v.split(",")]
    if not all(NUMBER.fullmatch(p) for p in parts):
        raise Stop(f"번호가 아닌 인자가 있다. {USAGE}")
    return {int(p) for p in parts}


def read_facts(path):
    """지시문 → (받은 번호 묶음, 사실 절의 글 줄 수)."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except (OSError, ValueError) as e:
        raise Stop(f"지시문을 못 읽음({kind(e)})") from None
    lines = CODE_OR_COMMENT.sub(lambda m: m.group(1) or "", text).split("\n")
    start = next((i for i, line in enumerate(lines) if line.startswith(HEAD)), None)
    if start is None:
        raise Stop("지시문에서 「개인 기록 관련 사실」 절을 못 찾음")
    part = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        part.append(line)
    return {int(m.group(1)) for m in map(NUMBERED.match, part) if m}, sum(1 for line in part if line.strip())


def row(got, unused, wrong):
    try:
        repo = rule_log.Repo(os.getcwd())
    except OSError as e:   # 지금 폴더가 지워졌다
        raise Stop(f"지금 폴더를 못 읽음({kind(e)})") from None
    out = {"t": rule_log.now().isoformat(timespec="seconds"), "repo": repo.name}
    branch, session = repo.branch(), os.environ.get("CLAUDE_CODE_SESSION_ID")
    if branch:
        out["branch"] = branch
    if session:
        out["session"] = session
    out.update(got=sorted(got), unused=sorted(unused), wrong=sorted(wrong))
    return {**out, **rule_log.harness_column()}


def append(line):
    """기록 파일에 한 줄. 여는 법 · 잠금 · 끊긴 끝 줄 다루기는 받은 표시와 같다."""
    fd = handoff.open_taken(paths.fact_use_file())
    try:
        with open(fd, "rb", closefd=False) as f:
            before = f.read()
        handoff.write_marks(fd, before, [line])
    finally:
        os.close(fd)


def kind(e):
    """오류의 종류 이름. 오류의 글에는 경로가 들어 있어 쓰지 않는다."""
    return errno.errorcode.get(getattr(e, "errno", None), type(e).__name__)


def main(argv):
    parser = Args(prog="fact_use.py", usage=USAGE, allow_abbrev=False)
    parser.add_argument("brief")
    parser.add_argument("--unused", action="append", default=[])
    parser.add_argument("--wrong", action="append", default=[])
    args = parser.parse_args(argv)
    unused, wrong = numbers(args.unused), numbers(args.wrong)
    got, written = read_facts(args.brief)
    for why, bad in (("받은 번호에 없는 번호", (unused | wrong) - got), ("안 쓴 번호와 틀린 번호에 같이 든 번호", unused & wrong)):
        if bad:
            raise Stop(f"{why}: {' · '.join(map(str, sorted(bad)))}")
    line = row(got, unused, wrong)
    try:
        append(line)
    except handoff.Trouble as e:
        why = {"taken-not-file": "보통 파일이 아님", "lock": "다른 세션이 쓰는 중", "short-write": "다 쓰지 못해 되돌림"}
        raise Stop(f"기록 파일에 못 씀({why.get(str(e), e)})") from None
    except paths.ContractUnreadable:
        raise Stop("기록 파일의 자리를 못 읽음(paths.json)") from None
    except OSError as e:
        raise Stop(f"기록 파일에 못 씀({'링크임' if e.errno == errno.ELOOP else kind(e)})") from None
    tail = f" · 번호 줄 0 · 글 줄 {written}" if written and not got else ""
    print(f"받은 사실 기록: 받음 {len(got)} · 안 씀 {len(unused)} · 틀림 {len(wrong)}{tail}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Stop as e:
        print(f"fact_use: {e}", file=sys.stderr)
        sys.exit(2)
