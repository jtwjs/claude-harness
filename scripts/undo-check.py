#!/usr/bin/env python3
"""고친 조각(git diff -U0의 덩어리 하나)을 임시 사본에서 하나씩 되돌리고, 이어진 시험이 잡는지 본다.

지금 폴더의 레포를 본다. 작업 폴더의 파일은 바꾸지 않는다. 안 잡힌 조각이 있어도 막지 않고 보여 주기만 한다.
시험은 장면 모음(scripts/hook-scenes.py)의 장면 · 사본 짝 검사와 dotfiles/tests/의 파일이다. 한 번에 넷까지 돈다.

쓰는 법: python3 scripts/undo-check.py [<기준 커밋>]
  기준 커밋을 안 주면 기준 브랜치(origin/<이름>)와 갈라진 자리를 쓴다
  결과는 표준 출력, 진행은 표준 오류로 나온다. 큰 PR이면 10분 넘게 돈다
종료 코드: 0 끝까지 돌았다 · 1 중간에 끊겼다 · 2 시작하지 못했다(까닭은 표준 오류)

못 잡는 것:
- 새로 쓴 블록 안의 안전장치: 블록째 되돌리면 다른 시험이 먼저 실패해 「잡힘」이나 「모름」으로 나온다
- 처음부터 안 만든 안전장치: 되돌릴 조각이 없다
- 두 곳이 겹쳐 막는 것: 하나를 되돌려도 시험이 통과해 「안 잡힘」으로 나오지만 빈자리가 아니다
- 훅이 오류를 통째로 삼키는 곳: 깨진 코드가 「잡힘」으로 샐 수 있다
- 이름이 안 나오는 이어짐: 고르기가 놓친다. 그래서 「안 잡힘」은 지키는 시험이 없다는 증거가 아니다
- yaml 문법: 표준 라이브러리로 읽지 못한다. 깨진 yaml이 「잡힘」으로 샐 수 있다
- 셸과 yaml의 글 묶음 안에 있는 # 줄: 주석으로 보고 시험을 안 돌린다. 「뜻이 안 바뀜」에 자리가 나온다
"""
import ast
import builtins
import contextlib
import dis
import json
import os
import queue
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import types
import warnings
from collections import Counter, namedtuple
from concurrent.futures import FIRST_EXCEPTION, ThreadPoolExecutor, wait

BASE_BRANCH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "plugins/claude-harness/scripts/base-branch.sh")
CODE_EXT = (".py", ".sh", ".yaml", ".yml", ".json")
SCENES_FILE = "scripts/hook-scenes.py"
DOT_TESTS = "dotfiles/tests/"
# 시험 파일과, PR 전에 지우는 작업 기록
SKIP_PATHS = (SCENES_FILE, DOT_TESTS, "phases/")
# 경로로 가린다. 이름으로 가리면 버전 파일이 아닌 templates/.claude/harness.json도 빠진다.
VERSION_FILES = (".claude/harness.json", ".claude-plugin/marketplace.json",
                 "plugins/claude-harness/.claude-plugin/plugin.json")
# 사용자 git 설정이 덩어리를 합치거나 patch 꼴을 바꾸지 못하게 값을 다 적는다.
DIFF = ("-c", "core.quotePath=false", "diff", "-U0", "--no-renames", "--inter-hunk-context=0",
        "--diff-algorithm=myers", "--no-color", "--no-ext-diff", "--no-textconv",
        "--src-prefix=a/", "--dst-prefix=b/")

WORKERS = 4  # 한 번에 도는 시험 수. 조각 하나의 시험은 차례로 돈다
HUNK_TIMEOUT = 600  # 조각 하나의 시험을 끊는 시간(초)
CAUGHT, MISSED, SAME, UNKNOWN = "잡힘", "안 잡힘", "뜻이 안 바뀜", "모름"
BROKEN_WORDS = re.compile(r"\b(NameError|UnboundLocalError|AttributeError|TypeError|ImportError|ModuleNotFoundError"
                          r"|SyntaxError|IndentationError)\b")

# old_line · new_line은 덩어리가 시작하는 줄 번호, patch는 이 조각만 든 patch 글이다.
# head는 지금 파일의 글, want는 이 조각만 되돌린 글(새 파일이면 None)이다.
Piece = namedtuple("Piece", "path old_line new_line patch head want")
# kind는 scene · copy · file, ref는 장면 모음 안의 차례나 파일 이름
Test = namedtuple("Test", "kind ref name")
# note는 안 잡힘이면 돈 시험 수, 잡힘이면 실패한 시험, 모름이면 까닭
Result = namedtuple("Result", "kind note")


