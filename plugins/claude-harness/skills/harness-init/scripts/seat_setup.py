#!/usr/bin/env python3
"""지휘 자리 설치 — 바뀔 것을 보여 주고(plan), 승인받은 것만 쓴다(apply). 하네스 레포 ADR-029.

Usage:
    seat_setup.py plan  --seat <폴더> [--repo <폴더>]... [--second-brain <폴더> | --no-second-brain]
                        [--skip-missing-repos] [--move-seat]
    seat_setup.py apply <plan 과 같은 인자> --plan <확인값>

    인자에 없는 값은 지휘 설정(CLAUDE_CONDUCTOR_CONFIG 또는 ~/.claude/conductor.json)의 지금 값을 쓴다.
    연결할 것은 <세컨드브레인>/.claude/conductor-seat.json 에서 읽는다. 세컨드브레인에는 쓰지 않는다.

    종료 0: 계획을 냈다 · 다 썼다(바꿀 것 없음 포함)   1: 사람에게 물을 것이 있다
         2: 멈춤(쓴 것 없음)                         3: 쓰다가 실패(쓴 것 · 못 쓴 것을 stdout 에)
"""
import argparse
import copy
import difflib
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import NamedTuple, Optional

PLUGIN = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PLUGIN / "hooks" / "lib"))
import conductor  # noqa: E402  설정 위치 · ~ 펼치기. load() 는 「없음」과 「깨짐」을 가르지 않아 쓰지 않는다

TEMPLATES = PLUGIN / "templates" / "seat"
MANIFEST = Path(".claude") / "conductor-seat.json"
LIST_KEYS = ("imports", "skills")
KEYS = (*LIST_KEYS, "board", "hubs")
BOARD_TIMEOUT = 15
RUNNERS = {".sh": "bash ", ".py": "python3 "}  # 나머지 보드는 실행 권한으로 바로 돌린다
IMPORT_DEPTH = 4
IMPORT = re.compile(r"(?:^|\s)@((?:[^\s\\]|\\ )+)")  # Claude Code 2.1.332 와 같은 식
HOME_PREFIX = re.compile(r"^(?:~|\$HOME|\$\{HOME\})(?=/|$)")
FENCE = re.compile(r"[ \t]*(`{3,}|~{3,})(.*)")
INERT = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)|<!--")
LIST_ITEM = re.compile(r"[ \t]*(?:[-*+]|\d+[.)])[ \t]")


class Stop(Exception):
    """아무것도 쓰지 않고 멈춘다(종료 2)."""


class Doc(NamedTuple):
    path: Path
    raw: Optional[bytes]  # 파일이 없으면 None
    data: dict


class Op(NamedTuple):
    kind: str  # 폴더 · 파일 · 링크
    path: Path
    old: Optional[bytes] = None
    new: bytes = b""  # 파일이면 쓸 내용, 링크면 대상 경로


# ── 경로 ──

def real(p) -> Path:
    return Path(os.path.realpath(p))


def same(a, b) -> bool:
    """링크를 따라간 실제 위치가 같은가. 한글 자모 표기 · 대소문자만 다른 같은 파일은 samefile 이 잡는다."""
    if real(a) == real(b):
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def _under(p, root) -> bool:
    p = Path(os.path.normpath(p))
    return any(same(x, root) for x in (p, *p.parents))


def points_into(p, root) -> bool:
    """적힌 경로나 실제 경로가 root 안인가."""
    return _under(p, root) or _under(real(p), root)


def absolute(raw) -> Path:
    """인자 · 설정의 경로. 링크는 풀지 않는다(`..` 이 있으면 링크를 건너뛰지 않게 실제 경로로)."""
    p = Path(os.path.join(os.getcwd(), conductor._expand(raw)))
    return real(p) if ".." in p.parts else Path(os.path.normpath(p))


def expand(raw: str, base) -> Path:
    """연결 줄 · 훅에 적힌 경로."""
    return Path(os.path.join(base, HOME_PREFIX.sub(lambda _: os.path.expanduser("~"), raw)))


