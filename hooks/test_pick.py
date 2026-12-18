#!/usr/bin/env python3
"""hooks/test.sh --since 가 돌릴 묶음을 고른다(ADR-025 · ADR-030). 레포 루트에서 부른다.

Usage: test_pick.py <커밋> <표 파일> <tests 폴더>
출력 첫 줄: `pick<TAB>이유` 면 둘째 줄부터 묶음(main · tests/<파일>), `all<TAB>이유` 면 전부 돈다.
바뀐 파일 = <커밋> 과 작업 트리의 차이 + 안 올린 새 파일. 표 꼴은 표 파일 머리 주석이 정본이다.
표가 바뀌었으면 표 파일에 걸린 all 을 빼고 바뀐 줄(더함 · 고침 · 옮김)의 묶음을 더한다(ADR-070).
지운 줄은 고르지 않는다. 다만 지운 줄 · 고치기 전 줄의 묶음이 지금 표에 다 남지 않으면(경로 줄은 그 파일도 같이 바뀌었을 때,
@ 줄은 늘) 전부 돈다. 판단할 수 없으면 전부 돈다.
"""
import difflib
import fnmatch
import os
import re
import subprocess
import sys


def glob_re(pat):
    """경로 glob → 정규식. `**` 는 / 를 넘고, `*` · `?` 는 / 안에서만 맞는다."""
    out, i = "", 0
    while i < len(pat):
        if pat.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pat[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pat[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pat[i]), i + 1
    return re.compile(out + r"\Z")


def git(*args):
    # 이름 바꾸기 감지를 끄고 -z 로 받는다 — 옛 경로 · 비ASCII 경로가 목록에서 빠지지 않게(non-obvious-patterns)
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True)
    return r.returncode, [x for x in r.stdout.split("\0") if x]


def read_table(path):
    groups, rows = {}, []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        pat, _, toks = line.partition("\t")
        if pat.startswith("@"):
            groups[pat] = toks.split()
        else:
            rows.append((glob_re(pat), toks.split()))
    return groups, rows


def changed_lines(since, path, table):
    """<커밋>의 표(path)와 지금 표를 줄 단위로 맞춰, (지금 표에서 맞지 않는 줄들(더함 · 고침 · 옮김), 지금 표 줄들,
    옛 표에서 맞지 않는 줄들(지움 · 고치기 전)). 읽을 수 없으면 None."""
    r = subprocess.run(["git", "show", f"{since}:{path}"], capture_output=True)
    if r.returncode != 0:
        return None
    try:
        with open(table, "rb") as f:
            raw = f.read()
        if b"\r" in raw:   # read_table 은 \r 도 줄 끝으로 읽어서 줄이 다르게 나뉜다
            return None
        old, new = ((t[:-1] if t.endswith("\n") else t).split("\n") for t in (r.stdout.decode("utf-8"), raw.decode("utf-8")))
    except (OSError, UnicodeDecodeError):
        return None
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    ops = sm.get_opcodes()
    return ([line for op, _, _, j1, j2 in ops if op in ("replace", "insert") for line in new[j1:j2]], new,
            [line for op, i1, i2, _, _ in ops if op in ("replace", "delete") for line in old[i1:i2]])


