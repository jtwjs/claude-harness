"""통째 담기 막기 본체(ADR-092). commit-sweep.sh 가 연결된 worktree 세션일 때만 부른다.

입력: 표준 입력의 PreToolUse(Bash) 훅 JSON. 막으면 stderr 알림 · stdout 첫 줄에 걸린 꼴 · 종료 2. 아니면 종료 0.
판정: worktree_session.pieces() 의 조각 가운데 git add · git commit 조각만 본다. 명령 글을 따로 풀어 읽지 않는다(R-7).
  대상: 조각의 지금 폴더와 git -C 로 푼 폴더의 git 최상위가 inside_roots() 의 폴더 하나와 같을 때만 본다(폴더 포함으로 견주지 않는다).
  git add: 옵션을 뺀 경로 낱말이 없거나 . 하나뿐이면 막는다. 옵션의 뜻은 읽지 않는다. --pathspec-from-file 이 있으면 통과한다.
  git commit: --all 이 있거나, 짧은 옵션 묶음에서 값을 받는 글자(m F C c t u S) 앞에 a 가 있으면 막는다.
    묶음이 m F C c t 로 끝나면 다음 낱말은 값이다. u S 는 값을 붙여서만 받아 다음 낱말을 그대로 읽는다.
틀리는 방향: 덜 막기. 조각을 못 읽음 · 대상 폴더를 못 풂 · git 조회 실패면 통과한다(R-6). 예외는 종료 1(껍데기가 통과로 바꾼다).
남는 구멍(ADR-092 결과): 조각 읽기가 틀린 꼴은 샌다(주석이 뒤에 붙은 줄 · 줄 이음으로 갈린 줄). git add ./ · :/ · * 는 겪지 않아 통과한다.
  주석이 뒤에 붙은 줄은 거꾸로 주석 속 글자로 막히기도 한다(예: git commit -m x # -a).
알림에 명령 원문 · 경로를 쓰지 않는다(R-8). 표준 라이브러리만 쓴다.
"""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worktree_session as ws  # noqa: E402
from shell_parse import git_sub  # noqa: E402

COMMIT_VALUE_NEXT = set("mFCct")  # 묶음 끝이면 다음 낱말이 값
COMMIT_VALUE_ATTACHED = set("uS")  # 값을 붙여서만 받는다
# 값을 다음 낱말로 받는 긴 옵션 — 다음 낱말(「- fix bar」 · 「-a <메일>」)을 옵션으로 읽지 않는다. =로 붙은 꼴은 한 낱말이다
COMMIT_LONG_VALUE = {"--message", "--file", "--author", "--date", "--template", "--reuse-message", "--reedit-message",
                     "--fixup", "--squash", "--trailer", "--cleanup", "--pathspec-from-file"}
ADD_FROM_FILE = "--pathspec-from-file"


def toplevel(path):
    try:
        r = subprocess.run(["git", "-C", path, "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return os.path.realpath(r.stdout.strip())


def add_sweeps(args):
    """git add 인자 → 막을 꼴 이름, 아니면 None."""
    if any(a == ADD_FROM_FILE or a.startswith(ADD_FROM_FILE + "=") for a in args):
        return None
    paths, i = [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            paths.extend(args[i + 1:])
            break
        if not (a.startswith("-") and a != "-"):
            paths.append(a)
        i += 1
    if not paths:
        return "git add(경로 없음)"
    if paths == ["."]:
        return "git add ."
    return None


def commit_sweeps(args):
    """git commit 인자 → 막을 꼴 이름, 아니면 None."""
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            break
        if a == "--all":
            return "git commit --all"
        if a in COMMIT_LONG_VALUE:
            i += 2
            continue
        if a.startswith("-") and not a.startswith("--") and len(a) > 1:
            for k, c in enumerate(a[1:], 1):
                if c == "a":
                    return "git commit -a"
                if c in COMMIT_VALUE_NEXT:
                    if k == len(a) - 1:
                        i += 1  # 다음 낱말은 값이다
                    break
                if c in COMMIT_VALUE_ATTACHED:
                    break
        i += 1
    return None


def block(kind):
    sys.stderr.write(
        f"🚫 [commit-sweep] 차단됨: 통째로 담는 꼴({kind})이다. 같이 쓰는 작업 폴더에서는 다른 세션이 아직 커밋하지 않은 변경까지 커밋에 쓸려 들어간다\n"
        "대신 할 일: `git add <경로>`로 자기 파일만 담고 커밋한다\n"
        "여전히 되는 것: `git commit -m` · 경로를 적은 `git add` · 경로를 적은 `git commit <경로> -m`\n"
    )
    print(kind)
    return 2


def check_bash(data, root):
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return 0
    cwd = data.get("cwd")
    cwd = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else root
    ps = ws.pieces(tool_input.get("command"), cwd)
    if not ps:
        return 0
    inside = None
    for p in ps:
        g = git_sub(p.words)
        if g is None or p.base is None:
            continue
        cdir, k = g
        if k >= len(p.words) or p.words[k] not in ("add", "commit"):
            continue
        sub, args = p.words[k], p.words[k + 1:]
        kind = add_sweeps(args) if sub == "add" else commit_sweeps(args)
        if kind is None:
            continue
        target = ws.resolve(cdir, p.base) if cdir is not None else p.base
        if target is None:
            continue
        top = toplevel(target)
        if top is None:
            continue
        if inside is None:
            inside = ws.inside_roots(root)
        if top in inside:
            return block(kind)
    return 0


def main():
    data = json.load(sys.stdin)
    if not isinstance(data, dict):
        return 0
    root = ws.session_root(data)
    if root is None:
        return 0
    if data.get("tool_name") not in (None, "Bash"):
        return 0
    return check_bash(data, root)


if __name__ == "__main__":
    try:
        rc = main()
    except Exception as e:  # 애매하면 통과(R-6) — 껍데기가 0 · 2 가 아닌 코드를 통과로 바꾸고 기록에 error 를 남긴다
        sys.stderr.write(f"⚠️ commit-sweep 오류({type(e).__name__}) — 통과시킨다\n")
        rc = 1
    sys.exit(rc)