class CannotStart(Exception):
    """시작하지 못한 까닭. 종료 2가 된다."""


class CannotJudge(Exception):
    """조각 하나를 재지 못한 까닭. 그 조각이 「모름」이 된다."""


class Stopped(Exception):
    """사람이나 신호가 끊었다."""


def run(cwd, argv, stdin=None):
    """(종료 코드, 출력, 오류). 줄바꿈 글자와 UTF-8이 아닌 바이트를 그대로 둔다."""
    r = subprocess.run(argv, cwd=cwd, capture_output=True, input=(stdin or "").encode("utf-8", "surrogateescape"),
                       start_new_session=True)  # Ctrl-C가 이 명령만 죽여 「되돌리지 못함」으로 세지 않게 한다
    return (r.returncode, r.stdout.decode("utf-8", "surrogateescape"),
            r.stderr.decode("utf-8", "replace").strip())


def git(cwd, *args, stdin=None):
    return run(cwd, ["git", *args], stdin)


def must_git(cwd, *args):
    code, out, err = git(cwd, *args)
    if code:
        raise CannotStart(f"git이 실패함: {err or f'종료 {code}'}")
    return out


def forget_repo():
    """부른 쪽이 정해 둔 레포(GIT_DIR 등)를 환경에서 지운다. 남기면 사본에서 부른 git이 그 레포를 고친다."""
    try:
        code, out, err = git(None, "rev-parse", "--local-env-vars")
    except OSError as e:
        raise CannotStart(f"git을 못 부름: {e}") from None
    if code or not out.split():
        raise CannotStart(f"지울 git 환경 변수의 목록을 못 받음: {err or f'종료 {code}'}")
    for name in out.split():
        os.environ.pop(name, None)


def find_root():
    code, out, _ = git(os.getcwd(), "rev-parse", "--show-toplevel")
    if code:
        raise CannotStart("지금 폴더가 git 레포가 아니다")
    return out.removesuffix("\n")


def find_base(root, arg):
    if arg:
        code, out, _ = git(root, "rev-parse", "--verify", "--quiet", "--end-of-options", arg + "^{commit}")
        if code:
            raise CannotStart(f"기준 커밋을 못 찾음: {arg}")
        return out.strip()
    r = subprocess.run(["bash", BASE_BRANCH, root], capture_output=True, text=True)
    if r.returncode:
        raise CannotStart(r.stderr.strip() or "기준 브랜치를 못 정함")
    ref = "origin/" + r.stdout.strip()
    code, out, _ = git(root, "merge-base", ref, "HEAD")
    if code:
        raise CannotStart(f"{ref}와 갈라진 자리를 못 찾음. 기준 커밋을 직접 준다")
    return out.strip()


def check_clean(root):
    out = must_git(root, "--no-optional-locks", "status", "--porcelain", "-z", "--no-renames",
                   "--untracked-files=all")
    dirty = [e for e in out.split("\0") if e]
    if dirty:
        raise CannotStart("커밋하지 않은 변경이나 추적하지 않는 파일이 있다. 커밋하거나 치운 뒤 돌린다\n"
                          + "\n".join("  " + e for e in dirty))


def changed_files(root, base):
    """바뀐 파일마다 (옛 권한, 새 권한, 옛 blob, 새 blob, 상태, 경로)."""
    out = must_git(root, "diff", "--raw", "-z", "--no-abbrev", "--no-renames", base, "HEAD")
    parts = out.split("\0")
    return [(*meta.lstrip(":").split(" "), path) for meta, path in zip(parts[::2], parts[1::2])]


def is_target(path):
    return path.endswith(CODE_EXT) and not path.startswith(SKIP_PATHS) and path not in VERSION_FILES


def cut(mark):
    """덩어리 머리의 `-12,3` · `+12`를 (시작 줄 번호, 앞에서 센 시작 자리, 끝 자리)로."""
    line, _, count = mark[1:].partition(",")
    line, count = int(line), int(count or 1)
    start = line - 1 if count else line  # 줄이 0개면 번호는 「그 줄 뒤」다
    return line, start, start + count


