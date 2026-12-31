#!/usr/bin/env python3
"""새 세션 리뷰를 부르는 글을 만든다. 나온 글을 그대로 그 에이전트에 준다.

무엇을 부를지 세션이 손으로 정하면 머지 가드와 답이 갈린다. 종류와 위험은 가드와 같은 표(hooks/lib/review_kind.py)로 가른다.
언제 부르고 글 뒤에 무엇을 붙이나는 references/review.md 「새 세션 리뷰」.

  python3 review_call.py --base <ref> [--docs <설계 폴더>] [--verify] [--human-ok]
  python3 review_call.py --base <ref> --kinds     # 종류마다 파일과 필요한 체크만 낸다

- 보는 범위는 <ref> 와 갈라진 곳부터 HEAD 까지 커밋한 것이다. 체크가 커밋에 붙으므로 커밋하지 않은 것이 있으면 멈춘다
- 설정은 <ref> 의 .claude/harness.json 에서 읽는다. 못 읽으면 더 보는 쪽이다
- 부르는 차례: 코드는 첫 리뷰, 그 뒤 필요하면 검증. 글은 글 리뷰. 코드와 글은 같이 나온다
- 검증의 글에는 첫 리뷰의 지적을 싣지 않는다. 그것이 든 파일의 경로만 준다
- 파일이 많으면(judge_call.py 의 LIST_LIMIT) 목록을 git 폴더의 파일로 쓰고 FILES: 에는 경로와 개수만 싣는다
- 부를 것이 없으면 「부르지 않는다」와 까닭을 한 줄로 낸다
종료 코드: 0 글을 냈거나 부를 일이 없음 · 2 인자 · git · 상태 오류
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다
HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parents[2]
sys.path[:0] = [str(PLUGIN / "hooks" / "lib"), str(PLUGIN / "scripts")]
import review_kind  # noqa: E402
import review_status  # noqa: E402
import rule_index  # noqa: E402
import stage_file  # noqa: E402
from judge_call import DIFF, Stop, ai_rules, git, git_file, listing, names, numbered  # noqa: E402

CRITERIA = HERE.parent / "references" / "review-criteria.md"
LIMIT = 3   # 역할마다 전체 한 번 + 고친 곳 두 번
CODE_AGENT, DOC_AGENT = review_status.CODE_AGENT, review_status.DOC_AGENT
FIRST, VERIFY = review_status.FIRST, review_status.VERIFY
SET_ADR = re.compile(r"docs/plans/[^/]+/ADR\.md")


def text(root, *args):
    return os.fsdecode(git(root, *args)).strip()


def ancestor(root, old, new):
    try:
        git(root, "merge-base", "--is-ancestor", old, new)
        return True
    except Stop:
        return False


def need_clean(root):
    rows = names(git(root, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all"))
    if rows:
        more = f" 외 {len(rows) - 10}개" if len(rows) > 10 else ""
        raise Stop("커밋하지 않은 것이 있다. 커밋한 뒤 부른다: " + ", ".join(r[3:] for r in rows[:10]) + more)


def read_settings(root, ref):
    try:
        return review_status.base_settings(str(root), ref)
    except (RuntimeError, ValueError):
        return review_kind.settings(None)


def changed(root, old, new, st):
    """old 와 new 사이에 바뀐 (경로, "", patch). 이름 바꾸기는 지운 것과 더한 것으로 나온다."""
    out = []
    for path in names(git(root, *DIFF, "--name-only", "-z", old, new)):
        patch = None
        if review_kind.kind(path, None, st) == review_kind.CODE:   # 버전 줄만 바뀌었는지는 patch 를 봐야 안다
            patch = git(root, *DIFF, old, new, "--", path).decode("utf-8", "replace")
        out.append((path, "", patch))
    return out


def is_default(root, ref):
    """<ref> 가 레포의 기본 브랜치인가. 모르면 아니다."""
    try:
        name = text(root, "rev-parse", "--symbolic-full-name", "origin/HEAD")
        full = text(root, "rev-parse", "--symbolic-full-name", ref)
    except Stop:
        return False
    return name.startswith("refs/remotes/origin/") and full in (name, name.replace("refs/remotes/origin/", "refs/heads/", 1))


class Repo:
    """한 번 부를 때 여러 곳이 쓰는 것."""

    def __init__(self, root, args):
        self.root, self.args = root, args
        self.head = text(root, "rev-parse", "HEAD")
        self.branch = text(root, "rev-parse", "--abbrev-ref", "HEAD")
        try:
            git(root, "rev-parse", "--verify", "-q", args.base + "^{commit}")
        except Stop:
            raise Stop(f"기준 브랜치를 못 찾음: {args.base}") from None
        self.start = text(root, "merge-base", args.base, "HEAD")
        self.st = read_settings(root, args.base)
        self.files = changed(root, self.start, self.head, self.st)
        self.need = review_kind.needs(self.files, self.st)

    def entry(self, sort):
        got = review_status.load(review_status.ledger_path(str(self.root), sort)).get(self.branch)
        return got if isinstance(got, dict) else {}

    def rows(self, sort, role):
        """그 역할이 돈 기록. 앞선 것부터. 옛 기록에는 role 이 없고, 그것은 첫 리뷰다."""
        rows = self.entry(sort).get("reviews")
        return [r for r in rows if isinstance(r, dict) and isinstance(r.get("sha"), str)
                and r.get("role", FIRST) == role] if isinstance(rows, list) else []

    def done(self, sort, role):
        """HEAD 에서 돌았고 체크도 올라갔나. push 전이라 못 올린 리뷰는 다시 불러야 체크가 붙는다."""
        return any(r["sha"] == self.head and r.get("posted") is True for r in self.rows(sort, role))

    def since(self, sort, old, new):
        """old 를 본 뒤 new 까지 바뀐 그 종류의 파일. 기준 브랜치를 합쳐 들어온 남의 변경은 뺀다. 견줄 수 없으면 None."""
        if not ancestor(self.root, old, new):
            return None
        mine = {p for p, _, _ in self.files}
        mine |= set(names(git(self.root, *DIFF, "--name-only", "-z", text(self.root, "merge-base", self.args.base, old), old)))
        files = [f for f in changed(self.root, old, new, self.st) if f[0] in mine]
        return review_kind.needs(files, self.st).files[sort]

    def out(self, name):
        return git_file(self.root, name)


def deleted_in(repo, *where):
    """갈라진 곳부터 HEAD 까지 지운 파일 → 지운 마지막 커밋."""
    raw = git(repo.root, "log", "--full-history", "--no-renames", "--diff-filter=D", "--name-only", "-z", "--format=%x01%H",
              f"{repo.start}..{repo.head}", "--", *where)
    found, sha = {}, None
    for part in names(raw):
        for piece in part.split("\n"):   # 커밋 줄과 첫 이름 사이는 줄바꿈이다
            if piece.startswith("\x01"):
                sha = piece[1:]
            elif piece:
                found.setdefault(piece, sha)
    return found


def adr_of(repo):
    """이번 작업의 ADR 이 든 파일의 경로. 못 찾으면 그 까닭."""
    root = repo.root
    docs = []
    if repo.args.docs:
        docs = [os.path.relpath((root / repo.args.docs).resolve(), root)]
    else:
        for p in sorted(root.glob("phases/*/index.json")):
            try:
                got = json.loads(p.read_text(encoding="utf-8")).get("docs")
            except (ValueError, AttributeError):
                continue
            if isinstance(got, str) and got.strip():
                docs.append(os.path.normpath(got))
    gone = {}
    if docs:
        adrs = [f"{d}/ADR.md" for d in dict.fromkeys(docs)]
    else:
        gone = {p: c for p, c in deleted_in(repo, "docs/plans").items() if SET_ADR.fullmatch(p)}
        adrs = list(dict.fromkeys([p for p, _, _ in repo.files if SET_ADR.fullmatch(p)] + list(gone)))
    if len(adrs) > 1:
        raise Stop("설계 폴더가 여럿이다. --docs 로 하나를 고른다: " + ", ".join(os.path.dirname(a) for a in adrs))
    if not adrs:
        return "못 찾음"
    adr = adrs[0]
    if (root / adr).is_file():
        return str(root / adr)
    sha = gone.get(adr) or deleted_in(repo, adr).get(adr)
    if not sha:
        return f"못 찾음 ({adr})"
    path = repo.out("review-adr.md")
    path.write_bytes(git(root, "show", f"{sha}^:{adr}"))
    return str(path)


def ledgers_of(repo, code):
    """바뀐 코드 파일에 닿은 장부. 머리를 못 읽은 장부는 늘 실리므로 닿은 것으로 본다."""
    if not code:
        return "해당 없음 (이번 회차에 바뀐 코드 파일 없음)"
    rules = repo.root / ".claude" / "rules"
    found = [p for p in sorted(rules.rglob("*.md")) if rule_index.LEDGER.fullmatch(p.name)] if rules.is_dir() else []
    if not found:
        return "장부 없음"
    hits = []
    for p in found:
        pats = rule_index.load_rule_file(p, p.name)["head"].get("paths")
        if pats is None or any(rule_index.hit(pats, f) for f in code):
            hits.append(str(p))
    return hits or "닿은 장부 없음"


def rules_of(repo, files):
    """바뀐 파일에 걸리는 규칙 id 한 줄. 고르는 법은 규칙 판정(judge_call.py)과 같아 훅 거절 id 는 빠진다.
    못 읽어도 부르는 글은 낸다."""
    if not files:
        return "없음"
    try:
        ids, _ = ai_rules(repo.root, files)
    except Exception:
        return "못 읽음"
    return ", ".join(ids) or "없음"


def next_id(repo, sort):
    head, entry = repo.head[:7], repo.entry(sort)
    used = list(entry.get("open") or {})
    for r in entry.get("reviews") or []:
        used += [*(r.get("new") or []), *(r.get("resolved") or [])] if isinstance(r, dict) else []
    nums = [int(n.split("-")[1]) for n in used if re.fullmatch(head + r"-\d+", n)]
    return f"{head}-{max(nums, default=0) + 1}"


def call(repo, sort, role):
    """부르는 글 하나. 상한을 다 썼으면 부르지 않는다는 줄."""
    seen = [r["sha"] for r in repo.rows(sort, role)]
    # 그 종류의 파일이 안 바뀐 채 돈 실행은 안 센다. 견줄 수 없으면 센다
    count = sum(1 for i, sha in enumerate(seen) if i == 0 or repo.since(sort, seen[i - 1], sha) != [])
    files = repo.since(sort, seen[-1], repo.head) if seen else None
    old = seen[-1] if files is not None else repo.start
    if files is None:
        files = repo.need.files[sort]
    label = "글 리뷰" if sort == "doc" else "검증" if role == VERIFY else "첫 리뷰"
    if files and count >= LIMIT and not repo.args.human_ok:
        return f"부르지 않는다: {LIMIT}회를 다 썼다. 사람에게 묻는다 ({label})"
    if role == VERIFY:
        files = sorted(files, key=lambda p: not review_kind.risky(p, repo.st))

    ledger = review_status.ledger_path(str(repo.root), sort)
    rows = [f"=== {CODE_AGENT if sort == 'code' else DOC_AGENT} ==="]
    rows.append("MODE: 글 리뷰" if sort == "doc" else f"ROLE: {label}")
    rows.append(f"ROUND: {count + 1}" if files else f"ROUND: {max(count, 1)} (세지 않음. 이 종류의 파일이 안 바뀌었다. 앞 지적이 풀렸는지만 본다)")
    rows += [f"COMMIT: {repo.head}", f"BRANCH: {repo.branch}"]   # OPEN 파일은 브랜치 이름으로 나뉜다
    rows.append(f"SCOPE: {old[:7]}..{repo.head[:7]} 에서 바뀐 {'코드' if sort == 'code' else '글'} 파일 {len(files)}개")
    rows.append(f"ROOT: {repo.root}")
    rows.append(f"CRITERIA: {CRITERIA}")
    if files:
        path = repo.out(f"review-{sort}-{role}.diff")
        path.write_bytes(numbered(git(repo.root, *DIFF, old, repo.head, "--", *files)))
        rows.append(f"DIFF: {path}")
        rows += listing("FILES", [f"- {repo.root / f}" + ("" if os.path.lexists(repo.root / f) else " (지움)") for f in files],
                        lambda: repo.out(f"review-{sort}-{role}.files"))
    else:
        rows += ["DIFF: 없음", "FILES: 없음"]
    got = ledgers_of(repo, files if sort == "code" else [])
    rows += ["LEDGERS:", *(f"- {p}" for p in got)] if isinstance(got, list) else [f"LEDGERS: {got}"]
    # 규칙 판정의 RULES 줄과 글자가 같지만 받는 에이전트가 다르다. 기록 훅(rule_log.py)은 rule-judge 만 봐서 겹치지 않는다
    rows.append(f"RULES: {rules_of(repo, files)}")
    rows.append(f"ADR: {adr_of(repo)}")
    rows.append(f"OPEN: {ledger if os.path.exists(ledger) else '없음'}")
    if role == VERIFY:
        rows.append(f"FIRST REPORT: {first_report(repo)}")
    rows.append(f"NEXT: {next_id(repo, sort)}")
    return "\n".join(rows)


def first_report(repo):
    path = review_status.report_path(str(repo.root), "code", FIRST, repo.branch)
    try:
        with open(path, encoding="utf-8") as f:
            mark = f.readline().rstrip("\n")
    except OSError:
        mark = ""
    if mark != f"{repo.branch} {repo.head}":
        raise Stop(f"첫 리뷰의 보고가 이 브랜치의 이 커밋 것이 아니다. 첫 리뷰를 먼저 부른다: {path}")
    return path


def kinds(repo):
    for sort, label in ((review_kind.CODE, "코드"), (review_kind.DOC, "글"), (review_kind.RECORD, "기록")):
        files = repo.need.files[sort]
        print(f"{label}: {len(files)}개", *(f"- {p}" for p in files), sep="\n")
    print("필요한 체크: " + (", ".join(repo.need.checks) or "없음"))


def run(args):
    root = Path(text(Path.cwd(), "rev-parse", "--show-toplevel")).resolve()
    stage_file.by_script(root, "리뷰")   # 뒤에서 멈춰도 단계는 적힌다(하네스 레포 ADR-137)
    need_clean(root)
    repo = Repo(root, args)
    for note in repo.need.notes:
        print(f"review_call: {note}", file=sys.stderr)
    if args.kinds:
        kinds(repo)
        return
    checks = repo.need.checks
    if not checks:
        why = "바뀐 파일이 없다" if not repo.files else "리뷰를 끈 레포다(review.requireReviewCheck: false)" if not repo.st.code_on \
            else "기록만 바뀌었다"
        print(f"부르지 않는다: {why}")
        return
    out, carried = [], ""
    if review_kind.CHECK_CODE in checks:
        verified = repo.entry("code").get("verified")
        if not repo.done("code", FIRST):
            out.append(call(repo, "code", FIRST))
        elif (args.verify or review_kind.CHECK_VERIFY in checks) and not repo.done("code", VERIFY):
            # 끝 훅은 기본 브랜치의 설정으로 이어 적고, 가드는 기본 브랜치로 가는 PR 에서만 그것을 인정한다
            if not args.verify and isinstance(verified, str) and review_status.SHA.fullmatch(verified) and verified != repo.head \
                    and is_default(root, args.base) and review_status.carries(str(root), verified, repo.head):
                carried = f" 검증은 {verified[:7]} 에서 돈 것을 이어 쓴다"
            else:
                out.append(call(repo, "code", VERIFY))
    if review_kind.CHECK_DOC in checks and not repo.done("doc", FIRST):
        out.append(call(repo, "doc", FIRST))
    print("\n\n".join(out) if out else f"부르지 않는다: 필요한 리뷰가 이 커밋에서 다 돌았다.{carried}")


def main():
    ap = argparse.ArgumentParser(prog="review_call.py")
    ap.add_argument("--base", required=True, help="PR 의 기준 브랜치. 예: origin/main")
    ap.add_argument("--docs", help="설계 폴더. 없으면 phases/*/index.json 의 docs 를 본다")
    ap.add_argument("--human-ok", action="store_true", help="상한을 넘겨 한 번 더 낸다. 사용자가 한 번 더 보라고 답한 때만 붙인다")
    ap.add_argument("--verify", action="store_true", help="설정과 상관없이 검증도 낸다. 사용자가 검증을 시킨 때만 붙인다")
    ap.add_argument("--kinds", action="store_true", help="종류마다 파일과 필요한 체크만 낸다")
    try:
        run(ap.parse_args())
    except (Stop, OSError, ValueError, KeyError, RuntimeError) as e:
        print(f"review_call: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
