#!/usr/bin/env python3
"""다음 ADR 번호 — 네 곳에서 가장 큰 번호를 찾아 그다음 번호를 낸다. 번호를 내주는 지휘만 부른다.

보는 곳
    허브 목록     --hub 파일의 글
    기준 브랜치   원격에서 새로 받은 origin/<base>의 docs/
    열린 PR       본문과, 기준 브랜치와 갈라진 곳부터 PR 머리까지 더한 줄(새 파일의 이름도 든다)
    장부          지휘 자리의 ledger.jsonl. 줄의 글과 제목. 지휘 설정 파일이나 seat 칸이 없으면 「없음」이다.
                  지휘 자리가 적혀 있는데 장부가 없으면 못 읽은 것이다. 갓 내준 번호는 장부에만 있다
앞의 세 곳은 어느 레포의 번호인지 가르지 않고 센다. 장부는 여러 레포의 줄이 섞여 있어, 다른 레포의 것이 분명한 번호만 뺀다.
가릴 수 없으면 센다. 번호가 겹치는 것이 하나 비는 것보다 나쁘다.
    빼는 번호   바로 앞 낱말이 다른 레포의 이름이다
                줄 자신의 링크가 모두 다른 레포이고, 번호 앞에서 가장 가까운 레포 이름이 이 레포가 아니다(이름이 없어도 뺀다).
                    트랙을 여는 줄은 아래 줄로 본다.
                    줄의 트랙을 연 줄에 이 레포의 링크나 꼴이 다른 링크가 있으면 가릴 수 없어 이 줄로 보지 않는다
                줄의 트랙을 연 줄의 링크가 모두 다른 레포이고, 글에 이 레포의 이름이 없다
                줄에도 줄의 트랙에도 링크가 없고, 글에 이 레포의 이름이 없고, 번호 앞에 다른 레포의 이름이 있다
    다른 레포의 이름은 장부의 링크 칸에 owner/repo 꼴로 나온 레포의 뒤쪽 이름이다. 레포 이름도 링크도 없는 줄의 번호는 센다

Usage:
    next_adr.py --repo <레포 폴더> --base <기준 브랜치> --hub <허브의 그 레포 목록 파일>

stdout  번호 한 줄. 세 자리로 채운다
stderr  곳마다 가장 큰 번호 한 줄. 열린 PR이면 PR 번호, 장부면 줄 번호도. 없으면 「없음」, 못 읽었으면 까닭
Exit    0 냄 · 1 못 읽은 곳이 있거나 하나도 못 찾음(stdout은 비어 있다) · 2 사용법 오류

바꾸는 것은 origin/<base>뿐이다. 로컬 브랜치 · 워크트리 · FETCH_HEAD · 장부는 그대로다.
git이 낸 주소와 오류 글에는 토큰이 있을 수 있어 옮기지 않는다.
gh는 CLAUDE_CONDUCTOR_GH로, 지휘 설정은 CLAUDE_CONDUCTOR_CONFIG로 바꿔 끼운다.

slug_of · open_prs · fetch_base · fetch_heads · git_out은 하네스 레포의 버전 명령도 부른다.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "hooks" / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import conductor  # noqa: E402
import track_ledger  # noqa: E402

TIMEOUT_S = 60
PR_LIMIT = 1000
NEAR = 10  # 이어 적은 숫자를 번호로 보는 차이. 넘으면 PR 번호나 건수로 본다

ADR_RE = re.compile(r"ADR-([0-9]{3,})")
# 장부의 옛 줄은 꼴이 섞여 있다: 이음표 대신 빈칸을 쓰거나, 뒤 번호를 가운뎃점 · 물결 뒤에 숫자만 적었다
LEDGER_ADR_RE = re.compile(r"(?<![A-Za-z])ADR[-\s]*([0-9]{3,})")
LEDGER_NEXT_RE = re.compile(r"\s*(?:\([^()]*\))?\s*[·,~]\s*([0-9]{3,})")
GITHUB_RE = re.compile(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$")


class Unread(Exception):
    """한 곳을 못 읽은 까닭. 주소나 명령의 출력을 넣지 않는다."""


# ---- git과 gh

def run(args):
    """(종료 코드, 출력). 자격 증명을 묻지 않는다. 부르지 못하거나 시간이 지나면 Unread."""
    try:
        p = subprocess.Popen([str(a) for a in args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, start_new_session=True,
                             env=dict(os.environ, GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1"))
    except OSError:
        raise Unread("명령을 부르지 못함")
    try:
        out, _ = p.communicate(timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        raise Unread(f"{TIMEOUT_S}초 안에 끝나지 않음")
    return p.returncode, out.decode("utf-8", "replace")


def git_out(folder, *args):
    """git의 출력. 실패하면 None."""
    code, out = run(["git", "-C", folder, *args])
    return out if code == 0 else None


def slug_of(folder):
    """origin의 owner/repo. GitHub 주소가 아니면 None."""
    m = GITHUB_RE.search((git_out(folder, "remote", "get-url", "origin") or "").strip())
    return m.group(1) if m else None


def open_prs(slug, fields) -> list:
    """열린 PR 목록. 하나라도 빠졌을 수 있으면 Unread."""
    if not slug:
        raise Unread("origin이 GitHub 주소가 아님")
    code, out = run([track_ledger.gh(), "pr", "list", "-R", slug, "--state", "open", "--limit", PR_LIMIT,
                     "--json", ",".join(fields)])
    if code:
        raise Unread("목록을 받지 못함")
    try:
        prs = json.loads(out)
        ok = isinstance(prs, list) and all(type(pr["number"]) is int and all(f in pr for f in fields) for pr in prs)
    except (ValueError, TypeError, KeyError):
        ok = False
    if not ok:
        raise Unread("목록의 꼴이 다름")
    if len(prs) >= PR_LIMIT:
        raise Unread(f"{PR_LIMIT}개가 넘을 수 있어 다 보지 못함")
    return prs


def _fetch(folder, *refs) -> bool:
    # --refmap=: 사용자가 PR 머리를 로컬 브랜치에 잇는 설정을 뒀어도 그 브랜치를 옮기지 않는다
    return git_out(folder, "fetch", "-q", "--no-tags", "--no-write-fetch-head", "--no-prune", "--no-recurse-submodules",
                   "--refmap=", "origin", *refs) is not None


def fetch_base(folder, base) -> str:
    """원격 기준 브랜치를 새로 받고 그 커밋을 낸다."""
    ref = f"refs/remotes/origin/{base}"
    if not _fetch(folder, f"+refs/heads/{base}:{ref}"):
        raise Unread("원격에서 받지 못함")
    commit = git_out(folder, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}")
    if not commit:
        raise Unread("받은 커밋을 읽지 못함")
    return commit.strip()


def fetch_heads(folder, prs) -> None:
    """PR 머리의 커밋을 로컬에 받는다. prs에는 number와 headRefOid가 있어야 한다."""
    if not prs:
        return
    if not _fetch(folder, *(f"refs/pull/{pr['number']}/head" for pr in prs)):
        raise Unread("PR 머리를 받지 못함")
    lost = [pr["number"] for pr in prs
            if git_out(folder, "cat-file", "-e", f"{pr['headRefOid']}^{{commit}}") is None]
    if lost:
        raise Unread("머리 커밋이 없음: " + " · ".join(f"PR #{n}" for n in lost))


# ---- 네 곳. 저마다 (번호, 꼬리표) 목록을 낸다

def numbers(text) -> list:
    return [int(n) for n in ADR_RE.findall(text or "")]


def from_hub(path) -> list:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise Unread("파일이 없음")
    except (OSError, ValueError):
        raise Unread("파일을 읽지 못함")
    return [(n, "") for n in numbers(text)]


def from_base(folder, base) -> list:
    commit = fetch_base(folder, base)
    # :/docs — 하위 폴더를 받아도 레포 최상위의 docs/를 본다
    code, out = run(["git", "-C", folder, "grep", "-h", "-a", "-o", "--no-color", "-E", "ADR-[0-9]{3,}", commit, "--", ":/docs"])
    if code > 1 or code < 0:  # 1은 못 찾음
        raise Unread("docs/를 읽지 못함")
    return [(n, "") for n in numbers(out)]


def from_prs(folder, base, prs) -> list:
    commit = fetch_base(folder, base)
    fetch_heads(folder, prs)
    found, lost = [], []
    for pr in prs:
        tag = f"PR #{pr['number']}"
        fork = git_out(folder, "merge-base", commit, pr["headRefOid"])
        diff = fork and git_out(folder, "diff", "--text", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-relative",
                                "-U0", fork.strip(), pr["headRefOid"], "--")
        if diff is None:
            lost.append(tag)
            continue
        added = "\n".join(line for line in diff.split("\n") if line.startswith("+"))
        found += [(n, tag) for n in numbers(pr["body"]) + numbers(added)]
    if lost:
        raise Unread("더한 줄을 읽지 못함: " + " · ".join(lost))
    return found


def ledger_file():
    """장부 파일. 지휘 자리를 안 쓰면 None. 설정이 깨진 것은 안 쓰는 것과 다르다(conductor.seat은 둘을 가르지 않는다)."""
    path = conductor._path()
    if not os.path.lexists(path):
        return None
    cfg = conductor.load()
    if cfg is None:
        raise Unread("지휘 설정 파일을 읽지 못함")
    if "seat" not in cfg:
        return None
    seat = conductor.seat()
    if seat is None:
        raise Unread("지휘 설정의 seat 칸이 틀림")
    return seat / "ledger.jsonl"


def ledger_numbers(text) -> list:
    """장부 글 한 줄 → [(번호, 바로 앞 낱말, 글에서의 자리)]. 뒤에 이어 적은 번호의 앞 낱말과 자리는 첫 번호의 것이다."""
    out = []
    for m in LEDGER_ADR_RE.finditer(text):
        words = re.findall(r"[A-Za-z0-9._-]+(?=[\s`'\"(\[「]*$)", text[:m.start()])
        word = words[-1].lower() if words else ""
        top = int(m.group(1))
        out.append((top, word, m.start()))
        after = LEDGER_NEXT_RE.match(text, m.end())
        while after:
            n = int(after.group(1))
            if top < n <= top + NEAR:
                top = n
                out.append((n, word, m.start()))
            after = LEDGER_NEXT_RE.match(text, after.end())
    return out


def from_ledger(slug) -> list:
    path = ledger_file()
    if path is None:
        return []
    try:
        rows, bad = track_ledger._parse(path.read_bytes())
    except OSError:
        raise Unread("장부 파일이 없거나 읽지 못함")
    if bad:
        raise Unread("못 읽은 줄이 있음: " + " · ".join(f"{i}행" for i, _ in bad))

    me = (slug or "").lower()
    mine = me.split("/")[-1]
    mine_re = re.compile(rf"(?<![a-z0-9_-]){re.escape(mine)}(?![a-z0-9_-])")
    others = {x.lower().split("/")[1] for r in rows for x in r.get("링크", []) if track_ledger.REPO_RE.fullmatch(x)} - {mine}
    def names_re(names):
        # 긴 이름을 앞에 둔다. 짧은 이름이 점으로 이어진 긴 이름(foo · foo.js)의 앞토막을 먼저 잡지 않게 한다
        return re.compile(rf"(?<![a-z0-9_-])(?:{'|'.join(map(re.escape, sorted(names, key=len, reverse=True)))})(?![a-z0-9_-])", re.I)

    other_re, any_re = names_re(others) if others else None, names_re(others | {mine})

    found, opened = [], {}  # opened: 트랙 이름 → 그 이름으로 마지막에 연 줄의 링크. 이름은 다시 쓰인다
    for r in rows:
        if r["종류"] == "트랙" and "닫는 줄" not in r:
            opened[r["트랙"]] = r.get("링크", [])
        links = opened.get(r.get("트랙"), [])
        own = [] if r["종류"] == "트랙" else r.get("링크", [])
        # owner/repo 꼴이 아닌 링크가 있으면 가릴 수 없다
        elsewhere, own_elsewhere = (bool(xs) and all(track_ledger.REPO_RE.fullmatch(x) and x.lower() != me for x in xs)
                                    for xs in (links, own))
        strict = own_elsewhere and (elsewhere or not links)  # 줄의 링크와 트랙의 링크가 다른 말을 하면 가릴 수 없다
        for text in (r.get("글", ""), r.get("제목", "")):
            named = mine_re.search(text.lower())
            for n, word, at in ledger_numbers(text):
                if word in others:
                    continue
                if strict:  # 줄이 다른 레포만 가리킨다. 번호에 가장 가까운 앞쪽 레포 이름이 이 레포일 때만 센다
                    mine_near = [x.lower() for x in any_re.findall(text[:at])][-1:] == [mine]
                elif not links and not own and not named and other_re is not None:
                    mine_near = not other_re.search(text[:at])  # 링크가 없어 줄로는 못 가른다. 번호 앞의 글로 가른다
                else:
                    mine_near = bool(named) or not elsewhere
                if mine_near:
                    found.append((n, f"#{r['번호']}"))
    return found


# ---- 판정

def main(argv) -> int:
    p = argparse.ArgumentParser(prog="next_adr.py", allow_abbrev=False, description="다음 ADR 번호를 낸다")
    for name, what in (("--repo", "레포 폴더"), ("--base", "기준 브랜치"), ("--hub", "허브의 그 레포 목록 파일")):
        p.add_argument(name, required=True, help=what)
    a = p.parse_args(argv)

    def prs():  # 목록을 먼저 받는다. 그 뒤에 머지된 PR은 새로 받는 기준 브랜치에 들어 있다
        return from_prs(a.repo, a.base, open_prs(slug_of(a.repo), ("number", "body", "headRefOid")))

    places = (("열린 PR", prs), ("기준 브랜치", lambda: from_base(a.repo, a.base)), ("허브 목록", lambda: from_hub(a.hub)),
              ("장부", lambda: from_ledger(slug_of(a.repo))))
    best, unread = 0, False
    for name, read in places:
        try:
            top, tag = max(read(), key=lambda x: x[0], default=(0, ""))
        except Unread as e:
            unread = True
            print(f"{name}: 못 읽음 ({e})", file=sys.stderr)
            continue
        best = max(best, top)
        print(f"{name}: " + (f"ADR-{top:03d}" + (f" ({tag})" if tag else "") if top else "없음"), file=sys.stderr)
    if unread or not best:
        print("번호를 내지 않음: " + ("못 읽은 곳이 있음" if unread else "하나도 못 찾음"), file=sys.stderr)
        return 1
    print(f"ADR-{best + 1:03d}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