def split_hunks(path, diff, before, head):
    """파일 하나의 diff를 조각으로 나눈다. before는 기준 커밋의 글이고, 새 파일이면 None이다."""
    lines = diff.split("\n")  # splitlines는 \r · \f에서도 끊어 patch를 깨뜨린다
    starts = [i for i, ln in enumerate(lines) if ln.startswith("@@ ")]
    if not starts:
        return []
    # 권한 줄은 뺀다. 남기면 조각을 되돌릴 때 권한도 같이 돌아간다.
    top = [ln for ln in lines[:starts[0]] if not ln.startswith(("old mode ", "new mode ", "index "))]
    old_text, new_text = keep_ends(before or ""), keep_ends(head)
    found = []
    for start, end in zip(starts, starts[1:] + [len(lines) - 1]):  # 맨 끝은 마지막 줄바꿈 뒤의 빈 글이다
        mark, old, new, rest = lines[start].split(" ", 3)
        old_line, old_from, old_to = cut(old)
        new_line, new_from, new_to = cut(new)
        want = None
        if before is not None:
            want = "".join(new_text[:new_from] + old_text[old_from:old_to] + new_text[new_to:])
        # git apply -R은 옛 줄 번호를 되돌릴 자리로 쓴다. 이 조각만 되돌리면 앞 조각이 민 만큼 어긋나, 오류 없이
        # 다른 줄에 되돌린다. 그래서 옛 줄 번호를 지금 파일의 자리로 바꾼다. 새 파일(-0,0)은 그대로 둔다.
        if old != "-0,0":
            old = f"-{new_from + 1}" + old[len(str(old_line)) + 1:]
        header = " ".join((mark, old, new, rest))
        found.append(Piece(path, old_line, new_line, "\n".join([*top, header, *lines[start + 1:end]]) + "\n", head, want))
    return found


def keep_ends(text):
    return re.findall(r"[^\n]*\n|[^\n]+", text)


def pieces(root, base):
    """(조각 목록, 안 본 파일 목록). 바뀐 파일은 둘 가운데 한 곳에 꼭 나온다."""
    files = changed_files(root, base)
    removed = Counter(old for _, _, old, _, status, _ in files if status == "D")
    found, unseen = [], []
    for old_mode, new_mode, old, new, status, path in files:
        renamed = status == "A" and removed[new] > 0
        if renamed:
            removed[new] -= 1
        regular = new_mode.startswith("100") and (status == "A" or old_mode.startswith("100"))
        hunks = []
        if regular and not renamed and old != new and is_target(path):
            hunks = split_hunks(path, must_git(root, *DIFF, base, "HEAD", "--", ":(top,literal)" + path),
                                None if status == "A" else must_git(root, "cat-file", "blob", old),
                                must_git(root, "cat-file", "blob", new))
        found += hunks
        if not hunks:
            unseen.append(path)
    if not found:
        raise CannotStart("바뀐 조각이 0개다" + "".join(f"\n  안 본 파일: {p}" for p in unseen))
    return found, unseen


def read_text(path):
    """파일의 글. 없으면 None. 줄바꿈 글자와 UTF-8이 아닌 바이트를 그대로 둔다."""
    try:
        with open(path, encoding="utf-8", errors="surrogateescape", newline="") as f:
            return f.read()
    except FileNotFoundError:
        return None


def undo(copy, piece):
    """사본에서 이 조각만 되돌린다. 되돌렸으면 빈 글, 못 되돌렸으면 까닭."""
    code, _, err = git(copy, "apply", "-R", "--unidiff-zero", "--whitespace=nowarn", "-", stdin=piece.patch)
    if code:
        return f"되돌리지 못함: {err or f'종료 {code}'}"
    # git apply는 틀린 줄에 넣고도 0으로 끝난다. patch를 거치지 않고 만든 답과 견준다.
    if read_text(os.path.join(copy, piece.path)) != piece.want:
        return "되돌리지 못함: 되돌린 글이 기준 커밋의 줄을 끼워 넣은 글과 다르다"
    return ""