def main(argv):
    since, table, tdir = argv
    rc, _ = git("rev-parse", "--verify", "-q", since + "^{commit}")
    if rc != 0:
        print(f"all\t커밋을 읽을 수 없다: {since}")
        return 0
    rc, tracked = git("diff", "--no-renames", "--name-only", "-z", since)
    rc2, untracked = git("ls-files", "-o", "--exclude-standard", "-z")
    if rc != 0 or rc2 != 0:
        print("all\t바뀐 파일을 읽을 수 없다")
        return 0
    changed = sorted(set(tracked) | set(untracked))
    if not changed:
        print("all\t바뀐 파일 0개")
        return 0
    # 표의 경로를 레포 루트 기준으로 — 임시 폴더처럼 링크를 거친 경로도 맞게 폴더를 먼저 푼다
    map_path = os.path.relpath(os.path.join(os.path.realpath(os.path.dirname(table)), os.path.basename(table)),
                               os.path.realpath("."))
    changed_rows, new_lines, files = [], [], []
    if map_path in changed:
        got = changed_lines(since, map_path, table)
        if got is None:
            print("all\t바뀌기 전 표나 지금 표를 읽을 수 없다")
            return 0
        changed_rows, new_lines, old_rows = got
        # 지운 줄 · 고치기 전 줄의 파일이 같이 바뀌었는데 그 묶음이 지금 표의 같은 경로 줄에 다 남지 않으면,
        # 그 파일은 남은 넓은 줄의 묶음만 돌아 옛 줄의 테스트가 빠진다(ADR-070 결정 1의 「다만」)
        now = {}
        for x in new_lines:
            pat, tab, toks = x.partition("\t")
            if tab and x.strip() and not x.startswith("#"):
                now.setdefault(pat, set()).update(toks.split())
        for x in old_rows:
            pat, tab, toks = x.partition("\t")
            if not tab or not x.strip() or x.startswith("#"):
                continue
            if pat.startswith("@"):
                # @ 줄은 경로가 아니라 바뀐 파일과 맞춰 보지 않는다 — 묶음을 쓰는 파일이 바뀌면 뺀 테스트가 빠진다
                if not set(toks.split()) <= now.get(pat, set()):
                    print(f"all\t표의 @ 줄에서 묶음이 빠졌다: {pat}")
                    return 0
                continue
            rx = glob_re(pat)
            if any(rx.match(f) for f in changed) and not set(toks.split()) <= now.get(pat, set()):
                print(f"all\t표에서 지우거나 고친 줄의 파일이 같이 바뀌었다: {pat}")
                return 0
        rc, known = git("ls-files", "-c", "-z")
        if rc != 0:
            print("all\t지금 있는 파일을 읽을 수 없다")
            return 0
        files = sorted({f for f in known + untracked if os.path.isfile(f) or os.path.islink(f)})
    groups, rows = read_table(table)
    tests = sorted(f for f in os.listdir(tdir) if f.endswith(".sh"))
    body = {f: open(os.path.join(tdir, f), encoding="utf-8").read() for f in tests}

    class Typo(Exception):
        pass

    def expand(tok, f, seen=()):
        if f is None and tok in ("{self}", "{mentions}"):
            raise Typo(f"표에서 바뀐 @ 줄의 묶음에 {tok} 가 있다")
        if tok.startswith("@"):
            if tok not in groups:
                raise Typo(f"표의 모르는 묶음: {tok}")
            return {x for t in groups[tok] if t not in seen for x in expand(t, f, seen + (tok,))}
        if tok == "{self}":
            return {"tests/" + os.path.basename(f)} if os.path.basename(f) in body else set()
        if tok == "{mentions}":
            return {"tests/" + t for t in tests if os.path.basename(f) in body[t]}
        if tok.startswith("tests/"):
            hit = fnmatch.filter(tests, tok[len("tests/"):])
            if not hit:
                raise Typo(f"표의 tests 묶음이 아무 파일에도 안 맞는다: {tok}")
            return {"tests/" + t for t in hit}
        if tok in ("main", "all"):
            return {tok}
        raise Typo(f"표의 모르는 묶음: {tok}")

    picked = set()
    for f in changed:
        got, hit = set(), False
        for pat, toks in rows:
            if pat.match(f):
                hit = True
                try:
                    got |= {x for t in toks for x in expand(t, f)}
                except Typo as e:
                    print(f"all\t{e}")
                    return 0
        if not hit:
            print(f"all\t표에 없는 파일: {f}")
            return 0
        if not got:
            print(f"all\t묶음이 비는 파일: {f}")
            return 0
        if f == map_path:
            got.discard("all")   # 바뀐 줄에서 나온 all 은 아래에서 다시 더한다
        picked |= got
    for line in changed_rows:
        if not line.strip() or line.startswith("#"):
            continue
        pat, _, toks = line.partition("\t")
        if not toks.split():
            print(f"all\t표에서 바뀐 줄에 탭 · 묶음이 없다: {pat}")
            return 0
        if pat.startswith("@"):
            # 같은 이름 @ 줄이 둘이면 앞 정의가 덮여 무엇이 빠졌는지 모른다
            if sum(1 for x in new_lines if x.partition("\t")[0] == pat) > 1:
                print(f"all\t표에 같은 이름 @ 줄이 둘 이상이다: {pat}")
                return 0
            hits = [None]
        else:
            rx = glob_re(pat)
            hits = [f for f in files if rx.match(f)]
            if not hits:
                print(f"all\t표에서 바뀐 줄이 아무 파일에도 안 맞는다: {pat}")
                return 0
        try:
            got = {x for f in hits for t in toks.split() for x in expand(t, f)}
        except Typo as e:
            print(f"all\t{e}")
            return 0
        if not got:
            print(f"all\t표에서 바뀐 줄의 묶음이 빈다: {pat}")
            return 0
        picked |= got
    if not picked:
        print("all\t표만 바뀌었고 고른 묶음이 없다")
        return 0
    if "all" in picked:
        print("all\t표가 전부를 고른 파일이 있다")
        return 0
    print(f"pick\t바뀐 파일 {len(changed)}개")
    for x in sorted(picked):
        print(x)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