def home_relative(p) -> Optional[str]:
    """홈 아래면 홈 기준 상대 경로, 아니면 None. p 안의 링크는 풀지 않는다."""
    p, home = Path(p), Path(os.path.expanduser("~"))
    for h in (home, real(home)):
        if h in (p, *p.parents):
            return str(p.relative_to(h))
    return None


def portable(p) -> str:
    rel = home_relative(p)
    if rel is None:
        return str(p)
    return "~" if rel == "." else "~/" + rel


# ── 읽기 ──

def read_bytes(path) -> Optional[bytes]:
    try:
        return Path(path).read_bytes()
    except FileNotFoundError:
        return None


def decode(path, raw: bytes) -> str:
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Stop(f"{path} 를 UTF-8 로 읽을 수 없다({e.start}번째 바이트)")


def read_json(path) -> Doc:
    """없으면 raw=None · data={}. 깨졌거나 객체가 아니면 Stop."""
    path = Path(path)
    raw = read_bytes(path)
    if raw is None:
        return Doc(path, None, {})

    def unique(pairs):
        out = dict(pairs)
        if len(out) != len(pairs):  # 그대로 다시 쓰면 앞에 적은 값이 사라진다
            raise Stop(f"{path} 에 같은 이름의 칸이 두 번 있다")
        return out

    try:
        data = json.loads(decode(path, raw), object_pairs_hook=unique)
    except json.JSONDecodeError as e:
        raise Stop(f"{path} 를 JSON 으로 읽을 수 없다 — {e.lineno}:{e.colno} {e.msg}")
    need(isinstance(data, dict), path, "맨 바깥", "객체")
    return Doc(path, raw, data)


def need(ok: bool, path, key: str, kind: str):
    if not ok:
        raise Stop(f"{path} 의 {key} 값은 {kind}여야 한다")


def _strings(value) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def load_config() -> Doc:
    doc = read_json(os.path.abspath(conductor._path()))
    cfg, brain = doc.data, doc.data.get("secondBrain", {})
    need(isinstance(cfg.get("seat", ""), str), doc.path, "seat", "문자열")
    need(_strings(cfg.get("repos", [])), doc.path, "repos", "문자열 목록")
    need(isinstance(brain, dict), doc.path, "secondBrain", "객체")
    need(isinstance(brain.get("path", ""), str), doc.path, "secondBrain.path", "문자열")
    return doc


def load_manifest(brain: Path) -> Doc:
    """연결 목록. 칸의 종류까지만 본다. 값마다의 문제는 target_problem 이 본다."""
    doc = read_json(brain / MANIFEST)
    if doc.raw is None:
        raise Stop(f"연결 목록이 없다: {doc.path}")
    for key in KEYS:
        if key in doc.data:
            if key in LIST_KEYS:
                need(_strings(doc.data[key]), doc.path, key, "문자열 목록")
            else:
                need(isinstance(doc.data[key], str), doc.path, key, "문자열")
    return doc


def load_settings(seat: Path) -> Doc:
    doc = read_json(seat / ".claude" / "settings.json")
    hooks = doc.data.get("hooks", {})
    need(isinstance(hooks, dict), doc.path, "hooks", "객체")
    groups = hooks.get("SessionStart", [])
    need(isinstance(groups, list), doc.path, "hooks.SessionStart", "목록")
    for group in groups:
        need(isinstance(group, dict), doc.path, "hooks.SessionStart 항목", "객체")
        entries = group.get("hooks", [])
        need(isinstance(entries, list) and all(isinstance(h, dict) and isinstance(h.get("command", ""), str)
                                               for h in entries), doc.path, "hooks.SessionStart[].hooks", "훅 목록")
    return doc


def values(manifest: dict, key: str) -> list:
    if key not in manifest:
        return []
    return manifest[key] if key in LIST_KEYS else [manifest[key]]


def target(brain: Path, value: str) -> Path:
    """연결이 가리킬 자리. 세컨드브레인 안 링크는 풀지 않는다."""
    return brain / os.path.normpath(value)


