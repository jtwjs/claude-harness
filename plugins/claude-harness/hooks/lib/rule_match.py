"""셸 명령과 출력에 나온 레포 파일을 모으고, 걸리는 규칙과 보일 글을 고른다. rule_log.py 의 shell-rules 가 쓴다.

파일을 쓰지 않는다. 틀리는 방향은 「덜 보이는 쪽」이다. 셸이 무엇을 하는 명령인지 맞히지 않고 경로 글자와 cd 뒤 폴더만 본다.
경로 글자 하나에 처음 찾은 파일 하나다. 그 파일이 레포 밖이거나 안쪽의 다른 git 폴더(워크트리 · 서브모듈)에 있으면 버린다.
"""
import json
import os
import re
import sys

OUTPUT_LIMIT = 200_000    # 출력에서 경로를 찾는 앞부분의 글자 수
SHOW_LIMIT = 9_000        # 한 명령 뒤에 보이는 글의 상한(머리 줄까지)
SEGMENT_LIMIT = 45_000    # 압축과 압축 사이에 보이는 규칙 글의 상한
WORD = re.compile(r"[\w.@~+/\-\[\]$()]+")   # 경로로 볼 글자가 이어진 덩어리
HEAD = "방금 셸 명령에 나온 파일에 걸리는 이 레포의 규칙이다. 그 파일을 고치기 전에 읽고 따른다.\n"


def switched_on(root):
    """harness.json 의 hooks.shellRules 가 false 일 때만 끈다. 파일을 못 읽으면 안 돈다."""
    try:
        with open(os.path.join(root, ".claude", "harness.json"), encoding="utf-8") as f:
            config = json.load(f)
    except (OSError, ValueError):
        return False
    hooks = config.get("hooks") if isinstance(config, dict) else None
    return isinstance(config, dict) and not (isinstance(hooks, dict) and hooks.get("shellRules") is False)


def rule_index():
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts")
    if folder not in sys.path:
        sys.path.append(folder)
    import rule_index as found
    return found


def read_rules(root):
    """→ ([(규칙 파일, paths, 본문)], [(못 읽은 규칙 파일, 오류 종류)]). 이름 차례다. paths: 가 없는 규칙은 늘 실려서 뺀다. 링크는 안 따라간다."""
    top = os.path.join(root, ".claude", "rules")
    if os.path.islink(os.path.dirname(top)) or os.path.islink(top):
        return [], []
    files = sorted(os.path.join(d, n) for d, _, names in os.walk(top) for n in names if n.endswith(".md"))
    rules, broken = [], []
    for path in files:
        if os.path.islink(path):
            continue
        rel, index = os.path.relpath(path, root), rule_index()
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().lstrip("\ufeff").splitlines()
            head, start = index.read_head(lines)
        except (OSError, index.Bad) as e:
            broken.append((rel, type(e).__name__))
            continue
        body = "\n".join(lines[start:]).strip()
        if head.get("paths") and body:
            rules.append((rel, head["paths"], body))
    return rules, broken


def base_folders(command, cwd, root):
    """상대 경로를 푸는 폴더: 명령의 cd 폴더(뒤의 것부터) · 지금 폴더 · 레포 맨 위. 풀 수 없는 cd 는 빠진다."""
    folders = []
    if "cd" in command:
        import worktree_session
        folders = [p.base for p in reversed(worktree_session.pieces(command, cwd) or []) if p.base]
    return list(dict.fromkeys(os.path.realpath(f) for f in [*folders, cwd, root]))


def find_file(word, folders):
    """경로 글자 → 처음 찾은 파일의 실제 경로. 글자 그대로 · 바깥 괄호를 뗀 것 · git diff 의 앞 a/ b/ 를 뗀 것 차례로 본다."""
    bare = word.strip("()[]")
    for form in dict.fromkeys((word, bare, bare[2:] if bare.startswith(("a/", "b/")) else bare)):
        if form.startswith("~/"):
            form = os.path.expanduser(form)
        for folder in folders[:1] if os.path.isabs(form) else folders:
            path = os.path.join(folder, form)
            if os.path.isfile(path):
                return os.path.realpath(path)
    return None


def repo_files(root, words, folders, inner):
    """경로 글자들 → 레포 기준 경로 목록(나온 차례). inner 는 폴더마다 안쪽 git 폴더인지 적어 두는 사전이다."""
    top, out = os.path.realpath(root) + os.sep, {}

    def own(folder):
        if folder not in inner:
            path = os.path.join(top, folder)
            inner[folder] = not folder or (os.path.basename(folder) != ".git" and not os.path.lexists(os.path.join(path, ".git"))
                                           and own(os.path.dirname(folder)))
        return inner[folder]

    for word in dict.fromkeys(words):
        path = find_file(word, folders)
        if path and path.startswith(top) and own(os.path.dirname(path[len(top):])):
            out[path[len(top):]] = True
    return list(out)


def matches(root, cwd, command, output, rules, ignored):
    """→ [(규칙 파일, 본문, 걸린 파일)]. ignored 는 레포 기준 경로 목록을 받아 git 이 무시하는 것의 집합을 낸다.
    명령에 적힌 파일은 무시돼도 보고, 출력에만 나온 파일은 무시되면 뺀다. git 은 많아야 한 번 부른다."""
    hit, folders, inner = rule_index().hit, base_folders(command, cwd, root), {}
    named = repo_files(root, WORD.findall(command), folders, inner)
    known = set(named)
    printed = [f for f in repo_files(root, WORD.findall(output[:OUTPUT_LIMIT]), folders, inner) if f not in known]

    def first(paths, files):
        return next((f for f in files if hit(paths, f)), None)

    found = {rel: first(paths, named) for rel, paths, _ in rules}
    waiting = [(rel, paths) for rel, paths, _ in rules if not found[rel] and first(paths, printed)]
    if waiting:
        dropped = ignored(printed)
        printed = [f for f in printed if f not in dropped]
        found.update((rel, first(paths, printed)) for rel, paths in waiting)
    return [(rel, body, found[rel]) for rel, _, body in rules if found[rel]]


def choose(found, used):
    """→ (보일 글, [(규칙 파일, 까닭, 걸린 파일, 글자 수)]). used 는 이 구간에서 이미 보인 글자 수다. 보일 것이 없으면 빈 글이다.
    혼자서도 안 들어가거나 구간 상한을 넘는 본문은 이름 줄로 보인다. 이번에 자리가 모자란 것은 넘긴다(다음 명령에서 다시 고른다)."""
    text, shown = HEAD, []
    for rel, body, trigger in found:
        part, reason = f"\n## {rel} ({trigger})\n\n{body}\n", "shell"
        if len(HEAD) + len(part) > SHOW_LIMIT or used + len(part) > SEGMENT_LIMIT:
            part, reason = f"\n- {rel} ({trigger}): 글이 길어 이름만 보인다. 고치기 전에 이 파일을 읽는다.\n", "shell_name"
        if len(text) + len(part) > SHOW_LIMIT:
            continue
        text, used = text + part, used + len(part)
        shown.append((rel, reason, trigger, len(part)))
    return (text if shown else ""), shown