# ── 뜻 견주기 · 깨진 것 확인 ─────────────────────────────────────────────
def drop_docs(tree):
    """ast에서 문서 글을 뺀다."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) \
                and ast.get_docstring(node, clean=False) is not None:
            del node.body[0]


def parse(text):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return ast.parse(text)


def same_meaning(path, before, after):
    """주석이나 문서 글만 다른가. 읽지 못하면 다르다고 본다."""
    if before is None:
        return False
    try:
        if path.endswith(".py"):
            trees = parse(before), parse(after)
            for tree in trees:
                drop_docs(tree)
            return ast.dump(trees[0]) == ast.dump(trees[1])
        if path.endswith(".json"):  # 값끼리 견주면 1과 true가 같다고 나온다
            return json.dumps(json.loads(before), sort_keys=True) == json.dumps(json.loads(after), sort_keys=True)
    except (SyntaxError, ValueError):
        return False

    def code(text):  # #! 줄은 돌리는 셸을 정해서 주석이 아니다
        return [ln for ln in text.split("\n") if ln.strip() and not re.match(r"\s*#(?!!)", ln)]
    return code(before) == code(after)


def unknown_names(text):
    """어디에도 정의가 없는 전역 이름."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        top = compile(text, "<되돌린 글>", "exec", dont_inherit=True)
    defined = set(dir(builtins)) | {"__file__", "__path__", "__builtins__", "__annotations__"}
    wanted, todo = set(), [top]
    while todo:
        code = todo.pop()
        ops = list(dis.get_instructions(code))
        stored = {i.argval for i in ops if i.opname in ("STORE_NAME", "STORE_GLOBAL")}
        if code is top:
            defined |= stored
        defined |= {i.argval for i in ops if i.opname == "STORE_GLOBAL"}
        wanted |= {i.argval for i in ops
                   if i.opname in ("LOAD_GLOBAL", "LOAD_NAME", "LOAD_FROM_DICT_OR_GLOBALS") and i.argval not in stored}
        todo += [c for c in code.co_consts if isinstance(c, types.CodeType)]
    return wanted - defined


def broken_code(piece):
    """되돌린 글이 깨졌으면 까닭, 아니면 빈 글."""
    path, text = piece.path, piece.want
    if text is None:
        return "새 파일이라 되돌리면 파일이 없다"
    try:
        if path.endswith(".py"):
            parse(text)
            new = unknown_names(text) - unknown_names(piece.head)
            if new:
                return "정의 없는 이름이 생김: " + ", ".join(sorted(new))
        elif path.endswith(".json"):
            json.loads(text)
    except (SyntaxError, ValueError) as e:
        return f"문법이 깨짐: {e}"
    if path.endswith(".sh"):
        code, _, err = run(None, ["bash", "-n"], text)
        if code:
            return "문법이 깨짐: " + (err.splitlines() or [f"종료 {code}"])[0]
    return ""


# ── 시험 고르기 ─────────────────────────────────────────────────────────
def strings(tree):
    return "\n".join(n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str))


def spoken(path, text):
    """코드가 부르는 것이 드러나는 글(주석과 문서 글은 뺀다)과, 파이썬이면 불러오는 모듈 이름."""
    if path.endswith(".py"):
        try:
            tree = parse(text)
        except (SyntaxError, ValueError):
            return text, set()
        drop_docs(tree)
        modules = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                for name in [getattr(n, "module", None) or "", *(a.name for a in n.names)]:
                    modules |= set(name.split("."))
        return strings(tree), modules
    return "\n".join(ln for ln in text.split("\n") if not ln.lstrip().startswith("#")), set()


def says(text, name):
    """글에 이 파일 이름이 나오나. test_seat.py를 seat.py로 읽지 않는다."""
    return re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", text) is not None


def calls(path, text, modules, name):
    if says(text, name):
        return True
    stem, ext = os.path.splitext(name)
    if ext != ".py":
        return False
    # 셸 안에 적은 파이썬은 글자로 찾는다
    return stem in modules or (path.endswith(".sh")
                               and re.search(rf"\b(?:import|from)\b[^\n;]*\b{re.escape(stem)}\b", text) is not None)