def target_problem(brain: Path, key: str, value: str) -> Optional[str]:
    """연결 목록 값 하나의 문제. 없으면 None."""
    if not value.strip():
        return "값이 비었다"
    if os.path.isabs(value) or ".." in Path(value).parts:
        return "세컨드브레인 기준 상대 경로여야 하고 `..` 을 쓸 수 없다"
    path = target(brain, value)
    if key in ("imports", "board"):
        if not os.path.isfile(path):
            return "그 파일이 없다"
    elif not os.path.isdir(path):
        return "그 폴더가 없다"
    if key == "skills" and not path.relative_to(brain).name:
        return "스킬 폴더 이름을 알 수 없다"
    if key == "board" and path.suffix not in RUNNERS and not os.access(path, os.X_OK):
        return "실행 권한이 없다"
    return None


def git(path, *args) -> str:
    """git 출력. 실패하면 빈 글자."""
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}
    r = subprocess.run(["git", "-C", str(path), *args], env=env, capture_output=True)
    return os.fsdecode(r.stdout).rstrip("\n") if r.returncode == 0 else ""


def is_repo(path: Path) -> bool:
    """git 최상위 폴더인가."""
    top = git(path, "rev-parse", "--show-toplevel") if os.path.isdir(path) else ""
    return bool(top) and same(top, path)


# ── 이미 있는 연결 찾기 ──

def active_text(text: str) -> str:
    """연결로 읽히지 않는 부분(코드 블록 · 인라인 코드 · HTML 주석)을 뺀 글. 닫히지 않은 것은 끝까지 뺀다."""
    out, fence, comment, after_blank, in_list = [], "", False, True, False
    for line in text.splitlines():
        m = FENCE.fullmatch(line)
        if fence:
            if m and m[1].startswith(fence) and not m[2].strip():
                fence = ""
            continue
        if not comment:
            if m and not (m[1][0] == "`" and "`" in m[2]):
                fence, after_blank = m[1], False
                continue
            if not line.strip():
                after_blank = True
            elif line.startswith(("    ", "\t")) and after_blank and not in_list:
                continue  # 들여쓴 코드 블록
            else:
                in_list = bool(LIST_ITEM.match(line)) or (in_list and line[0] in " \t")
                after_blank = False
        kept, rest = "", line
        while rest:
            if comment:
                _, closed, rest = rest.partition("-->")
                comment = not closed
                continue
            hit = INERT.search(rest)
            if not hit:
                kept += rest
                break
            kept += rest[:hit.start()] + " "
            rest = rest[hit.end():]
            comment = hit[0] == "<!--"
        out.append(kept)
    return "\n".join(out)


def import_links(path: Path, text: str) -> list:
    """path 에서 시작해 IMPORT_DEPTH 단계까지 따라간 연결 [(적힌 문서, 가리키는 경로)]. 링크는 풀지 않은 경로다."""
    root = real(path)
    links, seen, level = [], {root}, [(root, text)]
    for _ in range(IMPORT_DEPTH):
        following = []
        for doc, body in level:
            for raw in IMPORT.findall(active_text(body)):
                link = expand(raw.replace("\\ ", " "), doc.parent)
                links.append((doc, link))
                dest = real(link)
                if dest in seen or not os.path.isfile(dest):
                    continue
                seen.add(dest)
                try:
                    following.append((dest, dest.read_text(encoding="utf-8")))
                except (OSError, UnicodeDecodeError):
                    pass  # 읽지 못하는 문서는 그 안의 연결을 따라가지 않는다
        level = following
    return links


def hook_commands(settings: dict) -> list:
    """SessionStart 훅 명령마다 단어 목록. 셸 문법을 읽을 수 없는 명령은 뺀다."""
    out = []
    for group in settings.get("hooks", {}).get("SessionStart", []):
        for hook in group.get("hooks", []):
            lexer = shlex.shlex(hook.get("command", ""), posix=True, punctuation_chars=True)
            lexer.whitespace_split, lexer.commenters = True, ""
            try:
                out.append(list(lexer))
            except ValueError:
                continue
    return out


def has_board(settings: dict, seat: Path, board: Path) -> bool:
    return any(same(expand(w, seat), board) for words in hook_commands(settings) for w in words)


def skills_dir(seat: Path) -> Path:
    return seat / ".claude" / "skills"


