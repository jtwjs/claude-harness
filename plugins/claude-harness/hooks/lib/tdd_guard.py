"""[tdd-guard] 판정 본체. tdd-guard.sh 가 부른다.

입력: 표준 입력의 PreToolUse 훅 JSON · 첫 인자는 레포 최상위(파일 수정 도구만 쓴다. 셸은 커밋이 가는 폴더에서 찾는다).
출력: 막으면 거절 JSON 한 줄, 아니면 「결과<탭>상세」 한 줄(훅 기록용). 둘 다 종료 0 이다. 예외로 죽으면 껍데기가 통과시키고 error 로 적는다.
대상 · 면제 · 선언만 있는 파일 · 짝 찾기의 기준은 이 파일 한 벌이다.
파일 수정 도구의 판정은 다른 lib 모듈을 부르지 않는다. 그 모듈이 깨져도 이 판정은 살아 있어야 한다.
표준 라이브러리만 쓴다.
"""
import fnmatch
import json
import os
import pathlib
import re
import sys

RULE_FILE = ".claude/rules/testing.md"
SHOWN = 10  # 커밋 거절 글에 보일 파일 수
RECEIVING_MORE = ("REVERT_HEAD", "SQUASH_MSG")  # shared_commit.RECEIVING 에 더해, git 폴더에 있으면 있던 코드를 옮기는 커밋이다
ORDER = ("error", "badinput", "unknown", "pass", "off", "nocfg")  # 커밋이 여럿이고 막음이 없을 때 기록할 순서


def settings(root):
    """레포의 짝 테스트 설정 → (상태, tdd 칸). 상태는 on · off · nocfg · badinput."""
    path = os.path.join(root, ".claude", "harness.json")
    if not os.path.isfile(path):
        return "nocfg", {}
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        return "badinput", {}
    tdd = cfg.get("tdd") or {}
    return ("on" if tdd.get("enabled") else "off"), tdd


def is_jvm(p):
    return p.suffix in (".kt", ".java")


def skipped(rel, tdd):
    """경로만 보고 짝을 안 묻는 파일이면 그 까닭(notarget · exempt · testfile), 아니면 빈 글."""
    def match(pats):
        return any(fnmatch.fnmatch(rel, p) for p in pats)

    if not match(tdd.get("include") or []):
        return "notarget"            # 대상 범위 밖
    if match(tdd.get("exclude") or []):
        return "exempt"              # 면제
    p = pathlib.Path(rel)
    if any(s in p.name for s in (".test.", ".spec.")) or "__tests__" in p.parts:
        return "testfile"            # 테스트 파일 자체
    if is_jvm(p) and (p.stem.endswith(("Test", "Tests")) or "/src/test/" in f"/{rel}"):
        return "testfile"            # JVM 테스트 파일 자체
    return ""


def declares_only(rel, text):
    """선언만 있는 파일(data class · enum · type · interface, 함수 본문 0)인가 — testing.md §0 「타입 선언」"""
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", text, flags=re.S)
    logic = r"\bfun\b|\binit\s*\{|\bget\(\)" if is_jvm(pathlib.Path(rel)) else r"\bfunction\b|=>|\bclass\b"
    return bool(code.strip()) and not re.search(logic, code)


def candidates(rel):
    """짝 테스트가 될 수 있는 경로들과, 알림에 보일 기대 경로."""
    p = pathlib.Path(rel)
    stem, ext = p.name.rsplit(".", 1)[0], p.suffix
    if is_jvm(p):
        # src/main/kotlin/a/Foo.kt ↔ src/test/kotlin/a/FooTest.kt (또는 FooTests.kt)
        tdir = pathlib.Path(f"/{rel}".replace("/src/main/", "/src/test/", 1).lstrip("/")).parent
        return [tdir / f"{stem}Test{ext}", tdir / f"{stem}Tests{ext}"], f"{tdir}/{stem}Test{ext}"
    cands = [p.with_name(f"{stem}.test{ext}"), p.with_name(f"{stem}.spec{ext}"),
             p.parent / "__tests__" / f"{stem}.test{ext}",
             p.with_name(f"{stem}.test.ts"), p.with_name(f"{stem}.test.tsx")]
    return cands, f"{stem}.test{ext} 또는 __tests__/{stem}.test{ext}"


def pair(root, rel, after, tdd, coming=frozenset()):
    """파일 하나 → (결과, 상세, 기대 경로). 결과는 ignore · paired · missing.
    after 는 바뀐 뒤의 내용이다. None 이면 내용을 모르는 것이라 선언만 있는지 보지 않는다.
    coming 은 같은 커밋에 들어갈 파일(레포 최상위 기준)이다. 짝이 폴더에 없어도 여기 있으면 있는 것이다."""
    why = skipped(rel, tdd)
    if why:
        return "ignore", why, ""
    if after is not None and declares_only(rel, after):
        return "ignore", "decl", ""
    cands, expect = candidates(rel)
    if any(str(c) in coming or (pathlib.Path(root) / c).is_file() for c in cands):
        return "paired", "", expect
    return "missing", "", expect


