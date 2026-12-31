#!/usr/bin/env python3
"""규칙 판정을 부르는 글을 만든다 — 나온 글을 그대로 rule-judge 에이전트에 준다(하네스 레포 ADR-078 D8).

id 목록과 diff 를 이끄는 세션이 손으로 옮기면 빠지거나 토큰이 든다. 언제 · 누가 부르나는 references/rule-judgment.md 「규칙 판정」.

  python3 judge_call.py 계획 <step 파일...> --files <바꿀 파일...>   # 바꿀 파일은 레포 최상위 기준. 아직 없는 파일도 된다
  python3 judge_call.py 구현 --base <ref>
  python3 judge_call.py 구현 --base <ref> --only <id...>             # 고친 규칙만 다시 판정한다

- 걸리는 규칙은 scripts/rule_index.py 가 고른다. AI 가 볼 규칙이 0개면 「부르지 않는다」 한 줄만 낸다.
  그때 규칙 기록에 「규칙 없음」 한 줄이 남는다(하네스 레포 ADR-137 D10). 못 남겨도 출력과 종료 코드는 같다
- NTH: 줄은 몇 번째 판정인지다. --only 가 있으면 2, 없으면 1 이다
- --only 는 id 가 규칙 파일에 있는지만 본다. 어긴 파일을 지워서 고쳤을 수 있어, 바뀐 파일에 안 걸려도 글을 낸다.
  바뀐 파일이 하나도 없으면 TARGET: 과 DIFF: 에 「없음」을 적고 diff 파일은 쓰지 않는다
- 구현의 파일: <ref> 와 갈라진 곳부터 작업 폴더까지 바뀐 것(안 커밋한 것 · 안 올린 새 파일 포함). 지운 파일과
  작업 기록(phases/ · docs/plans/)은 뺀다
- 구현의 diff 는 git 폴더 안 claude-harness/rule-judge.diff 에 쓴다(worktree 마다 따로). 인덱스는 건드리지 않는다.
  줄마다 새 파일의 줄 번호를 앞에 붙인다 — 없으면 에이전트가 diff 파일의 줄 번호를 자리로 쓴다
- TARGET: 의 줄이 LIST_LIMIT 개를 넘으면 그 줄들을 git 폴더 안 claude-harness/rule-judge.targets 에 쓰고
  글에는 `TARGET: <절대 경로> (N개)` 한 줄만 싣는다. 빼는 파일은 없다
종료 코드: 0 글을 냈거나 부를 일이 없음 · 2 인자(규칙 파일에 없는 --only id 포함) · git · rule_index.py 오류
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
# 끝에 더한다. review_call.py 가 이 파일을 불러와서, 앞에 더하면 그쪽이 정한 차례가 바뀐다
sys.path.append(str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
import stage_file  # noqa: E402

RULE_INDEX = Path(__file__).resolve().parents[3] / "scripts" / "rule_index.py"
RECORDS = ("phases/", "docs/plans/")   # 작업 기록이지 결과물이 아니다
HUNK = re.compile(rb"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
LIST_LIMIT = 150   # 목록이 이보다 길면 글에 싣지 않고 파일로 가리킨다. review_call.py 도 쓴다
DIFF = ("diff", "--no-ext-diff", "--no-textconv", "--no-color", "--no-renames")


class Stop(Exception):
    pass


def git(root, *args, ok=(0,)):
    # 훑기만 한다: 인덱스를 다시 쓰지 않고, 파일 이름의 * · [ 를 글자 그대로 본다
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_LITERAL_PATHSPECS="1")
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=root, capture_output=True, env=env)
    if r.returncode not in ok:
        raise Stop(f"git {args[0]}: {os.fsdecode(r.stderr).strip()}")
    return r.stdout


def names(raw):
    return [os.fsdecode(p) for p in raw.split(b"\0") if p]


def changed(root, base):
    """(갈라진 커밋, git 이 아는 바뀐 파일, 안 올린 새 파일)"""
    start = os.fsdecode(git(root, "merge-base", base, "HEAD")).strip()
    known = names(git(root, *DIFF, "--diff-filter=d", "--name-only", "-z", start))
    fresh = names(git(root, "ls-files", "--others", "--exclude-standard", "-z"))

    def keep(files):
        return [f for f in files if not f.startswith(RECORDS) and (root / f).is_file()]
    return start, keep(known), keep(fresh)


def numbered(diff):
    """hunk 안의 줄 앞에 새 파일의 줄 번호를 붙인다. 지운 줄은 번호 자리를 비운다.

    hunk 의 끝은 머리의 줄 수로 센다. 본문이 `--- ` · `+++ ` · `@@ ` 로 시작해도 머리로 읽지 않는다.
    """
    out, old, new, no = [], 0, 0, 0   # 남은 옛 줄 · 남은 새 줄 · 다음 새 줄의 번호
    for ln in diff.split(b"\n"):
        if old <= 0 and new <= 0:
            m = HUNK.match(ln)
            if m:
                old, no, new = int(m[1] or 1), int(m[2]), int(m[3] or 1)
            out.append(ln)
        elif ln.startswith((b"-", b"\\")):   # 지운 줄 · 「\\ No newline at end of file」
            old -= ln.startswith(b"-")
            out.append(b"     " + ln)
        else:   # 더한 줄 · 안 바뀐 줄(diff.suppressBlankEmpty 면 빈 줄이 아무 표시 없이 온다)
            old -= not ln.startswith(b"+")
            out.append(b"%4d " % no + ln)
            new, no = new - 1, no + 1
    return b"\n".join(out)


def git_file(root, name):
    """git 폴더 안 claude-harness/ 의 파일 경로. worktree 마다 따로다."""
    path = root / os.fsdecode(git(root, "rev-parse", "--git-path", f"claude-harness/{name}")).strip()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def listing(label, rows, out):
    """부르는 글에 실을 목록의 줄. 길면 out() 이 준 파일에 쓰고 경로와 개수 한 줄만 낸다.
    hooks/lib/review_trace.py 가 FILES 의 두 꼴을 읽는다. 꼴을 바꾸면 그쪽도 같이 고친다."""
    if len(rows) <= LIST_LIMIT:
        return [f"{label}:", *rows]
    path = out()
    path.write_bytes(os.fsencode("\n".join(rows) + "\n"))
    return [f"{label}: {path} ({len(rows)}개)"]


def write_diff(root, start, known, fresh):
    out = git(root, *DIFF, start, "--", *known) if known else b""
    for f in fresh:
        out += git(root, *DIFF, "--no-index", "--", "/dev/null", f, ok=(0, 1))   # 다르면 1 이다
    path = git_file(root, "rule-judge.diff")
    path.write_bytes(numbered(out))
    return path


def rule_index(root, *args):
    r = subprocess.run([sys.executable, str(RULE_INDEX), "--root", str(root), "--json", *args],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise Stop((r.stderr or r.stdout).strip())
    sys.stderr.write(r.stderr)   # 못 읽은 규칙 줄은 숨기지 않는다
    return json.loads(r.stdout)


def files_of(root, rules, ids):
    return list(dict.fromkeys(str(root / x["file"]) for x in rules if x["id"] in ids))


def ai_rules(root, files):
    """(AI 가 볼 id, 그 규칙이 든 파일)"""
    if not (root / ".claude" / "rules").is_dir():
        return [], []
    data = rule_index(root, "for", "--", *files)
    ids = list(dict.fromkeys(data["ai"]))
    return ids, files_of(root, data["rules"], ids)


def only_rules(root, only):
    """(넘긴 id, 그 규칙이 든 파일). 바뀐 파일에 걸리는지는 보지 않는다"""
    if not (root / ".claude" / "rules").is_dir():
        raise Stop("규칙 폴더(.claude/rules)가 없어 --only 의 id 를 찾을 수 없다")
    # 훅의 거절 조건 id 는 규칙 파일에 없는 id 다
    rules = [x for x in rule_index(root, "list")["rules"] if x["source"] != "hook"]
    ids, known = list(dict.fromkeys(only)), {x["id"] for x in rules}
    missing = [i for i in ids if i not in known]
    if missing:
        raise Stop(f"규칙 파일에 없는 id: {', '.join(missing)}")
    return ids, files_of(root, rules, ids)


def why_none(root):
    """볼 규칙이 없던 까닭. 가르지 못하면 None."""
    try:
        folder = root / ".claude" / "rules"
        if not folder.is_dir():
            return "id 없음"
        sys.path.append(str(RULE_INDEX.parent))
        import rule_index as index
        # 고르는 파일은 rule_index.py 의 run 과 같다
        paths = [p for p in sorted(folder.rglob("*.md")) if not index.LEDGER.match(p.name)]
        return "볼 것 없음" if any(index.load_rule_file(p, p.name)["rules"] for p in paths) else "id 없음"
    except Exception:   # 까닭을 몰라도 줄은 남긴다
        return None


def leave_row(root, at):
    """규칙 기록에 「규칙 없음」 한 줄. 못 남기면 훅 기록에 오류 종류만 남기고, 그것도 안 되면 조용히 끝난다."""
    session = os.environ.get("CLAUDE_CODE_SESSION_ID") or None
    try:
        import rule_log   # 파일 머리에서 불러오면 review_call.py 가 정한 불러오는 차례가 바뀐다
        rule_log.no_rules({"session_id": session, "cwd": str(root)}, at, why_none(root))
    except Exception as e:
        try:
            import hook_fail
            hook_fail.record("rule-log-judge", type(e).__name__, json.dumps({"session_id": session}) if session else "")
        except Exception:
            pass


def run(args):
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True)
    if top.returncode:
        raise Stop("git 레포 안에서 부른다")
    root = Path(os.fsdecode(top.stdout).rstrip("\n")).resolve()
    stage_file.by_script(root, "계획" if args.at == "계획" else "리뷰")   # 뒤에서 멈춰도 단계는 적힌다(하네스 레포 ADR-137)
    if args.at == "계획":
        target = [Path(s).resolve() for s in args.steps]
        for p in target:
            if not p.is_file():
                raise Stop(f"step 파일이 없다: {p}")
        files = args.files
    else:
        start, known, fresh = changed(root, args.base)
        files = known + fresh
        target = [root / f for f in files]
        if not files and not args.only:
            print("바뀐 파일 없음 — 부르지 않는다")
            return
    ids, rule_files = only_rules(root, args.only) if args.only else ai_rules(root, files)
    if not ids:
        print("AI가 볼 규칙 없음 — 부르지 않는다")
        leave_row(root, args.at)
        return
    # 기록 훅(hooks/lib/rule_log.py)이 AT: · NTH: · RULES: 줄을 읽는다. 이 꼴을 바꾸면 그 훅도 같이 고친다
    lines = [f"AT: {args.at}", f"NTH: {2 if args.only else 1}", "RULES: " + ", ".join(ids), f"ROOT: {root}",
             "RULE FILES:", *(f"- {p}" for p in rule_files),
             *listing("TARGET", [f"- {p}" for p in target or ["없음"]], lambda: git_file(root, "rule-judge.targets"))]
    if args.at == "구현":
        lines.append(f"DIFF: {write_diff(root, start, known, fresh) if files else '없음'}")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(prog="judge_call.py")
    sub = ap.add_subparsers(dest="at", required=True)
    plan = sub.add_parser("계획")
    plan.add_argument("steps", nargs="+")
    plan.add_argument("--files", nargs="+", required=True)
    plan.set_defaults(only=None)
    impl = sub.add_parser("구현")
    impl.add_argument("--base", required=True)
    impl.add_argument("--only", nargs="+", metavar="ID")
    args = ap.parse_args()
    try:
        run(args)
    except (Stop, OSError, ValueError, KeyError) as e:
        print(f"judge_call: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