def leftovers(seat: Path, manifest: dict, brain: Path, roots: list, links: list, settings: dict) -> list:
    """연결 목록에 없는데 roots(세컨드브레인, 바뀌기 전 경로) 안을 가리키는 연결 [(종류, 경로)]."""
    wanted = {key: [target(brain, v) for v in values(manifest, key)] for key in KEYS}

    def left(path, key):
        return any(points_into(path, r) for r in roots) and not any(same(path, t) for t in wanted[key])

    # 세컨드브레인 문서가 자기들끼리 가져오는 것은 지휘 폴더의 연결이 아니다
    found = [("연결 줄", link) for doc, link in links
             if not any(points_into(doc, r) for r in roots) and left(link, "imports")]
    folder = skills_dir(seat)
    if folder.is_dir():
        for slot in sorted(folder.iterdir()):
            if slot.is_symlink() and left(folder / os.readlink(slot), "skills"):
                found.append(("스킬 링크", slot))
    for words in hook_commands(settings):
        paths = [expand(w, seat) for w in words if "/" in w]
        if not any(same(p, t) for p in paths for t in wanted["board"]):  # 보드에 넘긴 경로 인자는 세지 않는다
            found += [("보드 훅", p) for p in paths if left(p, "board")]
    return list(dict.fromkeys(found))


# ── 쓸 내용 ──

def dump_json(doc: Doc, data: dict) -> bytes:
    """원래 들여쓰기 · 줄바꿈을 따른다."""
    old = doc.raw.decode("utf-8") if doc.raw is not None else "\n"
    m = re.search(r'\n([ \t]+)"', old)
    text = json.dumps(data, ensure_ascii=False, indent=m[1] if m else 2)
    if old.endswith("\n"):
        text += "\n"
    return (text.replace("\n", "\r\n") if "\r\n" in old else text).encode("utf-8")


def new_config(doc: Doc, seat: Path, repos: list, brain: Optional[Path]) -> dict:
    cfg = copy.deepcopy(doc.data)
    if not cfg.get("seat", "").strip() or not same(absolute(cfg["seat"]), seat):
        cfg["seat"] = portable(seat)
    cfg["repos"] = repos
    if brain:
        sb = cfg.setdefault("secondBrain", {})
        if not sb.get("path", "").strip() or not same(absolute(sb["path"]), brain):
            sb["path"] = portable(brain)
    return cfg


def board_command(board: Path) -> str:
    """보드를 돌리는 셸 명령. 홈 아래면 $HOME 으로 적는다. 훅에는 실패해도 종료 0 이 되게 `|| true` 를 붙인다."""
    rel = home_relative(board)
    path = shlex.quote(str(board)) if rel is None else '"$HOME"/' + shlex.quote(rel)
    return RUNNERS.get(board.suffix, "") + path


def new_settings(doc: Doc, seat: Path, board: Optional[Path], notes: list) -> dict:
    data = copy.deepcopy(doc.data)
    for key, value in read_json(TEMPLATES / ".claude" / "settings.json").data.items():
        if data.setdefault(key, value) != value:
            notes.append(f"알림: {doc.path} 의 {key} 값 {json.dumps(data[key], ensure_ascii=False)} 을 그대로 둔다"
                         f"(템플릿은 {json.dumps(value, ensure_ascii=False)})")
    if board and not has_board(data, seat, board):
        hook = {"type": "command", "command": board_command(board) + " || true", "timeout": BOARD_TIMEOUT}
        data.setdefault("hooks", {}).setdefault("SessionStart", []).append({"hooks": [hook]})
    return data