class Picker:
    """조각이 든 파일의 이름에서 시작해, 그 이름을 부르는 파일의 이름을 따라가며 시험을 고른다."""

    def __init__(self, root, scenes, old_ids):
        self.scenes, self.old_ids = scenes, old_ids
        tracked = must_git(root, "ls-files", "-z", "--", "plugins", "scripts", "dotfiles").split("\0")
        self.callers, self.dot_tests = [], []
        for path in tracked:
            text = read_text(os.path.join(root, path)) if path.endswith((".py", ".sh")) else None
            if text is None or path == SCENES_FILE:
                continue
            if path.startswith(DOT_TESTS):
                if os.path.basename(path).startswith("test_"):
                    self.dot_tests.append((os.path.basename(path), text))
            else:
                self.callers.append((path, *spoken(path, text)))
        # 장면 표가 아닌 코드에 나오는 이름. 사본 짝 검사가 그 파일을 읽는다.
        tree = parse(read_text(os.path.join(root, SCENES_FILE)))
        drop_docs(tree)
        tree.body = [n for n in tree.body if not any(
            getattr(t, "id", "") == "SCENES" for t in [*getattr(n, "targets", []), getattr(n, "target", None)])]
        self.outside = strings(tree)

    def names(self, path):
        found, todo = set(), [os.path.basename(path)]
        while todo:
            name = todo.pop()
            if name in found:
                continue
            found.add(name)
            todo += [os.path.basename(p) for p, text, modules in self.callers if calls(p, text, modules, name)]
        return found

    def pick(self, path):
        """(고른 시험, 사본 짝 검사도 이 파일과 이어졌나). kits/의 시험은 kit CI가 돌린다."""
        if path.startswith("kits/"):
            return [], False
        own, names = os.path.basename(path), self.names(path)
        ranked = []
        for i, scene in enumerate(self.scenes):
            if any(says(scene["text"], n) for n in names):
                rank = 0 if scene["id"] not in self.old_ids else 1 if says(scene["text"], own) else 2
                ranked.append((rank, i, Test("scene", i, f"장면 {scene['id']}")))
        tests = [t for _, _, t in sorted(ranked)]
        tests += [Test("file", name, name) for name, text in self.dot_tests if any(says(text, n) for n in names)]
        return tests, says(self.outside, own)


# ── 시험 돌리기 ─────────────────────────────────────────────────────────
# 사본 안의 장면 모음을 이 프로세스 밖에서 불러 돌린다. 그 모듈은 자기 자리를 기준으로 훅을 찾는다.
# 인자: 사본 · 돌릴 시험(JSON, null이면 목록만 낸다) · 결과를 줄마다 적을 파일. 처음 실패한 시험에서 멈춘다.
CHILD = r'''
import importlib.util, json, os, subprocess, sys, traceback
root, todo, out = sys.argv[1], json.loads(sys.argv[2]), open(sys.argv[3], "w", encoding="utf-8", errors="backslashreplace")
def tell(row):
    out.write(json.dumps(row) + "\n")
    out.flush()
spec = importlib.util.spec_from_file_location("undo_check_scenes", os.path.join(root, "scripts", "hook-scenes.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
if todo is None:
    tell({"scenes": [{"id": s.get("id", "?"), "text": json.dumps(s, ensure_ascii=False, default=str)} for s in mod.SCENES],
          "copies": [name for name, _ in mod.COPIES]})
    sys.exit(0)
# 장면은 어긋난 기대만 돌려준다. 코드가 깨졌는지 보려면 훅이 낸 글과 훅 기록의 마지막 줄이 있어야 한다.
said, logged, real_run, real_log = [], [], subprocess.run, mod.last_log
def run(*a, **k):
    said.clear()
    r = real_run(*a, **k)
    said.extend(x if isinstance(x, str) else x.decode("utf-8", "replace") for x in (r.stdout, r.stderr) if x)
    return r
def last_log(log):
    got = real_log(log)
    logged[:] = [str(got)]
    return got
subprocess.run, mod.last_log = run, last_log
for kind, ref in todo:
    said.clear()
    logged.clear()
    notes = []
    try:
        bad = mod.run_scene(mod.SCENES[ref]) if kind == "scene" else mod.COPIES[ref][1]({}, notes)
    except Exception:
        bad = [traceback.format_exc()]
    tell({"bad": bool(bad), "skipped": any(n.startswith("건너뜀") for n in notes), "output": "\n".join([*bad, *said, *logged])})
    if bad:
        break
'''