def deny(reason):
    return json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}, ensure_ascii=False)


def edit(payload, root):
    """파일 수정 도구(Write · Edit) → 표준 출력에 낼 한 줄."""
    state, tdd = settings(root)
    if state != "on":
        return f"{state}\t"
    ti = payload.get("tool_input") or {}
    fp = ti.get("file_path") or ""
    if not fp:
        return "noinput\t"
    try:
        rel = str(pathlib.Path(fp).resolve().relative_to(root))
    except Exception:
        return "ignore\toutside"     # 레포 밖 파일은 대상 아님
    why = skipped(rel, tdd)
    if why:
        return f"ignore\t{why}"
    if "content" in ti:
        after = ti.get("content") or ""
    else:                            # Edit: 지금 파일에 바꿀 조각을 대 본 결과로 판정
        try:
            cur = (pathlib.Path(root) / rel).read_text(encoding="utf-8")
        except Exception:
            cur = ""
        after = cur.replace(ti.get("old_string") or "", ti.get("new_string") or "")
    result, detail, expect = pair(root, rel, after, tdd)
    if result != "missing":
        return f"{result}\t{detail}"
    # 알림은 레포에 실제로 있는 파일만 가리킨다 — 없는 규칙 파일을 가리키면 막힌 세션이 찾다가 멈춘다
    lines = [
        f"[tdd-guard] '{rel}' 의 짝 테스트가 없어 쓰기를 막았습니다.",
        f"  대신 할 일: 실패 테스트를 먼저 씁니다. 기대 경로: {expect}",
        "  대상 범위는 .claude/harness.json 의 tdd.include, 면제는 tdd.exclude 입니다.",
    ]
    if (pathlib.Path(root) / RULE_FILE).is_file():
        lines.append(f"  무엇을 테스트하고 무엇을 안 하는지의 정본은 {RULE_FILE} §0 입니다.")
    lines.append("  여전히 되는 것: 테스트 파일 쓰기 · 대상 밖이나 면제 파일 쓰기 · 짝 테스트가 생긴 뒤 이 파일 쓰기.")
    return deny("\n".join(lines))


def bulk_adds(sc, calls, top):
    """앞선 git add 호출들을 staged_before 가 읽을 꼴로. 경로 없는 -A · -u 는 레포 전체다. 미리 보기는 뺀다."""
    out = []
    for folder, sub, args, late in calls:
        opts = set(args)
        if sub != "add" or opts & {"-n", "--dry-run"} or sc.cs.toplevel(folder) != top:
            continue
        if opts & {"-A", "--all", "-u", "--update"} and not sc._nonopts(args):
            folder, args = top, args + ["."]
        out.append((folder, sub, args, late))
    return out


def deleted_blobs(sc, top):
    """HEAD 에 있고 폴더나 색인에서 지워진 파일 → 옛 해시. 첫 커밋이면 비어 있다."""
    try:
        sc.git(top, "rev-parse", "--verify", "-q", "HEAD")
    except sc.Unknown:
        return {}
    rows = sc.git(top, "diff", "HEAD", "--raw", "--no-renames", "--no-abbrev", "-z")
    metas = [(meta.split(), path) for meta, path in zip(rows[::2], rows[1::2])]
    return {path: m[2] for m, path in metas if m[4] == "D"}


