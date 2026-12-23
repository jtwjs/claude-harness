#!/usr/bin/env python3
"""머지 뒤 손으로 볼 것 — track_ledger.py done이 부른다 (하네스 레포 ADR-080).

머지된 PR마다 빠뜨리기 쉬운 일을 본다. 대상 레포에서 git fetch를 하는 것 말고는 읽기만 한다.
결과는 (표시, 글) 목록이다. 표시: ✅ 됨 · ⬜ 안 됨 · ❔ 확인 못 함. 끝을 막지 않는다.
"""
import json
import os
import re
import signal
import subprocess
from datetime import datetime
from pathlib import Path

GIT_TIMEOUT_S = 15
PLUGIN_JSON = "plugins/claude-harness/.claude-plugin/plugin.json"
MARKS = {True: "✅", False: "⬜", None: "❔"}


def run(args, timeout):
    """명령의 출력. 실패하면 None. 시간이 지나면 자식까지 끝내고 subprocess.TimeoutExpired."""
    p = subprocess.Popen([str(a) for a in args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, start_new_session=True,
                         env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
        raise
    return out.decode("utf-8", "replace").strip() if p.returncode == 0 else None


def git(folder, *args):
    return run(["git", "-C", folder, *args], GIT_TIMEOUT_S) if folder else None


def repo_folder(repo: str, folders):
    """origin이 owner/repo인 대상 레포 폴더. 없으면 None."""
    for f in folders:
        url = git(f, "remote", "get-url", "origin") if Path(f).is_dir() else None
        m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", url or "")
        if m and m.group(1).lower() == repo.lower():
            return f
    return None


def installed_version():
    try:
        data = json.loads((Path.home() / ".claude/plugins/installed_plugins.json").read_text(encoding="utf-8"))
        entry = next(v for k, v in data["plugins"].items() if k.startswith("claude-harness@"))
        return (entry[0] if isinstance(entry, list) else entry)["version"]
    except (OSError, ValueError, LookupError, TypeError, AttributeError, StopIteration):
        return None


def _release(folder):
    raw = git(folder, "show", f"origin/main:{PLUGIN_JSON}")
    want, have = json.loads(raw)["version"] if raw else None, installed_version()
    return (want == have if want and have else None), f"릴리스: main {want or '모름'} · 설치본 {have or '모름'}"


def _kits(folder):
    tag = git(folder, "describe", "--tags", "--abbrev=0", "--match", "kits-v*", "origin/main")
    n = git(folder, "rev-list", "--count", f"{tag}..origin/main", "--", "kits") if tag else None
    if n is None:
        return None, "시작 틀 태그: 못 읽음"
    return n == "0", f"시작 틀 태그: {tag} 뒤로 안 나간 커밋 {n}개"


def _branch(folder, branch):
    left = git(folder, "branch", "--list", branch)
    return (None if left is None else not left), f"브랜치 · 작업 폴더 정리: {branch}"


def _rules(body):
    """PR 본문의 규칙 후보 줄. 「규칙 후보」가 든 줄과, 제목에 그 말이 든 절의 목록 줄. 「다음 후보」 줄과 코드 울타리 안은 세지 않는다."""
    found, inside, fenced = [], False, False
    for line in (body or "").splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif fenced:
            continue
        elif line.startswith("#"):
            inside = "규칙 후보" in line
        elif ("규칙 후보" in line or (inside and re.match(r"\s*(?:[-*]|\d+\.)\s", line))) \
                and not re.search(r"후보\s*:?\s*없음", line):
            found.append(line.strip())
    return found


def pr_checks(gh, repo, number, folders, gh_timeout) -> list:
    """머지된 PR 하나."""
    raw = run([gh, "pr", "view", number, "-R", repo, "--json", "headRefName,files,title,body"], gh_timeout)
    if raw is None:
        return [(None, f"{repo}#{number}: PR을 못 읽음")]
    pr = json.loads(raw)
    out = [(True, f"{repo}#{number} {pr['title']}")]

    def add(what, fn, *args):
        try:
            out.append(fn(*args))
        except Exception:  # noqa: BLE001 — 확인 하나의 실패가 다른 확인을 막지 않게
            out.append((None, f"{what}: 확인 못 함"))

    paths = [f["path"] for f in pr["files"]]
    folder = repo_folder(repo, folders)
    plugin, kits = (any(p.startswith(x) for p in paths) for x in ("plugins/claude-harness/", "kits/"))
    if plugin or kits:
        try:
            fresh = git(folder, "fetch", "-q", "--tags", "origin") is not None
        except subprocess.TimeoutExpired:
            fresh = False
        if not fresh:  # 옛 origin/main으로 판정하지 않는다
            out.append((None, "릴리스 · 시작 틀 태그: 레포를 새로 받지 못함"))
        else:
            if plugin:
                add("릴리스", _release, folder)
            if kits:
                add("시작 틀 태그", _kits, folder)
    if any(p.startswith("dotfiles/") for p in paths):
        out.append((None, "dotfiles가 바뀜: 이 맥에 깔았는지 본다"))
    add("브랜치 · 작업 폴더 정리", _branch, folder, pr["headRefName"])
    rules = _rules(pr.get("body"))
    out.append((not rules, f"PR 본문의 규칙 후보 {len(rules)}줄" + (": 옮겼는지 본다" if rules else "")))
    return out + [("", x) for x in rules]


def checklist_checks(projects, track, merged_at: datetime) -> list:
    """그 트랙의 체크리스트 중, 마지막 머지 뒤에 안 고쳤고 안 끝난 것. projects가 None이면 못 읽은 것."""
    if projects is None or any(p["steps_failed"] or p["steps_bad"] for p in projects):
        return [(None, "체크리스트: 다 못 읽음")]
    if not any(th["name"].startswith(f"{track} · ") for p in projects for th in p["threads"]):   # 보관한 것도 찾은 것이다
        return [(None, "체크리스트: 이 트랙의 스레드를 못 찾음")]
    old = []
    for p in projects:
        for th in p["threads"]:
            got = p["steps"].get(str(th["id"]))
            if got is None or th["archived"] or not th["name"].startswith(f"{track} · "):
                continue
            left = [s["step"] for s in got["steps"] if s["status"] in ("doing", "waiting")]
            if left and (got["updated_at"] or 0) < merged_at.timestamp():
                old.append(left[0])
    return [(not old, "체크리스트: " + ("머지 전 그대로인 것이 있다" if old else "머지 뒤 안 고친 것 없음"))] + [("", x) for x in old]


def _brief_title(path):
    """지시문이 무엇을 맡긴 글인지: 첫 제목 줄, 없으면 첫 글 줄. 링크거나 못 읽으면 빈 글."""
    try:
        if path.is_symlink():
            return ""
        with open(path, "rb") as f:
            lines = [x.strip() for x in f.read(4096).decode("utf-8", "ignore").splitlines()]
    except OSError:
        return ""
    lines = [x for x in lines if x.strip("-# ")]
    head = next((x for x in lines if x.startswith("#")), lines[0] if lines else "")
    head = head.lstrip("#").strip()[:80]
    return f" 「{head}」" if head else ""


def brief_check(seat, repos, track) -> list:
    left = [n + _brief_title(Path(seat) / "docs" / n) for n in (f"brief-{r.split('/')[-1]}-{track}.md" for r in repos)
            if (Path(seat) / "docs" / n).exists()]
    return [(not left, "지시문 치우기" + (f" {len(left)}개 (트랙이 다 끝났으면)" if left else ""))] + [("", x) for x in left]