def new_claude_md(path: Path, raw: Optional[bytes], imports: list, notes: list) -> bytes:
    """없으면 템플릿으로 만들고, 있으면 빠진 연결 줄만 끝에 더한다."""
    template = (TEMPLATES / "CLAUDE.md.tmpl").read_text(encoding="utf-8")
    old = None if raw is None else decode(path, raw)
    linked = [link for _, link in import_links(path, old or "")]
    missing = []
    for doc in imports:
        if not any(same(doc, x) for x in (*linked, *missing)):
            missing.append(doc)
    lines = ["@" + portable(doc).replace(" ", "\\ ") for doc in missing]
    if old is None:
        text = template.replace("{{IMPORTS}}", "\n".join(lines) or "없음")
    else:
        have = {ln.strip() for ln in old.splitlines()}
        only = [ln for ln in template.splitlines() if ln.strip() and "{{" not in ln and ln.strip() not in have]
        if only:
            notes += ["참고: 템플릿에만 있는 줄", *only]
        text = old
        if lines:
            eol = "\r\n" if "\r\n" in old else "\n"
            gap = "" if not old else eol if old.endswith("\n") else eol * 2
            text = old + gap + eol.join(lines) + eol
    linked = [link for _, link in import_links(path, text)]
    for doc in imports:
        if not any(same(doc, x) for x in linked):
            raise Stop(f"{path} 에 넣을 연결 줄이 읽히지 않는다: imports {doc} — "
                       "닫히지 않은 코드 블록이나 주석, 경로에 쓸 수 없는 글자를 본다")
    return text.encode("utf-8")


# ── 계획 ──

class Plan:
    def __init__(self):
        self.asks, self.notes, self.ops, self.token = [], [], [], ""

    def folder(self, path: Path):
        """없는 폴더를 위에서부터 만든다."""
        if os.path.isdir(path) or any(op.kind == "폴더" and op.path == path for op in self.ops):
            return
        if os.path.lexists(path):
            raise Stop(f"폴더가 있어야 할 자리에 다른 것이 있다: {path}")
        self.folder(path.parent)
        self.ops.append(Op("폴더", path))

    def file(self, path: Path, old: Optional[bytes], new: bytes):
        if new != old:
            self.folder(real(path).parent)
            self.ops.append(Op("파일", path, old, new))


def place(op: Op) -> Path:
    """실제로 바뀌는 자리. 링크는 만들 이름 자체, 나머지는 링크를 따라간 곳이다."""
    return real(op.path.parent) / op.path.name if op.kind == "링크" else real(op.path)


def choose_repos(cfg: dict, args, plan: Plan) -> list:
    """설정에 있던 것은 글자 그대로 남기고 새 레포만 더한다. 없는 것은 승인받았을 때만 뺀다."""
    kept, seen = [], []
    for raw, is_new in [(r, False) for r in cfg.get("repos", [])] + [(r, True) for r in args.repo]:
        if not raw.strip():
            if is_new:
                raise Stop("--repo 값이 비었다")
            kept.append(raw)
            continue
        path = absolute(raw)
        if not is_repo(path):
            if not args.skip_missing_repos:
                plan.asks.append(f"대상 레포 폴더가 없거나 git 최상위 폴더가 아니다: {raw} — "
                                 "빼고 계속할까? (승인하면 --skip-missing-repos)")
        elif not is_new:
            kept.append(raw)
            seen.append(path)
        elif not any(same(path, s) for s in seen):
            kept.append(portable(path))
            seen.append(path)
    return kept


def choose_brain(cfg: dict, args, plan: Plan) -> Optional[Path]:
    if args.no_second_brain:
        if "secondBrain" in cfg:
            raise Stop("설정에 secondBrain 이 있어 --no-second-brain 을 쓸 수 없다. 칸을 지우는 것은 사람이 한다")
        return None
    raw = args.second_brain if args.second_brain is not None else cfg.get("secondBrain", {}).get("path", "")
    if not raw.strip():
        plan.asks.append("세컨드브레인 경로를 모른다 — 경로를 정할까, 안 쓸까? (--second-brain <폴더> | --no-second-brain)")
        return None
    brain = absolute(raw)
    if not os.path.isdir(brain):
        raise Stop(f"세컨드브레인 폴더가 없다: {brain} — 먼저 clone 한다")
    return brain


def check_manifest(brain: Path, doc: Doc):
    for key in KEYS:
        for value in values(doc.data, key):
            problem = target_problem(brain, key, value)
            if problem:
                raise Stop(f"{doc.path} 의 {key}: {value} — {problem}")
    names = set()
    for value in values(doc.data, "skills"):
        name = target(brain, value).name
        folded = unicodedata.normalize("NFC", name).casefold()  # 맥은 이 차이를 같은 이름으로 본다
        if folded in names:
            raise Stop(f"{doc.path} 의 skills: 이름이 같은 스킬이 둘이다 — {name}")
        names.add(folded)