class Runner:
    """시험을 새 프로세스 그룹에서 돌린다. 끊기면 그룹째 끝낸다."""

    def __init__(self, tmp):
        self.tmp = tmp
        self.env = {k: v for k, v in os.environ.items() if k != "SEAT_UNDER_TEST"}
        self.env["TMPDIR"] = os.path.join(tmp, "t")
        os.mkdir(self.env["TMPDIR"])
        self.lock, self.live, self.stopped, self.count = threading.Lock(), set(), False, 0

    def launch(self, cwd, argv, deadline):
        """(종료 코드, 나온 글). deadline이 None이면 끊지 않는다. 파이프를 쓰면 빠져나간 손자가 쥔 동안 끝나지 않아 파일로 받는다."""
        with tempfile.TemporaryFile(dir=self.tmp) as out:
            with self.lock:
                if self.stopped:
                    raise Stopped
                proc = subprocess.Popen(argv, cwd=cwd, env=self.env, stdin=subprocess.DEVNULL, stdout=out,
                                        stderr=subprocess.STDOUT, start_new_session=True)
                self.live.add(proc)
            try:
                code = proc.wait(None if deadline is None else max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                end_groups([proc])
                raise CannotJudge(f"{limit_text()} 넘김") from None
            except BaseException:  # 목록을 읽는 중에 끊기면 신호가 여기서 난다
                end_groups([proc])
                raise
            finally:
                with self.lock:
                    self.live.discard(proc)
            if self.stopped:
                raise Stopped
            out.seek(0)
            return code, out.read().decode("utf-8", "replace")

    def stop(self):
        with self.lock:
            self.stopped = True
            live = list(self.live)
        end_groups(live)

    def ask_scenes(self, copy, todo, deadline):
        """장면 모음을 불러 돌린 결과 줄들."""
        with self.lock:
            self.count += 1
            path = os.path.join(self.tmp, f"rows-{self.count}")
        code, output = self.launch(copy, [sys.executable, "-B", "-c", CHILD, copy, json.dumps(todo), path], deadline)
        rows = [json.loads(ln) for ln in (read_text(path) or "").splitlines()]
        if code:
            raise CannotJudge("시험이 시작하지 못했거나 도중에 끊김: " + (output.strip().splitlines() or [f"종료 {code}"])[-1])
        return rows

    def first_failure(self, copy, tests, deadline):
        """차례로 돌리다 처음 실패에서 멈춘다. (돈 시험마다 (시험, 건너뜀) 목록, 실패했나, 마지막 시험의 글)."""
        inside = [t for t in tests if t.kind != "file"]
        done, output = [], ""
        if inside:
            rows = self.ask_scenes(copy, [(t.kind, t.ref) for t in inside], deadline)
            done = [(t, r["skipped"]) for t, r in zip(inside, rows)]
            output = rows[-1]["output"]
            if rows[-1]["bad"]:
                return done, True, output
        for test in tests:
            if test.kind != "file":
                continue
            code, output = self.launch(copy, [sys.executable, "-B", "-m", "unittest", "discover", "-s", DOT_TESTS,
                                              "-p", test.ref], deadline)
            done.append((test, False))
            if code:
                return done, True, output
        return done, False, output


def groups_under(procs):
    """이 프로세스들과 자손이 든 프로세스 그룹. 시험이 띄운 자식이 따로 그룹을 만들기도 한다."""
    children, group = {}, {}
    for line in run(None, ["ps", "-axo", "pid=,ppid=,pgid="])[1].splitlines():
        pid, parent, own = map(int, line.split())
        children.setdefault(parent, []).append(pid)
        group[pid] = own
    todo, found = [p.pid for p in procs], {p.pid for p in procs}
    while todo:
        pid = todo.pop()
        found |= {group[pid]} if pid in group else set()
        todo += children.get(pid, [])
    return found - {os.getpgrp()}


def end_groups(procs):
    """자손까지 끝낸다. 먼저 SIGINT를 줘서 시험이 스스로 치우게 하고, 남은 것은 SIGKILL로 끝낸다."""
    if not procs:
        return
    groups = set()
    for sig, limit in ((signal.SIGINT, 3), (signal.SIGKILL, 10)):
        groups |= groups_under(procs)  # 부모가 먼저 끝나면 손자를 못 찾으니, 신호를 주기 전에 적어 둔다
        for group in groups:
            try:
                os.killpg(group, sig)
            except (ProcessLookupError, PermissionError):  # macOS는 이미 끝난 그룹에 PermissionError를 낸다
                pass
        until = time.monotonic() + limit
        for p in procs:
            try:
                p.wait(max(0, until - time.monotonic()))
            except subprocess.TimeoutExpired:
                pass


def limit_text():
    return f"{HUNK_TIMEOUT}초를" if HUNK_TIMEOUT % 60 else f"{HUNK_TIMEOUT // 60}분을"


# ── 조각 하나 재기 ──────────────────────────────────────────────────────
def judge(runner, piece, copy, clean, copies, picked, skipped):
    """조각 하나를 사본에서 되돌리고 시험을 돌려 가른다. skipped에는 스스로 건너뛴 검사의 이름을 더한다."""
    deadline = time.monotonic() + HUNK_TIMEOUT
    failed = undo(copy, piece)
    if failed:
        return Result(UNKNOWN, failed)
    same = same_meaning(piece.path, piece.want, piece.head)
    linked, copies_linked = ([], False) if same else picked
    todo, ran, dropped = [*copies, *linked], 0, []
    while todo:
        done, bad, output = runner.first_failure(copy, todo, deadline)
        skipped |= {t.name for t, skip in done if skip}
        ran += sum(not skip for _, skip in done)
        if not bad:
            break
        test, todo = done[-1][0], todo[len(done):]
        _, again, more = runner.first_failure(copy, [test], deadline)
        if again:
            _, clean_bad, usual = runner.first_failure(clean, [test], deadline)
        if not again or clean_bad:
            dropped.append(test.name)
            continue
        # 안 되돌려도 나오는 오류 이름은 그 시험이 일부러 만든 것이라 뺀다
        errors = set(BROKEN_WORDS.findall(output + more)) - set(BROKEN_WORDS.findall(usual))
        why = broken_code(piece) or (errors and f"시험 출력에 {', '.join(sorted(errors))}가 나옴")
        name = test.name
        if test.kind == "file":
            first = re.search(r"^(?:FAIL|ERROR): (\S+)", output, re.M)
            name += f" {first.group(1)}" if first else ""
        if why:
            return Result(UNKNOWN, f"코드가 깨져 실패함: {why} ({name})")
        return Result(CAUGHT, name + (" (yaml 문법은 못 봄)" if piece.path.endswith((".yaml", ".yml")) else ""))
    if dropped:
        return Result(UNKNOWN, "흔들리는 시험을 뺌: " + ", ".join(dropped))
    if same:
        return Result(SAME, "")
    if not linked and not copies_linked:
        return Result(UNKNOWN, "이어진 시험을 못 찾음")
    return Result(MISSED, ran)


def reset(copy, sha):
    """사본을 처음으로 돌린다. 무시 목록의 파일(__pycache__)도 지운다."""
    must_git(copy, "checkout", "-q", "-f", "--detach", sha)
    must_git(copy, "clean", "-q", "-ffdx")


def remove_tree(top):
    """임시 폴더를 지운다. 끊긴 장면이 권한을 막아 둔 폴더도 지운다."""
    for folder, names, _ in os.walk(top):
        for name in names:
            path = os.path.join(folder, name)
            if not os.path.islink(path):  # 링크를 따라가면 임시 폴더 밖의 권한을 바꾼다
                with contextlib.suppress(OSError):
                    os.chmod(path, 0o700)
    shutil.rmtree(top, ignore_errors=True)
    if os.path.exists(top):
        print(f"임시 폴더를 다 지우지 못함: {top}", file=sys.stderr)


def check_all(root, base, found, tmp, runner, results, skipped):
    """조각을 모두 잰다. results에 {조각 차례: 결과}를 채운다."""
    sha = must_git(root, "rev-parse", "HEAD").strip()
    copies = [os.path.join(tmp, name) for name in ("clean", *(f"c{i}" for i in range(min(WORKERS, len(found)))))]
    for copy in copies:
        must_git(tmp, "clone", "-q", "--no-tags", "--no-checkout", root, copy)
        reset(copy, sha)
    clean = copies[0]

    def listing():
        return runner.ask_scenes(clean, None, None)[0]
    try:
        reset(clean, base)
        old_ids = {s["id"] for s in listing()["scenes"]}
    except (CannotStart, CannotJudge):  # 차례를 정하는 데만 쓴다. 기준 커밋에 장면 모음이 없을 수 있다
        old_ids = set()
    reset(clean, sha)
    try:
        now = listing()
    except CannotJudge as e:
        raise CannotStart(f"장면 모음을 못 불러옴: {e}") from None
    picker = Picker(clean, now["scenes"], old_ids)
    picked = {path: picker.pick(path) for path in {p.path for p in found}}
    checks = [Test("copy", i, name) for i, name in enumerate(now["copies"])]

    todo = queue.SimpleQueue()
    for job in enumerate(found):
        todo.put(job)

    def work(copy):
        """사본 하나를 맡아 남은 조각을 하나씩 잰다. 사본을 기다리는 자리가 없어, 어떤 예외로 나가도 다른 스레드가 안 멈춘다."""
        while not runner.stopped:
            try:
                i, piece = todo.get_nowait()
            except queue.Empty:
                return
            try:
                result = judge(runner, piece, copy, clean, checks, picked[piece.path], skipped)
            except CannotJudge as e:
                result = Result(UNKNOWN, str(e))
            reset(copy, sha)
            results[i] = result
            print(f"[{len(results)}/{len(found)}] {result.kind} {piece.path}:{piece.new_line}", file=sys.stderr, flush=True)

    pool = ThreadPoolExecutor(WORKERS)
    try:
        for job in wait([pool.submit(work, copy) for copy in copies[1:]], return_when=FIRST_EXCEPTION).done:
            job.result()
    finally:
        runner.stop()
        pool.shutdown()


# ── 결과 ────────────────────────────────────────────────────────────────
def report(found, unseen, results, skipped):
    """결과 글. 네 수의 합이 잰 조각 수와 다르면 내지 않는다."""
    rows = {kind: [(found[i], r.note) for i, r in sorted(results.items()) if r.kind == kind]
            for kind in (CAUGHT, MISSED, SAME, UNKNOWN)}
    if sum(map(len, rows.values())) != len(results):
        raise RuntimeError(f"네 수의 합이 잰 조각 {len(results)}개와 다르다")
    out = ["못 잡는 것", __doc__.split("못 잡는 것:\n", 1)[1].strip(), ""]
    if len(results) != len(found):
        out.append(f"끝까지 못 돎: {len(found)}개 가운데 {len(results)}개. "
                   "다시 돌린다. 또 끊기면 이번 고침의 부분을 모두 손으로 지워 본다")
    out.append(f"조각 {len(found)}개 · " + " · ".join(f"{kind} {len(got)}" for kind, got in rows.items()))

    def section(title, lines):
        if lines:
            out.extend(["", title, *lines])

    def where(piece):
        return f"- {piece.path}:{piece.new_line}"
    missed = []
    for piece, ran in rows[MISSED]:
        lines = piece.patch.split("\n")
        body = lines[next(i for i, ln in enumerate(lines) if ln.startswith("@@ ")) + 1:-1]
        missed += [f"{where(piece)} 고른 시험 {ran}개가 못 잡음", *("    " + ln for ln in body)]
    section("안 잡힘: 장면을 더하기 전에 있는 장면인지 찾아본다. 안 더하면 까닭을 PR에 적는다", missed)
    section("모름: 손으로 지워 본다. 통째로 지우면 코드가 깨지는 조각과 새 파일은 부분으로 나눠 지운다",
            [f"{where(p)} {why}" for p, why in rows[UNKNOWN]])
    section("뜻이 안 바뀜: 셸 · yaml의 글 묶음 안에 있는 `#` 줄인지 훑는다. 글 묶음 안이면 손으로 지워 본다",
            [where(p) for p, _ in rows[SAME]])
    section("안 본 파일", [f"- {path}" for path in unseen])
    section("안 돌린 검사", [f"- {name}" for name in sorted(skipped)])
    section("잡힘: 실패한 시험이 그 조각을 보는 시험인지 훑는다", [f"{where(p)} {name}" for p, name in rows[CAUGHT]])
    return "\n".join(out)


def interrupt(signum, frame):
    """Ctrl-C와 SIGTERM. 치우는 동안 또 끊기지 않게 다음 신호는 무시한다."""
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, signal.SIG_IGN)
    raise Stopped


def main(argv):
    if len(argv) > 1 or any(a.startswith("-") for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        forget_repo()
        root = find_root()
        base = find_base(root, argv[0] if argv else "")
        check_clean(root)
        found, unseen = pieces(root, base)
    except CannotStart as e:
        print(f"시작하지 못함: {e}", file=sys.stderr)
        return 2
    results, skipped, tmp, code = {}, set(), None, 0
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, interrupt)
        tmp = os.path.realpath(tempfile.mkdtemp(prefix="undo-check-"))
        check_all(root, base, found, tmp, Runner(tmp), results, skipped)
    except Stopped:
        code = 1
    except CannotStart as e:
        if not results:
            print(f"시작하지 못함: {e}", file=sys.stderr)
            return 2
        print(f"도중에 멈춤: {e}", file=sys.stderr)
        code = 1
    except Exception:  # 오래 돈 결과를 버리지 않고 낸다
        traceback.print_exc()
        code = 1
    finally:
        for sig in (signal.SIGINT, signal.SIGTERM):
            signal.signal(sig, signal.SIG_IGN)
        if tmp:
            remove_tree(tmp)
    print(report(found, unseen, results, skipped))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