def unpaired(sc, calls, folder, args, late, top, tdd):
    """커밋 하나에 들어갈 파일 가운데 짝이 없는 것 → [(파일, 기대 경로, 아직 없는 파일인가)]."""
    paths = sc.commit_paths(args)
    adds = bulk_adds(sc, calls, top)
    removals = [c for c in calls if c[1] in ("rm", "mv")]
    gone = sc.staged_before(removals, top)[2]  # mv 의 새 이름도 들었다. 내용이 그대로라 보지 않는다
    if paths:
        staged, fresh = set(), sc.going_in(adds + removals, folder, args, late, top)[1]
    else:
        staged = set(sc.git(top, "diff", "--cached", "--name-only", "--no-renames", "-z"))
        fresh = set().union(*sc.staged_before(adds, top))
        if sc.cs.commit_sweeps(args):
            fresh |= set(sc.git(top, "diff", "--name-only", "--no-renames", "-z"))
    files = (staged | fresh) - gone
    if all(skipped(f, tdd) for f in files):  # 대상이 없으면 git 을 더 부르지 않는다
        return []

    index = {}
    for row in sc.git(top, "ls-files", "-s", "-z"):
        meta, path = row.split("\t", 1)
        index[path] = meta.split()[:2]  # 모드 · 해시
    old = deleted_blobs(sc, top)

    def is_deleted(f):
        if f not in fresh:
            return f not in index
        return not os.path.lexists(os.path.join(top, f)) and (f in index or f in old)

    deleted = {f for f in files if is_deleted(f)}
    coming = files - deleted
    moved_from = {old[f] for f in deleted if f in old} | {index[f][1] for f in gone if f in index}
    out = []
    for f in sorted(coming):
        result, _, expect = pair(top, f, None, tdd, coming)
        if result != "missing":
            continue
        full = os.path.join(top, f)
        if f not in fresh:               # 색인에 담긴 내용이 커밋된다
            mode, blob = index[f]
            if not mode.startswith("100"):
                continue                 # 링크 · 하위 레포는 코드 파일이 아니다
            if blob not in moved_from and not declares_only(f, "\0".join(sc.git(top, "cat-file", "blob", blob))):
                out.append((f, expect, False))
        elif not os.path.lexists(full):  # 같은 명령에서 만들 파일이라 내용을 모른다
            out.append((f, expect, True))
        elif os.path.isfile(full) and not os.path.islink(full):
            if moved_from and sc.git(top, "hash-object", "--", f)[0].strip() in moved_from:
                continue
            with open(full, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            if not declares_only(f, text):
                out.append((f, expect, False))
    return out


def judge_commit(sc, calls, folder, args, late):
    """커밋 하나 → (결과 이름, 짝 없는 파일들). 짝 없는 파일이 있으면 결과는 blocked 다."""
    top = sc.cs.toplevel(folder)
    if top is None:
        return "unknown", []
    state, tdd = settings(top)
    if state != "on":
        return state, []
    try:
        gitdir = sc.git(top, "rev-parse", "--absolute-git-dir")[0].rstrip("\n")
        if any(os.path.exists(os.path.join(gitdir, n)) for n in sc.RECEIVING + RECEIVING_MORE):
            return "pass", []
        try:
            sc.commit_paths(args)
        except sc.Unknown:
            if sc.PREVIEW & set(args):   # 커밋을 만들지 않는다
                return "pass", []
            raise
        hits = unpaired(sc, calls, folder, args, late, top, tdd)
    except sc.Unknown:
        return "unknown", []
    return ("blocked" if hits else "pass"), hits


def deny_commit(hits):
    lines = [f"[tdd-guard] 짝 테스트가 없는 파일 {len(hits)}개가 커밋에 들어가 막았습니다."]
    lines += [f"  - {f} (기대 경로: {expect})" for f, expect, _ in hits[:SHOWN]]
    if len(hits) > SHOWN:
        lines.append(f"  외 {len(hits) - SHOWN}개")
    lines.append("  대신 할 일: 테스트를 먼저 쓰고, 같은 커밋에 담아 다시 부릅니다.")
    lines.append("  들어갈 파일이 아니면: 빼는 명령과 커밋을 따로 부르거나, 안 바뀐 파일의 경로를 빼고 다시 부릅니다.")
    if any(new for _, _, new in hits):
        lines.append("  아직 없는 파일이 들어 있습니다. 파일을 먼저 만들고 커밋은 다음 명령으로 부르면 내용을 보고 판정합니다.")
    lines.append("  대상 범위는 커밋이 가는 레포의 .claude/harness.json 의 tdd.include, 면제는 tdd.exclude 입니다.")
    lines.append("  여전히 되는 것: 테스트를 먼저 쓴 뒤 같은 커밋 · 대상 밖이나 면제 파일의 커밋 · 지우기만 한 커밋.")
    return deny("\n".join(lines))


def commit(payload):
    """셸 명령 → 표준 출력에 낼 한 줄. git commit 마다 그 커밋에 들어갈 파일의 짝을 본다."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I 는 이 폴더를 찾는 길에서 뺀다
    import shared_commit as sc

    cmd, cwd = (payload.get("tool_input") or {}).get("command"), payload.get("cwd")
    if not isinstance(cmd, str) or not isinstance(cwd, str) or not os.path.isabs(cwd):
        return "badinput\t"
    calls, lost = sc.split_calls(cmd, cwd)
    seen = {"unknown"} if lost else set()
    for i, (folder, sub, args, late) in enumerate(calls):
        if sub != "commit":
            continue
        try:
            result, hits = judge_commit(sc, calls[:i], folder, args, late)
        except Exception as e:           # 이 커밋만 지나간다. 다른 커밋은 그대로 본다
            sys.stderr.write(f"⚠️ tdd-guard 오류({type(e).__name__}) — 통과시킨다\n")
            result, hits = "error", []
        if hits:
            return deny_commit(hits)
        seen.add(result)
    return next((f"{r}\tcommit" for r in ORDER if r in seen), "pass\t")


def main():
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "surrogateescape"))
    except Exception:
        return "badinput\t"
    if isinstance(payload, dict) and payload.get("tool_name") == "Bash":
        return commit(payload)
    return edit(payload, sys.argv[1])


if __name__ == "__main__":
    print(main())