def build(args) -> Plan:
    """지금 상태로 계획을 계산한다. 아무것도 쓰지 않는다."""
    plan = Plan()
    if not args.seat.strip():
        raise Stop("--seat 값이 비었다")
    seat = absolute(args.seat)
    config = load_config()
    brain = choose_brain(config.data, args, plan)
    manifest = Doc(Path(), None, {})
    if brain:
        manifest = load_manifest(brain)
        check_manifest(brain, manifest)
    repos = choose_repos(config.data, args, plan)
    if not os.path.isdir(seat):
        raise Stop(f"지휘 폴더가 없다: {seat}")
    roots = [brain] if brain else []
    old_brain = config.data.get("secondBrain", {}).get("path", "")
    if brain and old_brain.strip() and not same(absolute(old_brain), brain):
        roots.append(absolute(old_brain))  # 경로를 바꿀 때는 옛 세컨드브레인에도 쓰지 않는다
    if any(_under(real(seat), root) for root in roots):
        raise Stop(f"지휘 폴더가 세컨드브레인 안에 있다: {seat}")
    old_seat = config.data.get("seat", "")
    if old_seat.strip() and not same(absolute(old_seat), seat) and not args.move_seat:
        plan.asks.append(f"지휘 자리를 바꿀까? 옛 자리: {old_seat} · 새 자리: {seat} (승인하면 --move-seat)")
    if plan.asks:
        return plan

    claude_path = seat / "CLAUDE.md"
    claude_raw = read_bytes(claude_path)
    settings = load_settings(seat)
    skills = skills_dir(seat)
    if os.path.lexists(skills) and not os.path.isdir(skills):
        raise Stop(f"폴더가 있어야 할 자리에 다른 것이 있다: {skills}")

    if brain:
        plan.notes += [f"연결 안 함: {key}" for key in KEYS if key not in manifest.data]
    imports = [target(brain, v) for v in values(manifest.data, "imports")]
    boards = [target(brain, v) for v in values(manifest.data, "board")]

    plan.folder(seat / "docs")
    plan.file(claude_path, claude_raw, new_claude_md(claude_path, claude_raw, imports, plan.notes))
    merged = new_settings(settings, seat, boards[0] if boards else None, plan.notes)
    if merged != settings.data:
        plan.file(settings.path, settings.raw, dump_json(settings, merged))
    for value in values(manifest.data, "skills"):
        dest = target(brain, value)
        slot = skills / dest.name
        if not os.path.lexists(slot):
            plan.folder(skills)
            plan.ops.append(Op("링크", slot, None, os.fsencode(dest)))
        elif not same(slot, dest):
            plan.notes.append(f"알림: 스킬 링크 자리에 다른 것이 있어 그대로 둔다: {slot}")
    cfg = new_config(config, seat, repos, brain)
    if cfg != config.data:
        plan.file(config.path, config.raw, dump_json(config, cfg))  # 지휘 기능을 켜는 파일이라 마지막이다

    if brain:
        links = import_links(claude_path, decode(claude_path, claude_raw or b""))
        plan.notes += [f"알림: 연결 목록에 없는 {kind}이(가) 남아 있다: {path}" for kind, path in
                       leftovers(seat, manifest.data, brain, roots, links, settings.data)]
        for op in plan.ops:
            if any(_under(place(op), root) for root in roots):
                raise Stop(f"쓸 자리가 세컨드브레인 안이다: {op.path} → {place(op)}")

    # 사람이 본 계획과 지금 계획이 같은지 가르는 값
    basis = [str(seat), args.repo, str(brain), args.no_second_brain, args.skip_missing_repos, args.move_seat,
             *(repr(raw) for raw in (config.raw, manifest.raw, claude_raw, settings.raw)),
             *([op.kind, str(op.path), str(place(op)), repr(op.old), repr(op.new)] for op in plan.ops)]
    plan.token = hashlib.sha256(json.dumps(basis).encode("utf-8")).hexdigest()[:16]
    return plan


def show(plan: Plan):
    for note in plan.notes:
        print(note)
    if not plan.ops:
        print("바꿀 것 없음")
        return
    for op in plan.ops:
        if op.kind == "폴더":
            print(f"\n새 폴더: {op.path}")
        elif op.kind == "링크":
            print(f"\n새 링크: {op.path} → {os.fsdecode(op.new)}")
        elif op.old is None:
            print(f"\n새 파일: {op.path}")
            for line in op.new.decode("utf-8").splitlines():
                print("+" + line)
        else:
            print(f"\n바뀔 파일: {op.path}")
            old, new = (b.decode("utf-8").splitlines() for b in (op.old, op.new))
            around = 3 if op.path.name == "CLAUDE.md" else 0  # 설정 파일은 훅 명령 같은 안 바뀐 값을 보이지 않는다
            for line in difflib.unified_diff(old, new, "지금", "바뀐 뒤", n=around, lineterm=""):
                print(line)
    print(f"\n확인값: {plan.token}")


# ── 쓰기 ──

def write_file(op: Op):
    """같은 폴더의 임시 파일에 쓴 뒤 바꿔 넣는다. 링크면 실제 파일을 바꾸고, 원래 권한을 지킨다."""
    dest = real(op.path)
    if read_bytes(dest) != op.old:
        raise OSError(f"계획을 낸 뒤 바뀌었다: {op.path}")
    if op.old is None:
        mask = os.umask(0)
        os.umask(mask)
        mode = 0o666 & ~mask
    else:
        if not os.access(dest, os.W_OK):  # 바꿔 넣기는 읽기 전용 파일도 덮으므로 먼저 본다
            raise PermissionError(f"쓰기 권한이 없다: {dest}")
        mode = stat.S_IMODE(dest.stat().st_mode)
    fd, tmp = tempfile.mkstemp(dir=dest.parent, prefix=".seat-setup-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(op.new)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, dest)
    except BaseException:
        os.unlink(tmp)
        raise


def write(plan: Plan) -> int:
    for i, op in enumerate(plan.ops):
        try:
            if op.kind == "폴더":
                os.mkdir(op.path)
            elif op.kind == "링크":
                os.symlink(os.fsdecode(op.new), op.path)
            else:
                write_file(op)
        except OSError as e:
            for rest in plan.ops[i:]:
                print(f"못 쓴 것: {rest.path}")
            print(f"쓰다가 실패했다: {e}", file=sys.stderr)
            return 3
        print(f"쓴 것: {op.path}")
    return 0


# ── 명령 ──

class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Stop(f"인자 오류 — {message}")


def parse(argv: list):
    ap = Parser(prog="seat_setup.py", description="지휘 자리를 깐다(하네스 레포 ADR-029)", allow_abbrev=False)
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("plan", "apply"):
        p = sub.add_parser(name, allow_abbrev=False)
        p.add_argument("--seat", required=True, help="지휘 폴더")
        p.add_argument("--repo", action="append", default=[], help="대상 레포. 여러 번 쓸 수 있다")
        brain = p.add_mutually_exclusive_group()
        brain.add_argument("--second-brain", help="세컨드브레인 폴더")
        brain.add_argument("--no-second-brain", action="store_true", help="세컨드브레인 없이 깐다")
        p.add_argument("--skip-missing-repos", action="store_true", help="없는 레포를 빼는 것을 승인받았다")
        p.add_argument("--move-seat", action="store_true", help="지휘 자리를 바꾸는 것을 승인받았다")
        if name == "apply":
            p.add_argument("--plan", required=True, help="승인받은 계획의 확인값")
    return ap.parse_args(argv)


def main(argv: list) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        args = parse(argv)
        plan = build(args)
        if not plan.asks and plan.ops and args.command == "apply" and args.plan != plan.token:
            raise Stop("확인값이 지금 계획과 다르다. 계획을 다시 보고 승인받는다")
    except (Stop, OSError, ValueError) as e:
        print("멈춤: " + " ".join(str(e).splitlines()), file=sys.stderr)
        return 2
    if plan.asks:
        for ask in plan.asks:
            print("물을 것: " + ask)
        return 1
    if args.command == "plan" or not plan.ops:
        show(plan)
        return 0
    return write(plan)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
