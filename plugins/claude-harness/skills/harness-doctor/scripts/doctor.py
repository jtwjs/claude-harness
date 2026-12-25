#!/usr/bin/env python3
"""하네스 점검 — 깔린 하네스가 실제와 어긋난 곳을 찾아 검사마다 줄로 낸다. 고치지 않는다 (하네스 레포 ADR-122).

Usage:
    doctor.py [--model <모델 ID>]   # 지금 폴더의 레포를 본다. 모델 ID 는 덜기 점검(11)에만 쓴다

출력: 검사 줄 → 셈 한 줄 → 먼저 고칠 것 한 줄 → 「화면: <경로>」 한 줄.
    검사 번호는 점검 스킬의 것이다. 다시 매기지 않는다. 훅과 이미 깔린 글이 이 번호를 부른다. 8 은 비어 있다.
    표시: 🔴 · ⚠️ · ✅ · 확인 못 함. 「해당 없음」은 볼 것이 없는 검사이고 「알림」은 알리기만 하는 줄이다.

쓰는 파일은 결과 화면 하나다: 레포의 .claude/reports/harness-doctor.html. 덮어쓴다.
    git 에서 제외되지 않은 자리거나 링크면 레포 밖 임시 폴더에 쓴다. 못 써도 종료 코드는 바뀌지 않는다.

이미 있는 스크립트의 판정은 여기에 다시 쓰지 않는다. 불러서 종료 코드와 낸 줄을 옮긴다.
불렀는데 약속한 꼴의 줄이 없으면(도중에 죽음 등) ✅ 로 내지 않고 「확인 못 함」으로 낸다.

Exit: 0 고칠 것 없음(「확인 못 함」이 있어도 0) · 1 🔴 나 ⚠️ 가 있음 · 2 하네스 없음이나 시작하지 못함
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

sys.dont_write_bytecode = True   # 설치 폴더에 __pycache__ 를 남기지 않는다

PLUGIN = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(PLUGIN / "scripts"))
import rule_index  # noqa: E402  규칙 파일의 머리와 코드 블록을 읽는 법은 여기가 정본이다
import doctor_html  # noqa: E402

TIMEOUT = 20   # 바깥 명령 하나의 제한(초)

RED, WARN, OK, UNKNOWN = "🔴", "⚠️", "✅", "확인 못 함"
NONE, NOTE = "해당 없음", "알림"   # 고칠 것으로 세지 않는다
UPGRADE = "harness-init 업그레이드 모드(§0)를 돌린다"
SCREEN = "harness-doctor.html"
NO_SEAT = ("지휘 설정이 없다", "이 폴더는 지휘 자리가 아니다", "설정에 secondBrain 칸이 없다")   # seat_check.py 의 「건너뜀」 가운데 볼 것이 없는 것
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class Unknown(Exception):
    """확인할 수 없다. 글이 까닭이다."""


class Row(NamedTuple):
    mark: str
    no: str
    name: str
    text: str
    where: str = ""
    fix: str = ""
    detail: tuple = ()   # 부른 스크립트가 낸 줄 그대로


class Score(NamedTuple):
    now: float
    cells: dict   # 칸 → (이름, 점수, 만점. 모르면 0)
    before: float | None = None
    date: str = ""
    note: str = ""   # 앞 점수가 없는 까닭


class Out(NamedTuple):
    code: int
    out: str
    err: str

    @property
    def lines(self) -> tuple:
        return tuple(self.out.splitlines())

    @property
    def said(self) -> tuple:
        """표준 출력에 이어 오류 출력까지."""
        return (*self.out.splitlines(), *self.err.splitlines())

    def why(self) -> str:
        """확인하지 못한 까닭 한 줄. 파이썬 오류는 마지막 줄에 까닭이 있다."""
        text = [x.strip() for x in (self.err or self.out).splitlines() if x.strip()]
        return f"종료 {self.code}" + (f" · {text[-1]}" if text else "")


class Ctx:
    """검사가 함께 쓰는 값."""

    def __init__(self, root: Path, model: str = ""):
        self.root, self.model = root, model
        self.config = root / ".claude" / "harness.json"
        self.broken = ""   # harness.json 을 못 읽은 까닭
        self._rule_check = None
        self.score: Score | None = None   # 14 가 채운다. 화면의 막대가 쓴다
        self._harness: dict = {}
        if not self.config.exists():
            return
        try:
            data = json.loads(self.config.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("맨 위가 객체가 아니다")
            self._harness = data
        except (OSError, ValueError, RecursionError) as e:
            self.broken = one_line(e)

    @property
    def harness(self) -> dict:
        if self.broken:
            raise Unknown("harness.json 을 못 읽어 견줄 값이 없음")
        return self._harness

    def rule_check(self) -> Out:
        """규칙 검사의 출력. 2 와 13 이 같이 쓴다. 한 번만 돌린다."""
        if self._rule_check is None:
            self._rule_check = script(self, PLUGIN / "scripts/rule_index.py", "--root", self.root, "check")
        return self._rule_check


def one_line(text) -> str:
    return " ".join(str(text).split())


def run(cmd, timeout=TIMEOUT, cwd=None) -> Out:
    """바깥 명령은 모두 여기로 부른다. 시간을 넘기면 자식까지 끝낸다. 자식이 출력을 붙들고 있으면 계속 기다리게 된다."""
    cmd = [str(c) for c in cmd]
    try:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             encoding="utf-8", errors="replace", start_new_session=True,
                             env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    except OSError as e:
        raise Unknown(f"명령을 못 부름: {cmd[0]} ({e.strerror or e})")
    done = False
    try:
        out, err = p.communicate(timeout=timeout)
        done = True
    except subprocess.TimeoutExpired:
        raise Unknown(f"{timeout}초 넘김. 직접 돌릴 명령: {shlex.join(cmd)}")
    finally:
        if not done:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            p.wait()
    return Out(p.returncode, out, err)


def script(ctx: Ctx, path: Path, *args) -> Out:
    return run([sys.executable, path, *args], cwd=ctx.root)


# ── 0 · 1 · 1-b · 7: 설정과 실제 ───────────────────────────

def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, ValueError) as e:
        raise Unknown(f"{path.name} 을 못 읽음: {one_line(e)}")


def read_json(path: Path) -> dict:
    try:
        data = json.loads(read_text(path))
    except (ValueError, RecursionError) as e:
        raise Unknown(f"{path.name} 을 JSON 으로 못 읽음: {one_line(e)}")
    if not isinstance(data, dict):
        raise Unknown(f"{path.name} 의 맨 위가 객체가 아님")
    return data


def section(ctx, key) -> dict:
    """harness.json 의 칸 하나. 옛 레포에는 없을 수 있다."""
    got = ctx.harness.get(key)
    if got is None:
        return {}
    if not isinstance(got, dict):
        raise Unknown(f"harness.json 의 {key} 칸이 객체가 아님")
    return got


def check_version(ctx):
    no, name, at = "0", "버전과 키 차이", ".claude/harness.json"
    if ctx.broken:
        return [Row(RED, no, name, f"harness.json 을 읽을 수 없다: {ctx.broken}", at, "JSON 을 고친다")]
    want = read_json(PLUGIN / ".claude-plugin/plugin.json").get("version")
    got = section(ctx, "harness").get("version")
    template = read_json(PLUGIN / "templates/.claude/harness.json")
    lacks = [k for k in template if k not in ctx.harness and k != "$comment"]
    extra = [k for k in ctx.harness if k not in template and k != "$comment"]
    detail = tuple(f"{label}: {', '.join(keys)}" for label, keys in
                   (("틀에만 있는 키", lacks), ("레포에만 있는 키", extra)) if keys)
    if got != want:
        return [Row(WARN, no, name, f"하네스 버전 {got or '비어 있음'} · 플러그인 {want}", at, UPGRADE, detail)]
    if detail:
        return [Row(NOTE, no, name, f"버전 {got} 같음 · 키 차이 있음. 받아들일 키는 사람이 정한다", detail=detail)]
    return [Row(OK, no, name, f"버전 {got} · 키 차이 없음")]


STAGES = ("format", "lint", "typecheck", "test", "build")   # CI 틀의 단계 이름이자 verify 의 키


def norm_root(raw) -> str:
    return os.path.normpath(str(raw).strip() or ".")


class Verify:
    """harness.json 의 verify. 앱별이면 앱별만 읽는다(훅과 같다). 단일 앱이면 apps 의 키가 「.」 하나다."""

    def __init__(self, ctx):
        raw = {k: v for k, v in section(ctx, "verify").items() if k != "$comment"}
        apps = {norm_root(k): v for k, v in raw.items() if not k.startswith("$") and isinstance(v, dict)}
        self.per_app = bool(apps)
        self.mixed = [k for k, v in raw.items() if self.per_app and (k.startswith("$") or not isinstance(v, dict))]
        self.apps = apps or {".": raw}

    def commands(self, root) -> dict:
        return {k: v.strip() for k, v in self.apps.get(root, {}).items()
                if not k.startswith("$") and isinstance(v, str) and v.strip()}

    def step_test(self, root) -> str:
        step = self.apps.get(root, {}).get("$step")
        got = step.get("test") if isinstance(step, dict) else None
        return got.strip() if isinstance(got, str) else ""

    def values(self, root) -> set:
        return {*self.commands(root).values(), self.step_test(root)} - {""}

    def label(self, root, key) -> str:
        return f'verify["{root}"].{key}' if self.per_app else f"verify.{key}"

    def place(self, cmd, root=".") -> tuple:
        """(앱 폴더, 명령). 「cd 앱 && 명령」은 그 앱의 명령이다."""
        m = re.fullmatch(r"\(?\s*cd\s+(\S+)\s*&&\s*(.*?)\s*\)?", cmd)
        if not m:
            return root, cmd
        inner = m.group(2) + (")" if "(" in m.group(2) and m.group(2).count("(") > m.group(2).count(")") else "")
        return norm_root(os.path.join(root, m.group(1).strip("'\""))), inner


def said_in(cmd, text) -> bool:
    """명령이 글에 그대로 있나. pnpm test 가 pnpm test:e2e 에 걸리지 않게 앞뒤 글자를 본다."""
    return bool(re.search(r"(?<![\w./-])" + re.escape(cmd) + r"(?![\w:/-])", text))


CD = re.compile(r"cd\s+([^\s;&|)]+)")


def moved(folder, line) -> str | None:
    """「cd 폴더」뿐인 줄이면 옮긴 폴더. 아니면 None."""
    m = re.fullmatch(CD.pattern + r"\s*(?:#.*)?", line.strip().removeprefix("$ "))
    return norm_root(os.path.join(folder, m.group(1).strip("'\""))) if m else None


def fenced_commands(text, word):
    """제목에 word 가 든 절의 셸 코드 블록에서 (줄 번호, 폴더, 명령). 이어 쓴 줄은 붙인다."""
    level, fence, shell, joined, start, folder = 0, "", False, "", 0, "."
    for no, line in enumerate(text.splitlines(), 1):
        body = line.strip()
        if fence:
            if body.startswith(fence) and not body.strip(fence[0]):
                fence = joined = ""
            elif level and shell:
                start = start if joined else no
                joined += body
                if joined.endswith("\\"):
                    joined = joined[:-1].rstrip() + " "
                    continue
                cmd = re.sub(r"\s+#.*$", "", joined).removeprefix("$ ").strip()
                joined = ""
                if (to := moved(folder, cmd)) is not None:
                    folder = to
                elif cmd and not cmd.startswith("#"):
                    yield start, folder, cmd
            continue
        m = re.match(r"(`{3,}|~{3,})\s*(\w*)", body)
        if m:
            fence, shell, folder = m.group(1), m.group(2).lower() in ("", "bash", "sh", "shell", "zsh", "console"), "."
            continue
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m and (not level or len(m.group(1)) <= level):
            level = len(m.group(1)) if word in m.group(2) else 0


def names_app(text, apps) -> bool:
    words = {w for a in apps if a != "." for w in (a, os.path.basename(a))}
    return any(re.search(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", text) for w in words)


def told_apps(cmd, text, apps) -> tuple:
    """앱이 여럿일 때 CLAUDE.md 가 이 명령을 어느 앱의 것으로 적었나. (앱 폴더 묶음, 앱을 안 밝힌 줄이 있나, 못 가른 줄이 있나)

    「cd 앱 && 명령」이나 코드 블록에서 cd 한 뒤의 줄은 그 앱의 것이다. 제목이나 같은 줄에 앱 이름이 있으면 못 가른다."""
    owners, shared, unsure, heads, fence, folder = set(), False, False, [], "", "."
    for line in text.splitlines():
        if m := re.match(r"\s*(`{3,}|~{3,})", line):
            fence, folder = ("" if fence else m.group(1)), "."
            continue
        if not fence and (m := re.match(r"(#{1,6})\s", line)):
            heads = [(n, h) for n, h in heads if n < len(m.group(1))] + [(len(m.group(1)), line)]
        if fence and (to := moved(folder, line)) is not None:
            folder = to
            continue
        for part in [line] if fence else re.split(r"`+", line):
            if not said_in(cmd, part):
                continue
            before = part[:part.index(cmd)]
            cds = list(CD.finditer(before))
            if cds and ")" not in before[cds[-1].end():]:
                owners.add(norm_root(os.path.join(folder, cds[-1].group(1).strip("'\""))))
            elif folder != ".":
                owners.add(folder)
            elif names_app(line.replace(cmd, ""), apps) or any(names_app(h, apps) for _, h in heads):
                unsure = True
            else:
                shared = True
    return owners, shared, unsure


def check_verify(ctx):
    no, name, at = "1", "검증 명령", ".claude/harness.json"
    v, rows = Verify(ctx), []
    if v.mixed:
        rows.append(Row(WARN, no, name, f"앱별 키와 단일 앱 키가 섞임: {', '.join(v.mixed)}. 훅은 앱별만 읽는다", at,
                        "단일 앱 키를 지운다"))
    if v.per_app:
        rows += app_roots(ctx, v, no, name, at)
    path = ctx.root / "CLAUDE.md"
    text = read_text(path) if path.exists() else ""
    # CLAUDE.md 가 「@글」로 부르는 글은 같이 실리지만 여기서는 열지 않는다
    called = re.findall(r"(?m)(?:^|\s)@([\w./~-]+\.md)\b", re.sub(r"`[^`]*`", "", text))
    count, blurred, elsewhere = 0, [], []
    for root in v.apps:
        commands = v.commands(root)
        count += len(commands)
        for key, cmd in commands.items():
            owners, shared, unsure = (told_apps(cmd, text, v.apps) if len(v.apps) > 1 else (set(), said_in(cmd, text), False))
            if root in owners or shared:
                continue
            if unsure:
                blurred.append(f"{v.label(root, key)}: {cmd}")
            elif called:
                elsewhere.append(f"{v.label(root, key)}: {cmd}")
            else:
                rows.append(Row(WARN, no, name, f"{v.label(root, key)} 의 명령이 CLAUDE.md 에 없음: {cmd}", "CLAUDE.md",
                                "CLAUDE.md 를 harness.json 에 맞춘다. 정본은 harness.json 이다"))
        if "test" in commands and not v.step_test(root):
            rows.append(Row(WARN, no, name, f'{v.label(root, "$step.test")} 가 비어 step 판정마다 전체 테스트가 돈다', at,
                            "harness-init 의 $step.test 제안 줄을 본다"))
    if elsewhere:
        rows.append(Row(UNKNOWN, no, name, f"CLAUDE.md 에 없는 명령 {len(elsewhere)}개. CLAUDE.md 가 부르는 글에 있을 수 있음: {', '.join(called)}",
                        "CLAUDE.md", detail=tuple(elsewhere)))
    every = set().union(*(v.values(r) for r in v.apps))
    if blurred:
        rows.append(Row(UNKNOWN, no, name, f"CLAUDE.md 에 있지만 어느 앱의 것인지 가를 수 없는 명령 {len(blurred)}개", "CLAUDE.md",
                        detail=tuple(blurred)))
    for line, folder, cmd in fenced_commands(text, "검증"):
        root, bare = v.place(cmd, folder)
        mine = every if root == "." else v.values(root)
        if bare not in mine and not all(x.strip() in mine for x in bare.split("&&")):
            rows.append(Row(WARN, no, name, f"CLAUDE.md 의 검증 명령이 verify 에 없음: {cmd}", f"CLAUDE.md:{line}",
                            "CLAUDE.md 를 harness.json 에 맞춘다. 정본은 harness.json 이다"))
    if not count and not rows:
        return [Row(NONE, no, name, "verify 에 적힌 명령이 없음")]
    return rows or [Row(OK, no, name, f"명령 {count}개가 CLAUDE.md 와 같음")]


def app_roots(ctx, v, no, name, at):
    rows = [Row(WARN, no, name, f"verify 의 앱 폴더가 없음: {r}", at, "앱 폴더 이름을 고친다")
            for r in v.apps if not (ctx.root / r).is_dir()]
    if "stacks" not in ctx.harness:
        return [*rows, Row(UNKNOWN, no, name, "stacks 칸이 없어 verify 의 앱 폴더와 팩의 앱 폴더를 견줄 수 없음")]
    packs = {root for _, root in pack_list(ctx)}
    for label, odd in (("verify 에만 있는", set(v.apps) - packs), ("stacks.packs 에만 있는", packs - set(v.apps))):
        if odd:
            rows.append(Row(WARN, no, name, f"{label} 앱 폴더: {', '.join(sorted(odd))}", at, "두 칸의 앱 폴더를 맞춘다"))
    return rows


# CI 워크플로. YAML 라이브러리가 없어 줄 단위로 읽는다

class Step(NamedTuple):
    name: str
    root: str
    runs: tuple   # (줄 번호, 명령)


def plain(raw) -> str:
    """YAML 한 줄 값에서 따옴표와 뒤 설명을 뗀다."""
    raw = raw.strip()
    if raw[:1] == '"':
        m = re.match(r'"(?:[^"\\]|\\.)*"', raw)
        try:
            return json.loads(m.group(0)) if m else raw
        except ValueError:
            return raw
    if raw[:1] == "'":
        m = re.match(r"'((?:[^']|'')*)'", raw)
        return m.group(1).replace("''", "'") if m else raw
    return re.sub(r"\s+#.*$", "", raw)


def indent(line) -> int:
    return len(line) - len(line.lstrip(" "))


def blank(line) -> bool:
    return not line.strip() or line.lstrip().startswith("#")


def run_value(lines, i, depth) -> list:
    """lines[i] 의 run: 값. (줄 번호, 명령) 목록. depth 는 run 키의 들여쓰기다."""
    raw = lines[i].split("run:", 1)[1].strip()
    more, j = [], i + 1
    while j < len(lines) and (not lines[j].strip() or indent(lines[j]) > depth):
        if lines[j].strip():
            more.append((j + 1, lines[j].strip()))
        j += 1
    if not re.fullmatch(r"[|>][+-]?\d?[+-]?(\s+#.*)?", raw):
        return [(i + 1, plain(" ".join([raw, *(x for _, x in more if not x.startswith("#"))])))]
    if raw[0] == ">":
        return [(more[0][0], " ".join(x for _, x in more))] if more else []
    got, held = [], None
    for no, x in more:
        if held:
            no, x = held[0], held[1] + x
        held = (no, x[:-1].rstrip() + " ") if x.endswith("\\") else None
        if not held and not x.startswith("#"):
            got.append((no, x))
    return got


def ci_jobs(text) -> dict:
    """잡 이름 → Step 목록."""
    lines = text.splitlines()
    top = next((i for i, x in enumerate(lines) if re.match(r"jobs:\s*(#.*)?$", x)), None)
    if top is None:
        raise Unknown("ci.yml 에서 jobs: 를 못 찾음")
    found = r"working-directory:\s*([^\s,}]+)"
    base = next((m.group(1) for x in lines[:top] if not blank(x) and (m := re.search(found, x))), ".")
    jobs, job, wide, in_steps, item = {}, None, None, None, None
    for i in range(top + 1, len(lines)):
        line = lines[i]
        if blank(line):
            continue
        deep = indent(line)
        if deep == 0:
            break
        wide = deep if wide is None else wide
        if deep == wide:
            job = {"root": base, "steps": []}
            jobs[line.strip().split(":")[0].strip("'\"")] = job
            in_steps = item = None
            continue
        if in_steps is not None and (deep < in_steps or deep == in_steps and not line.lstrip().startswith("- ")):
            in_steps = item = None
        if in_steps is None:
            if re.match(r"\s*steps:\s*(#.*)?$", line):
                in_steps = deep
            elif m := re.search(found, line):
                job["root"] = m.group(1)
            continue
        if line.lstrip().startswith("- ") and (item is None or deep == item):
            item = deep
            job["steps"].append({"key": deep + 2 + indent(line[deep + 2:])})
            line, deep = line[:deep] + "  " + line[deep + 2:], job["steps"][-1]["key"]
        step = job["steps"][-1] if job["steps"] else None
        m = re.match(r"\s*(name|run|working-directory):", line)
        if step and m and deep == step["key"]:
            step[m.group(1)] = (run_value([*lines[:i], line, *lines[i + 1:]], i, deep) if m.group(1) == "run"
                                else plain(line.split(":", 1)[1]))
    return {n: [Step(s.get("name", ""), norm_root(plain(s.get("working-directory", j["root"]))), tuple(s.get("run", ())))
                for s in j["steps"]] for n, j in jobs.items()}


def setup_lines() -> set:
    """CI 틀과 스택 팩에 적힌 줄. 여기 있는 run 은 하네스가 깐 것이다. 틀의 앱별 꼴은 주석으로 들어 있다."""
    files = [PLUGIN / "templates/.github/workflows/ci.yml", *(PLUGIN / "templates/stacks").glob("*/*/pack.md")]
    return {re.sub(r"^#?\s*(?:- )?(?:run:\s*)?", "", x.strip()).strip() for f in files for x in read_text(f).splitlines()}


SIDE_JOBS = ("secret-scan", "changes", "ci-gate")   # 앱을 검증하지 않는 틀의 잡
PLACEHOLDER = re.compile(r"(?<!\$)\{\{[A-Z_]+\}\}")


def check_ci(ctx):
    no, name, shown = "1-b", "CI 워크플로", ".github/workflows/ci.yml"
    path = ctx.root / shown
    if not path.exists():
        return [Row(NONE, no, name, f"{shown} 이 없음")]
    text = read_text(path)
    rows = [Row(RED, no, name, f"플레이스홀더가 남음: {m.group(0)}. 워크플로가 통째로 무효다", f"{shown}:{i}",
                "harness-init 의 fill_ci.py 로 채운다")
            for i, x in enumerate(text.splitlines(), 1) if (m := PLACEHOLDER.search(x))]
    return rows + (guarded(no, name, lambda c: ci_drift(c, text, no, name, shown), ctx) if not rows else
                   [Row(UNKNOWN, no, name, "플레이스홀더를 채운 뒤에 run 줄을 견줄 수 있음")])


def ci_drift(ctx, text, no, name, shown):
    v, jobs = Verify(ctx), ci_jobs(text)
    known, rows, unsure, total = setup_lines(), [], [], 0
    for steps in (s for j, s in jobs.items() if j != "secret-scan"):
        for step in steps:
            key = step.name.strip().lower()
            for line, cmd in step.runs:
                total += 1
                root, bare = v.place(cmd, step.root)
                want = v.commands(root).get(key)
                late = key == "test" and not want and "test deferred" in cmd
                if bare in v.values(root) or late or (cmd in known and "test deferred" not in cmd):
                    continue
                if key in STAGES and root in v.apps:
                    now = f"지금 값: {want}" if want else "지금은 비어 있음"
                    rows.append(Row(WARN, no, name, f"CI 의 {key} 단계가 {v.label(root, key)} 와 다른 명령을 돌림: {cmd} · {now}",
                                    f"{shown}:{line}", "ci.yml 을 harness.json 의 verify 에 맞춘다"))
                else:
                    unsure.append(f"{shown}:{line} {cmd}")
    if not total:
        raise Unknown("ci.yml 에서 run 줄을 하나도 못 읽음")
    rows += ci_shape(ctx, v, jobs, no, name, shown)
    if unsure:
        rows.append(Row(UNKNOWN, no, name, f"verify 의 명령인지 가를 수 없는 run 줄 {len(unsure)}개", detail=tuple(unsure)))
    return rows or [Row(OK, no, name, f"run 줄 {total}개가 verify 나 CI 틀과 같음")]


def ci_shape(ctx, v, jobs, no, name, shown):
    rows, apps = [], {j: s for j, s in jobs.items() if j not in SIDE_JOBS}
    if not any(v.commands(r).get("test") for r in v.apps):
        if section(ctx, "ci").get("test") != "deferred":
            rows.append(Row(WARN, no, name, 'verify.test 가 비었는데 ci.test 가 "deferred" 가 아님', ".claude/harness.json",
                            'verify.test 를 채우거나 ci.test 에 "deferred" 를 적는다'))
        if not any(s.name.strip().lower() == "test" for steps in apps.values() for s in steps):
            rows.append(Row(WARN, no, name, "test 단계가 없음. 테스트가 없다는 사실이 CI 에 안 보인다", shown,
                            "ci.yml 틀의 test 단계를 되살린다"))
    if v.per_app and len(apps) == 1 and len(v.apps) > 1:
        rows.append(Row(WARN, no, name, "verify 는 앱별인데 CI 는 잡 하나임", shown, "ci.yml 틀의 앱별 꼴로 바꾼다"))
    elif v.per_app and apps and "ci-gate" not in jobs:
        rows.append(Row(WARN, no, name, "앱별 잡이 있는데 ci-gate 잡이 없음", shown, "ci.yml 틀의 ci-gate 잡을 넣는다"))
    return rows


# 7-a. 스택 팩과 장부. 판정표의 정본은 templates/stacks/README.md 다

BUILD = re.compile(r"(?:build\.gradle(?:\.kts)?|pom\.xml|package\.json)")
SKIP_BUILD = re.compile(r"(?:^|/)(?:templates|node_modules)/|fixtures")


def git_files(ctx, *options) -> list:
    r = run(["git", "ls-files", "-z", *options], cwd=ctx.root)
    if r.code:
        raise Unknown(f"git 이 추적하는 파일을 못 읽음: {r.why()}")
    return [p for p in r.out.split("\0") if p]


def repo_files(ctx) -> list:
    """레포에 있는 파일. 아직 git 에 더하지 않은 새 파일도 든다. git 이 무시하는 것은 뺀다."""
    return git_files(ctx, "--cached", "--others", "--exclude-standard")


def renamed_packs() -> dict:
    """「옮김표」의 옛 팩 id → 새 팩 id."""
    got = dict(re.findall(r"^\| 팩 id \| `([^`]+)` \| `([^`]+)` \|", read_text(PLUGIN / "templates/stacks/README.md"), re.M))
    if not got:
        raise Unknown("스택 팩 옮김표를 못 읽음")
    return got


def pack_list(ctx) -> list:
    """[(팩 id, 앱 폴더)]."""
    packs = section(ctx, "stacks").get("packs") or []
    try:
        return [(p["pack"].strip(), norm_root(p.get("root") or ".")) for p in packs]
    except (AttributeError, KeyError, TypeError):
        raise Unknown("harness.json 의 stacks.packs 꼴이 다름")


def detect(ctx, files) -> tuple:
    """빌드 파일로 정한 ([(팩 id, 앱 폴더, 파일)], [가를 수 없는 까닭])."""
    found, unsure = [], []
    catalog = any("org.springframework.boot" in read_text(ctx.root / f) for f in files
                  if f.endswith(".versions.toml") and (ctx.root / f).is_file())
    for f in files:
        folder, base = os.path.split(f)
        if not BUILD.fullmatch(base) or SKIP_BUILD.search(f) or not (ctx.root / f).is_file():
            continue
        root = folder or "."
        if base == "package.json":
            try:
                deps = read_json(ctx.root / f).get("dependencies") or {}
            except Unknown as e:
                unsure.append(f"{f}: {e}")
                continue
            if "next" in deps:
                found.append(("fe/nextjs", root, f))
            elif "react" in deps and any(os.path.dirname(x) == folder and os.path.basename(x).startswith("vite.config.")
                                         for x in files):
                found.append(("fe/react-vite", root, f))
            if "@nestjs/core" in deps:
                found.append(("be/nestjs", root, f))
            continue
        lines = [x for x in read_text(ctx.root / f).splitlines() if "apply false" not in x]
        if any("org.springframework.boot" in x or catalog and re.search(r"libs\.plugins\.[\w.]*boot", x) for x in lines):
            if any(x.startswith((folder + "/" if folder else "") + "src/main/kotlin/") for x in files):
                found.append(("be/kotlin-spring", root, f))
            else:
                unsure.append(f"{f}: Spring 인데 src/main/kotlin 이 없어 표로 팩을 정할 수 없음")
    return found, unsure


def inside(path, root) -> bool:
    return root == "." or path == root or path.startswith(root + "/")


def rule_files(ctx, *patterns) -> list:
    folder = ctx.root / ".claude" / "rules"
    return sorted({p for pat in patterns for p in folder.rglob(pat)}) if folder.is_dir() else []


def stack_packs(ctx, no, name):
    at, files, moved = ".claude/harness.json", repo_files(ctx), renamed_packs()
    packs = pack_list(ctx)
    rows = [Row(WARN, no, name, f"옛 팩 이름: {p} → {moved[p]}", at, UPGRADE) for p, _ in packs if p in moved]
    packs = [(moved.get(p, p), root) for p, root in packs]
    found, unsure = detect(ctx, files)
    free = [(p, root, f) for p, root, f in found if not any(p == q and inside(root, r) for q, r in packs)]
    if free and "stacks" not in ctx.harness:
        rows.append(Row(NOTE, no, name, f"stacks 칸이 없는 레포. 빌드 파일로 정해지는 팩 {len(free)}개",
                        detail=tuple(f"{f} → {p}" for p, _, f in free)))
    else:
        rows += [Row(WARN, no, name, f"빌드 파일은 있는데 팩이 안 적힘: {p} ({root})", f, UPGRADE) for p, root, f in free]
    builds = [f for f in files if BUILD.fullmatch(os.path.basename(f))]
    for p, root in packs:
        if not any(inside(os.path.dirname(f) or ".", root) for f in builds):
            rows.append(Row(WARN, no, name, f"팩은 적혔는데 빌드 파일이 없음: {p} ({root})", at, "stacks.packs 를 실제 앱 폴더에 맞춘다"))
        folders = [PLUGIN / "templates/stacks" / x / "rules" for x in (p.split("/")[0], p)]
        names = {r.name for d in folders for r in d.glob("*.md")}
        if not names:
            rows.append(Row(WARN, no, name, f"모르는 팩 이름: {p}", at, "templates/stacks 의 팩 이름으로 고친다"))
        elif not rule_files(ctx, *names):
            rows.append(Row(WARN, no, name, f"팩은 적혔는데 그 팩의 규칙 파일이 하나도 없음: {p} ({root})", ".claude/rules", UPGRADE))
    if unsure:
        rows.append(Row(UNKNOWN, no, name, f"팩을 정할 수 없는 빌드 파일 {len(unsure)}개", detail=tuple(unsure)))
    if rows:
        return rows
    if not packs:
        return [Row(NONE, no, name, "빌드 파일로 정해지는 팩이 없음")]
    return [Row(OK, no, name, f"팩 {len(packs)}개가 빌드 파일 · 규칙과 맞음")]


def table_rows(text):
    """마크다운 표의 줄마다 (줄 번호, 표 차례, {머리 칸: 값}). 구분 줄은 뺀다."""
    head, count = None, 0
    for no, line in enumerate(text.splitlines(), 1):
        if not line.lstrip().startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", re.sub(r"^\s*\||(?<!\\)\|\s*$", "", line))]
        if head is None:
            head, count = cells, count + 1
        elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
            yield no, count, dict(zip(head, cells))


def undecided(files) -> tuple:
    """장부의 결정 칸에서 (「미정」 수, 「미정: 배포 전」 수)."""
    open_, early = 0, 0
    for f in files:
        for _, _, row in table_rows(read_text(f)):
            cell = row.get("결정", "").strip("「」*")
            if cell.startswith("미정"):
                later = re.match(r"미정\s*:\s*배포 전", cell)
                early, open_ = early + bool(later), open_ + (not later)
    return open_, early


def design_ledger(ctx, no, name, has_front):
    files = rule_files(ctx, "design.md")
    real = [f for f in files if re.search(r"^# 디자인 장부\s*$", read_text(f), re.M)]
    rows = [Row(WARN, no, name, "장부가 아닌 design.md: 이름 때문에 규칙 검사에서 빠짐", f.relative_to(ctx.root).as_posix(),
                "장부가 아니면 파일 이름을 바꾼다") for f in files if f not in real]
    declined = section(ctx, "rules").get("declined")
    version = read_json(PLUGIN / ".claude-plugin/plugin.json").get("version")
    if real:
        rows.append(Row(NOTE, no, name, f"디자인 장부의 「미정」 {sum(undecided(real))}개"))
    elif isinstance(declined, dict) and declined.get("design.md") == version:
        rows.append(Row(NOTE, no, name, "장부 없음(디자인): 이번 버전에서 만들지 않기로 함"))
    elif has_front:
        rows.append(Row(WARN, no, name, "장부 없음(디자인)", ".claude/rules", UPGRADE))
    return rows


def ledgers(ctx, no, name):
    rows, layers = [], {p.split("/")[0] for p in (renamed_packs().get(p, p) for p, _ in pack_list(ctx))}
    for layer, label, patterns in (("fe", "프론트", ("frontend.md", "frontend-*.md")), ("be", "백엔드", ("backend*.md",))):
        files = rule_files(ctx, *patterns)
        if files:
            rows.append(Row(NOTE, no, name, f"{label} 장부의 「미정」 {sum(undecided(files))}개"))
        elif layer in layers:
            rows.append(Row(WARN, no, name, f"장부 없음({label})", ".claude/rules", UPGRADE))
    rows += design_ledger(ctx, no, name, "fe" in layers)
    files = rule_files(ctx, "operations.md")
    if files:
        open_, early = undecided(files)
        rows.append(Row(NOTE, no, name, f"운영 장부의 「미정」 {open_}개 · 「배포 전」 {early}개"))
    elif section(ctx, "ops").get("owner") == "other":
        rows.append(Row(NONE, no, name, "운영 장부: 배포와 서버를 다른 사람이 맡음"))
    else:
        rows.append(Row(WARN, no, name, "장부 없음(운영)", ".claude/rules/operations.md", UPGRADE))
    return rows


def check_release(ctx):
    no, name = "7-b", "릴리스"
    tool, folder = section(ctx, "release").get("tool"), ctx.root / ".changeset"
    if tool == "changesets" and not (folder / "config.json").is_file():
        return [Row(WARN, no, name, 'release.tool 은 "changesets" 인데 .changeset/config.json 이 없음', ".claude/harness.json",
                    "Changesets 를 깔거나 release.tool 을 null 로 둔다")]
    if not tool and folder.is_dir():
        return [Row(WARN, no, name, ".changeset/ 이 있는데 release.tool 이 비어 있음", ".claude/harness.json",
                    'release.tool 에 "changesets" 를 적는다')]
    return [Row(OK, no, name, f"release.tool {tool}") if tool else Row(NONE, no, name, "릴리스 도구를 안 씀")]


def check_ignore(ctx):
    no, name, rows = "7-c", "gitignore", []
    for label, probe in ((".claude/reports/", ".claude/reports/x"), (".env", ".env")):
        r = run(["git", "check-ignore", "--no-index", "-v", probe], cwd=ctx.root)
        if r.code not in (0, 1):
            raise Unknown(r.why())
        m = re.match(r"(.*):\d+:(.*)\t", r.out)
        source, pattern = m.groups() if m else ("", "!")
        if pattern.startswith("!"):
            why = "git 에서 제외돼 있지 않음"
        elif os.path.isabs(source) or os.path.basename(source) != ".gitignore":
            why = "이 컴퓨터의 설정으로만 제외됨. 다른 클론에는 없다"
        else:
            continue
        rows.append(Row(WARN, no, name, f"{label} 이 {why}", ".gitignore", "루트 .gitignore 에 빠진 줄을 더한다"))
    held = git_files(ctx)
    if kept := [f for f in held if os.path.basename(f) == ".env"]:
        rows.append(Row(WARN, no, name, f"이미 git 에 올라간 .env {len(kept)}개. .gitignore 에 있어도 듣지 않는다", ", ".join(kept),
                        "git 에서 빼고, 비밀값이 들었으면 새로 발급한다"))
    rows = rows or [Row(OK, no, name, ".claude/reports/ 와 .env 가 .gitignore 로 제외됨")]
    if near := [f for f in held if os.path.basename(f).startswith(".env.") and not re.search(r"example|sample|template|dist", os.path.basename(f))]:
        rows.append(Row(NOTE, no, name, f"git 에 올라간 .env.* {len(near)}개. 비밀값이 들었는지 본다", ", ".join(near)))
    return rows


def ask_exists(ctx, files, cmd, open_end) -> bool | None:
    """확인받기 줄의 명령이 레포에 있나. None 은 가를 수 없음. open_end 는 이름 뒤에 * 가 바로 붙은 꼴이다."""
    def named(want, names):
        return any(x == want or open_end and x.startswith(want) for x in names)

    def texts(test):
        return [read_text(ctx.root / f) for f in files if test(os.path.basename(f), f) and (ctx.root / f).is_file()]

    words = cmd.split()
    if m := re.fullmatch(r"(?:npm|pnpm|yarn|bun)( run)? ([\w:.-]+)", cmd):
        scripts = [json.loads(t).get("scripts") or {} for t in texts(lambda b, f: b == "package.json")]
        found = any(named(m.group(2), s) for s in scripts)
        if found or m.group(1):   # run 이 없으면 기본 명령이나 깔린 도구일 수 있다
            return found
    if len(words) == 2 and words[0] == "make" and not words[1].startswith("-"):
        makes = texts(lambda b, f: b in ("Makefile", "makefile", "GNUmakefile"))
        targets = {t for x in makes for g in re.findall(r"^([^\s#:=][^:=#\n]*):(?!=)", x, re.M) for t in g.split()}
        found = named(words[1], targets)
        return found or (None if any(re.search(r"^-?include\s|^[^\s:#]*[%$]", x, re.M) for x in makes) else False)
    places = texts(lambda b, f: BUILD.fullmatch(b) or re.fullmatch(r"\.github/workflows/[^/]+\.ya?ml", f))
    if words and words[0].endswith("gradlew") and len(words) == 2:
        task = words[1].rsplit(":", 1)[-1]
        return any(re.search(r"\b" + re.escape(task) + ("" if open_end else r"\b"), t) for t in places) or None
    script = next((w for w in words[:2] if "/" in w), None)
    if script and (ctx.root / script).is_file():
        return True
    return any(cmd in t for t in places) or None


def check_ask(ctx):
    no, name, shown = "7-d", "확인받기", ".claude/settings.json"
    if not (ctx.root / shown).exists():
        return [Row(NONE, no, name, f"{shown} 이 없음")]
    mine = read_json(ctx.root / shown)
    common = read_json(PLUGIN / "templates/.claude/settings.json")["permissions"]["ask"]
    asks = (mine.get("permissions") or {}).get("ask") or []
    asks = [str(a) for a in asks if a not in common]
    if not asks:
        return [Row(NONE, no, name, "틀의 공통 줄 말고는 확인받기 줄이 없음")]
    files, rows, unsure = repo_files(ctx), [], []
    for a in asks:
        m = re.fullmatch(r"Bash\((.*?)(\s\*|:\*|\*)?\)", a)
        got = ask_exists(ctx, files, m.group(1).strip(), m.group(2) == "*") if m and "*" not in m.group(1) else None
        if got is None:
            unsure.append(a)
        elif not got:
            rows.append(Row(WARN, no, name, f"없는 명령을 가리킴: {a}", shown,
                            "바뀐 이름으로 고친다. 그대로 두면 새 이름은 확인 없이 돈다"))
    if unsure:
        rows.append(Row(UNKNOWN, no, name, f"레포에서 찾을 수 없거나 가를 수 없는 줄 {len(unsure)}개", detail=tuple(unsure)))
    return rows or [Row(OK, no, name, f"확인받기 줄 {len(asks)}개의 명령이 레포에 있음")]


# ── 2 · 3 · 4 · 5 · 6 · 12: 글과 실제 ───────────────────────

RULES = ".claude/rules"


def docs(ctx, *places) -> list:
    """레포 폴더에서 본 글의 경로. 폴더를 주면 그 아래 *.md 전부다."""
    found = []
    for place in places:
        path = ctx.root / place
        found += sorted(path.rglob("*.md")) if path.is_dir() else [path] if path.is_file() else []
    return [p.relative_to(ctx.root).as_posix() for p in found]


def body_start(lines) -> int:
    """머리(--- 사이) 다음 줄의 차례. 머리가 없으면 0."""
    if not lines or lines[0].rstrip() != "---":
        return 0
    return next((i + 1 for i in range(1, len(lines)) if lines[i].rstrip() == "---"), 0)


def template_lines(name) -> set:
    """플러그인 틀의 같은 이름 파일에 있는 줄."""
    files = [f for pat in (name, name + ".tmpl") for f in (PLUGIN / "templates").rglob(pat)]
    return {x.strip() for f in files for x in read_text(f).splitlines()}


def renamed_skills() -> dict:
    """옛 스킬 이름 → 이름 바꿈 표의 「지금」 칸. harness 는 흔한 낱말이라 뺀다."""
    rows = [x.split("\t") for x in read_text(PLUGIN / "skills/harness-init/references/renames.tsv").splitlines()[1:]]
    return {c[0]: c[1] for c in rows if len(c) > 1 and c[0] != "harness"}


def skill_name(raw) -> str:
    return raw.removeprefix("/").removeprefix("claude-harness:")


class Ref(NamedTuple):
    doc: str
    line: int
    path: str
    link: bool
    before: str   # 같은 줄에서 앞에 적힌 글


def path_of(raw, link) -> str:
    """레포 안 경로일 수 있는 글자면 그 경로. 아니면 빈 글."""
    if re.search(r"[<>{}*$…\s]|://", raw) or raw.startswith(("~", "/", "@", "-")) or re.match(r"[a-z]+:", raw):
        return ""
    path = re.sub(r"(?::\d+(?:[-:,]\d+)*|#.*)$", "", raw)
    return (unquote(path) if link else path) if link or "/" in path else ""


def doc_words(ctx, doc):
    """틀에서 온 줄을 뺀 (줄 번호, 글, 백틱 안의 글 목록)."""
    lines, common = read_text(ctx.root / doc).splitlines(), template_lines(os.path.basename(doc))
    for no, text in rule_index.visible(lines, body_start(lines)):
        if text.strip() and lines[no - 1].strip() not in common:
            yield no, text, rule_index.ticked(text)


def doc_refs(doc, words):
    for no, text, ticks in words:
        for raw in ticks:
            if path := path_of(raw, False):
                yield Ref(doc, no, path, False, text[:text.index(f"`{raw}`")])
        for m in re.finditer(r"\]\(\s*(?:<([^<>]+)>|((?:[^()\s]|\([^()\s]*\))+))", re.sub(r"`[^`]*`", "", text)):
            if path := path_of((m.group(1) or m.group(2)).replace(" ", "%20"), True):
                yield Ref(doc, no, path, True, "")


class Tree:
    """레포에 있는 경로."""

    def __init__(self, ctx):
        self.root = ctx.root
        files = repo_files(ctx)
        folders = {f[:i] for f in files for i, c in enumerate(f) if c == "/"}
        self.names = {os.path.basename(d) for d in folders}
        self.tails = {p[i:] for p in (*files, *folders) for i in (0, *(j + 1 for j, c in enumerate(p) if c == "/"))}

    def spots(self, ref) -> list:
        return [os.path.normpath(os.path.join(at, ref.path)) for at in (".", os.path.dirname(ref.doc), ".claude")]

    def has(self, ref) -> bool:
        if any((self.root / s).exists() for s in self.spots(ref)) or os.path.normpath(ref.path) in self.tails:
            return True
        return "플러그인" in ref.before and (PLUGIN / ref.path).exists()

    def ignored(self, refs) -> set:
        """git 이 무시하는 경로. 만들어지는 파일이라 없어도 된다. 폴더 꼴로도 묻는다."""
        asks = {x: s for r in refs for s in self.spots(r) if not s.startswith("..") for x in (s, s + "/")}
        if not asks:
            return set()
        r = run(["git", "-c", "core.quotePath=false", "check-ignore", "--no-index", "--", *asks], cwd=self.root)
        if r.code not in (0, 1):
            raise Unknown(f"git 이 무시하는 경로를 못 읽음: {r.why()}")
        hits = {asks.get(x) for x in r.lines}
        return {ref for ref in refs if hits & set(self.spots(ref))}


def told_by_rules(ctx) -> set:
    """규칙 검사(13)가 이미 낸 (규칙 파일, 가리킨 경로). 그 검사가 못 돌았으면 거를 것도 없다."""
    got = set()
    try:
        lines = ctx.rule_check().lines
    except Unknown:
        return got
    for x in lines:
        if m := re.match(r"(?:오류|알림) (.+?\.md):\d+ (?:깨짐: (.+?) 가 없음|(?:가리킨 파일이|장부) 없음: (.+))$", x):
            got.add((m.group(1), m.group(2) or m.group(3)))
    return got


def refs_forward(ctx, no, name):
    here = known_names(ctx.root / ".claude")   # 옛 이름과 같은 이름을 레포가 제 스킬로 쓸 수 있다
    old, tree, rows, refs, seen = renamed_skills(), Tree(ctx), [], [], 0
    for doc in docs(ctx, "CLAUDE.md", ".claude/README.md", ".claude/references", RULES):
        words = list(doc_words(ctx, doc))
        routed = {(n, w) for n, w in routes(ctx)} if doc == README else set()   # 라우팅 표의 이름은 4 가 낸다
        for n, _, ticks in words:
            rows += [Row(WARN, no, name, f"옛 스킬 이름: {w}", f"{doc}:{n}", f"지금은 {old[skill_name(w)]}")
                     for w in ticks if skill_name(w) in old and w.removeprefix("/") not in here and (n, w) not in routed]
        refs += doc_refs(doc, words)
    by_rules = told_by_rules(ctx)
    told = {r for r in refs if (r.doc, r.path.removeprefix("./")) in by_rules}
    lost = [r for r in refs if r not in told and not tree.has(r)]
    made, vague = tree.ignored(lost), []
    for r in lost:
        at = f"{r.doc}:{r.line}"
        if r in made:
            continue
        if r.link and os.path.normpath(os.path.join(os.path.dirname(r.doc), r.path)).startswith(".."):
            vague.append(f"{at} {r.path}")   # 레포 밖을 가리킨다. GitHub 의 이슈 · 다른 레포일 수 있다
        elif r.link:
            rows.append(Row(RED, no, name, f"링크가 가리킨 파일이 없음: {r.path}", at, "실제 경로로 고치거나 지운다"))
        elif os.path.normpath(r.path).split("/")[0] in tree.names:
            rows.append(Row(WARN, no, name, f"적힌 경로가 없음: {r.path}", at, "실제 경로로 고치거나 지운다"))
        else:
            vague.append(f"{at} {r.path}")
    count = sum(r not in told and r not in made for r in refs) - len(vague)
    if not rows:
        elsewhere = len({(r.doc, r.path) for r in told})
        said = [f"경로 {count}개가 있음" if count or told else "틀에서 온 줄 말고는 확인할 경로가 없음"]
        said += [f"없는 경로 {elsewhere}개는 13에 나온다"] if told else []
        said += [f"판정 안 한 글자 {len(vague)}개"] if vague else []
        rows.append(Row(NOTE if told else OK, no, name, " · ".join(said)))
    if vague:
        rows.append(Row(NOTE, no, name, f"경로인지 가르지 못해 판정 안 한 글자 {len(vague)}개", detail=tuple(vague)))
    return rows


def refs_backward(ctx, no, name):
    refs = docs(ctx, ".claude/references")
    if not refs:
        return [Row(NONE, no, name, ".claude/references 에 글이 없음")]
    said = "\n".join(read_text(ctx.root / d) for d in docs(ctx, "CLAUDE.md", RULES, *(f".claude/{x}" for x in ("skills", "agents", "commands"))))
    by_skill = {p.name for p in (PLUGIN / "templates/.claude/references").glob("*.md")}   # 규칙이 아니라 플러그인 스킬이 연다
    dead = [d for d in refs if os.path.basename(d) not in by_skill
            and not re.search(r"(?<![\w.-])" + re.escape(os.path.basename(d)), said)]
    return [Row(WARN, no, name, "CLAUDE.md · 규칙 · 레포의 스킬이 부르지 않는 글", d, "여는 때를 규칙에 적거나 지운다")
            for d in dead] or [Row(OK, no, name, f"references {len(refs)}개를 여는 자리가 있음")]


def old_brief(ctx, no, name):
    path = ctx.root / ".claude/references/track-brief.md"
    if path.is_file() and re.search(r"step 범위|## 의존", read_text(path)):
        return [Row(NOTE, no, name, "옛 지시문 틀 사본이 있다. 지시문은 플러그인 틀로 쓴다", ".claude/references/track-brief.md")]
    return [Row(OK, no, name, "옛 사본 없음")]


def parts(no, *checks):
    """따로 도는 검사 묶음. 하나를 확인하지 못해도 나머지 줄은 낸다."""
    def check(ctx):
        rows = []
        for name, fn in checks:
            rows += guarded(no, name, lambda c: fn(c, no, name), ctx)
        return rows
    return check


def empty_traps(ctx, no, name):
    shown = f"{RULES}/non-obvious-patterns.md"
    if not (ctx.root / shown).is_file():
        return [Row(WARN, no, name, "함정을 적는 파일이 없음", shown, UPGRADE)]
    lines = read_text(ctx.root / shown).splitlines()
    text = [x for _, x in rule_index.visible(lines, body_start(lines))]
    text = text[text.index("---") + 1:] if "---" in text else text
    count = sum(bool(x.strip()) and not x.startswith("#") for x in text)
    if not count:
        return [Row(WARN, no, name, "시드 말고 적힌 것이 없음", shown, "겪고도 안 적은 함정이 있는지 본다")]
    return [Row(OK, no, name, f"함정 {sum(bool(re.match(r'[-*+] ', x)) for x in text) or count}줄")]


def empty_glossary(ctx, no, name):
    shown, old = "docs/system/glossary.md", "docs/glossary.md"
    if not (ctx.root / shown).is_file():
        if (ctx.root / old).is_file():
            return [Row(WARN, no, name, f"옛 자리에만 있음. {shown} 로 옮긴다", old, UPGRADE)]
        return [Row(WARN, no, name, "용어집이 없음", shown, UPGRADE)]
    count = sum(any(row.values()) for _, _, row in table_rows(read_text(ctx.root / shown)))
    if not count:
        return [Row(WARN, no, name, "용어집 표에 항목이 없음", shown, UPGRADE)]
    return [Row(OK, no, name, f"용어 {count}개")]


README = ".claude/README.md"


def routes(ctx) -> list:
    """라우팅 표에 적힌 (줄 번호, 이름). 첫 표의 둘째 칸이다."""
    return [(no, w) for no, table, row in table_rows(read_text(ctx.root / README)) if table == 1 and len(row) > 1
            for w in rule_index.ticked(list(row.values())[1]) if re.fullmatch(r"/?[a-z0-9:-]*[a-z][a-z0-9:-]*", w)]


def known_names(base) -> set:
    """base 폴더의 스킬 · 에이전트 · 명령 이름."""
    commands = base / "commands"
    return ({p.parent.name for p in base.glob("skills/*/SKILL.md")} | {p.stem for p in base.glob("agents/**/*.md")}
            | {p.relative_to(commands).with_suffix("").as_posix().replace("/", ":") for p in commands.rglob("*.md")})


def check_routes(ctx):
    no, name = "4", "라우팅 표"
    if not (ctx.root / README).is_file():
        return [Row(NONE, no, name, f"{README} 가 없음")]
    names, old = known_names(PLUGIN) | known_names(ctx.root / ".claude"), renamed_skills()
    told = routes(ctx)
    if not told:
        raise Unknown("라우팅 표에서 이름을 하나도 못 읽음")
    lost = [(n, w) for n, w in told if skill_name(w) not in names]
    ours = [(n, w) for n, w in lost if skill_name(w) in old or w.removeprefix("/").startswith("claude-harness:")]
    rows = [Row(WARN, no, name, f"표에 적힌 것이 없음: {w}", f"{README}:{n}",
                f"지금은 {old[skill_name(w)]}" if skill_name(w) in old else "실제 이름으로 고치거나 그 행을 지운다") for n, w in ours]
    if rest := [x for x in lost if x not in ours]:
        rows.append(Row(UNKNOWN, no, name, f"찾지 못한 이름 {len(rest)}개. 다른 플러그인 · 내장 · 사용자 폴더의 스킬은 스크립트가 못 본다", README,
                        detail=tuple(f"{README}:{n} {w}" for n, w in rest)))
    return rows or [Row(OK, no, name, f"이름 {len(told)}개가 모두 있음")]


ALWAYS_LIMIT = 10240   # 바이트. cadence-reminder.sh 의 SCOPE_MAX_BYTES 와 같은 값이다


def always_loaded(ctx, no, name):
    sizes, unread = {}, []
    for doc in docs(ctx, RULES):
        text = read_text(ctx.root / doc)
        try:
            if "paths" not in rule_index.read_head(text.splitlines())[0]:
                sizes[doc] = len(text.encode())
        except rule_index.Bad as e:
            unread.append(f"{doc}: {e}")
    kept = {d: n for d, n in sizes.items() if os.path.basename(d) != "code-smells.md"}
    total, big = sum(kept.values()), sorted(kept, key=kept.get, reverse=True)
    text = f"paths: 없는 규칙 {len(kept)}개 {total:,}바이트 · 임계 {ALWAYS_LIMIT:,}"
    rows = [Row(WARN, no, name, text, big[0], "큰 것부터 paths: 를 붙일 수 있는지 본다", tuple(f"{kept[d]:,}바이트 {d}" for d in big))
            if total > ALWAYS_LIMIT else Row(OK, no, name, text)]
    if unread:
        rows.append(Row(UNKNOWN, no, name, f"머리를 못 읽어 합에서 뺀 규칙 {len(unread)}개", detail=tuple(unread)))
    return rows


def ledger_size(ctx, no, name):
    files = rule_files(ctx, "frontend*.md", "backend*.md", "design.md", "operations.md")
    if not files:
        return [Row(NONE, no, name, "장부가 없음")]
    sizes = [(f.stat().st_size, f.relative_to(ctx.root).as_posix()) for f in files]
    return [Row(NOTE, no, name, f"장부 {len(sizes)}개 {sum(n for n, _ in sizes):,}바이트",
                detail=tuple(f"{n:,}바이트 {f}" for n, f in sorted(sizes, reverse=True)))]


def line_counts(ctx, no, name):
    hook = read_text(PLUGIN / "hooks/cadence-reminder.sh")
    rows, said = [], []
    for label, key, places in (("CLAUDE.md", "CLAUDE_MAX_LINES", ["CLAUDE.md"]), (".claude/rules 합계", "RULES_MAX_LINES", [RULES])):
        m = re.search(rf"^{key}=(\d+)", hook, re.M)
        if not m:
            raise Unknown(f"cadence-reminder.sh 에서 {key} 를 못 읽음")
        count = sum(read_text(ctx.root / d).count("\n") for d in docs(ctx, *places))
        said.append(f"{label} {count}줄(임계 {m.group(1)})")
        if count > int(m.group(1)):
            rows.append(Row(WARN, no, name, said[-1], places[0], "안 쓰는 줄을 지우거나 references 로 내린다"))
    return rows or [Row(OK, no, name, " · ".join(said))]


PART_LIMIT = 180   # 구성 요소 하나의 상시 토큰. 하네스 레포 docs/design-notes.md §3


def tokens(raw) -> int:
    raw = raw.replace(",", "")
    return round(float(raw[:-1]) * 1000) if raw.endswith("k") else int(raw)


def plugin_load(ctx, no, name):
    r = run(["claude", "plugin", "details", "claude-harness"], cwd=ctx.root)
    if r.code:
        raise Unknown(r.why())
    total = re.search(r"Always-on:\s+~?([\d.,]+k?) tok", r.out)
    table = re.search(r"^\s*component\s+always-on\s+on-invoke\s*\n((?:[ \t]*\S+[ \t]+~?[\d.,]+k?[ \t]+~?[\d.,]+k?[ \t]*\n)+)", r.out, re.M)
    if not total or not table:
        raise Unknown("claude plugin details 의 출력 꼴이 다름")
    big = sorted(((tokens(c[1].lstrip("~")), c[0]) for c in map(str.split, table.group(1).splitlines())), reverse=True)
    big = [(n, c) for n, c in big if n > PART_LIMIT]
    mine = (ctx.root / "plugins/claude-harness").is_dir()
    text = f"설치된 플러그인이 늘 싣는 양 약 {tokens(total.group(1)):,}토큰"
    if not big:
        return [Row(OK if mine else NOTE, no, name, f"{text} · {PART_LIMIT}토큰 넘는 구성 요소 없음")]
    return [Row(WARN if mine else NOTE, no, name, f"{text} · {PART_LIMIT}토큰 넘는 구성 요소 {len(big)}개",
                fix="큰 것부터 description 을 줄인다" if mine else "", detail=tuple(f"약 {n}토큰 {c}" for n, c in big))]


def check_repeats(ctx):
    no, name, shown = "6", "되풀이된 일", ".claude/observations.md"
    if not (ctx.root / shown).is_file():
        return [Row(NOTE, no, name, "아직 안 셌다")]
    m = re.search(r"^## 열린 것[^\n]*\n(.*?)(?=^## |\Z)", read_text(ctx.root / shown), re.M | re.S)
    if not m:
        raise Unknown("observations.md 에서 「열린 것」 절을 못 찾음")
    rows = [row for _, _, row in table_rows(m.group(1)) if any(row.values())]
    if any(not re.match(r"\d+", row.get("횟수", "")) for row in rows):
        raise Unknown("「열린 것」 표에 횟수를 못 읽는 줄이 있음")
    often = [(int(re.match(r"\d+", row["횟수"]).group()), row.get("범위", ""), row.get("패턴", "")) for row in rows]
    often = sorted((x for x in often if x[0] >= 2), key=lambda x: -x[0])
    return [Row(NOTE, no, name, f"열린 것 {len(rows)}줄 · 두 번 이상 나온 것 {len(often)}줄. 옮길지는 승격 문턱으로 정한다" if often
                else f"열린 것 {len(rows)}줄 · 두 번 나온 것 없음",
                detail=tuple(f"{n}회 · {scope} · {what}" for n, scope, what in often))]


def doc_places(ctx, no, name):
    rows = [Row(WARN, no, name, "규칙 파일이 없음", f"{RULES}/{f}", UPGRADE)
            for f in ("system-docs.md", "promotion.md") if not (ctx.root / RULES / f).is_file()]
    if "archive" not in section(ctx, "docs"):
        rows.append(Row(WARN, no, name, "docs.archive 칸이 없음", ".claude/harness.json", UPGRADE))
    return rows or [Row(OK, no, name, "문서 규칙과 docs.archive 가 있음")]


def dated_docs(ctx, no, name):
    if not (ctx.root / "docs/system").is_dir():
        return [Row(NONE, no, name, "docs/system 이 없음")]
    hits = [f"{d}:{i} {m.group(0)}" for d in docs(ctx, "docs/system") for i, x in enumerate(read_text(ctx.root / d).splitlines(), 1)
            if (m := re.search(r"ADR-\d+|\d{4}-\d{2}-\d{2}", x))]
    return [Row(NOTE, no, name, f"ADR 번호나 날짜가 있는 줄 {len(hits)}개", detail=tuple(hits)) if hits
            else Row(OK, no, name, "ADR 번호나 날짜가 없음")]


def left_plans(ctx, no, name):
    r = run(["bash", PLUGIN / "scripts/base-branch.sh", ctx.root], cwd=ctx.root)
    if r.code or not r.out.strip():
        raise Unknown(r.why())
    base = f"origin/{r.out.strip()}"
    r = run(["git", "-c", "core.quotePath=false", "ls-tree", "-d", "--name-only", base, "docs/plans/"], cwd=ctx.root)
    if r.code:
        raise Unknown(f"{base} 를 못 읽음: {r.why()}")
    if not r.lines:
        return [Row(OK, no, name, f"{base} 의 docs/plans 에 남은 폴더 없음")]
    p = run(["gh", "pr", "list", "--state", "open", "--limit", "200", "--json", "number,body,files"], cwd=ctx.root)
    if p.code:
        raise Unknown(f"남은 폴더 {len(r.lines)}개 · 열린 PR 을 못 읽음: {p.why()}")
    prs = json.loads(p.out)
    said = "\n".join(str(x.get("body")) + "\n" + "\n".join(f["path"] for f in x.get("files") or []) for x in prs)
    left = [d for d in r.lines if os.path.basename(d) not in said]
    return [Row(NOTE, no, name, f"열린 PR 과 이어지지 않는 폴더 {len(left)}개. 마무리가 빠진 작업일 수 있다", base, detail=tuple(left)) if left
            else Row(OK, no, name, f"남은 폴더 {len(r.lines)}개가 모두 열린 PR 과 이어짐")]


def doc_hub(ctx, no, name):
    if section(ctx, "docs").get("archive") != "hub":
        return [Row(NONE, no, name, 'docs.archive 가 "hub" 가 아님')]
    r = script(ctx, PLUGIN / "skills/harness-init/scripts/seat_check.py", "hub", ctx.root)
    if r.code == 0 and r.out.startswith("허브 있음"):
        return [Row(OK, no, name, one_line(r.out))]
    if r.out.startswith(("허브 없음", "건너뜀")):
        return [Row(WARN, no, name, r.lines[0], ".claude/harness.json", " · ".join(r.lines[1:]) or "허브를 연결하거나 docs.archive 를 고친다")]
    raise Unknown(one_line(r.out.partition(":")[2]) if r.out.startswith("확인 못 함") else r.why())


# ── 10 · 11 · 13 · 14: 이미 있는 스크립트를 부른다 ──────────

def check_seat(ctx):
    no, name = "10", "지휘 자리 연결"
    r = script(ctx, PLUGIN / "skills/harness-init/scripts/seat_check.py", "links", ctx.root)
    if r.code == 0 and r.out.startswith("건너뜀"):
        why = one_line(r.out.partition(":")[2])
        if why not in NO_SEAT:   # 지휘 설정을 못 읽었다. 연결을 못 본 것이지 볼 것이 없는 것이 아니다
            raise Unknown(why)
        return [Row(NONE, no, name, why)]
    if r.code == 0 and r.lines:
        return [Row(OK, no, name, "끊긴 연결 없음", detail=r.said)]
    cut = sum(x.startswith(WARN) for x in r.lines)
    if r.code == 1 and cut:
        return [Row(WARN, no, name, f"끊긴 연결 {cut}개", fix="아래 줄에 적힌 「고칠 방법」대로 한다", detail=r.said)]
    raise Unknown(r.why())


def check_baseline(ctx):
    no, name = "11", "덜기 점검"
    r = script(ctx, HERE / "eval_baseline.py", "--root", ctx.root, "--", ctx.model or "모름")   # 볼 레포인지는 모델 ID 없이도 안다
    if r.code == 0 and r.out.startswith("해당 없음"):
        return [Row(NONE, no, name, one_line(r.out.partition(":")[2]))]
    if not ctx.model:
        raise Unknown("모델 ID 모름")
    if r.code == 0 and r.lines:
        return [Row(OK, no, name, one_line(r.out))]
    if r.code == 1 and r.out.startswith(WARN):
        return [Row(WARN, no, name, one_line(r.out[len(WARN):]), "evals/baseline.json",
                    "비용을 확인한 뒤 사람이 돌린다(하네스 레포 evals/README.md)")]
    raise Unknown(r.why())


def rule_blocks(lines, head):
    """head 로 시작하는 줄과 그 아래 들여 쓴 줄(「되돌릴 줄」 등)."""
    got, keep = [], False
    for x in lines:
        keep = x.startswith(head) or (keep and x[:1].isspace())
        if keep:
            got.append(x)
    return tuple(got)


def first_file(lines) -> str:
    m = re.match(r"(?:오류|알림) (\S+\.md(?::\d+)?)", lines[0])
    return m.group(1) if m else ""


def rule_error_fix(lines) -> str:
    """규칙 검사의 오류 줄을 푸는 법. 가리킨 글이 플러그인 틀에 있으면 규칙이 아니라 안 깔린 글이 문제다."""
    heads = [x for x in lines if x.startswith("오류 ")]
    lacks = [x for x in heads if (m := re.search(r"가리킨 파일이 없음: (\S+)$", x)) and rule_index.template_has(m.group(1))]
    if len(lacks) == len(heads):
        return UPGRADE
    fix = "아래 줄마다 규칙 파일을 고친다"
    return f"{fix}. 가리킨 글이 플러그인 틀에 있는 {len(lacks)}개는 {UPGRADE}" if lacks else fix


def rules_check(ctx, no, name):
    r = ctx.rule_check()
    total = re.match(r"규칙 (\d+)개 · 오류 (\d+) · 알림 (\d+)$", r.lines[-1]) if r.lines else None
    if r.code not in (0, 1) or not total:
        raise Unknown(r.why())
    count, errors, notes = map(int, total.groups())
    rows, extra = [], tuple(r.err.splitlines())
    if errors:
        lines = rule_blocks(r.lines, "오류 ")
        rows.append(Row(RED, no, name, f"오류 {errors}개", first_file(lines), rule_error_fix(lines), lines))
    if notes:
        lines = rule_blocks(r.lines, "알림 ")
        rows.append(Row(WARN, no, name, f"알림 {notes}개", first_file(lines), "아래 줄을 보고 고칠지 사용자가 정한다", lines))
    if not rows:
        rows.append(Row(OK, no, name, f"규칙 {count}개"))
    return [rows[0]._replace(detail=rows[0].detail + extra), *rows[1:]]


def rules_gaps(ctx, no, name):
    r = script(ctx, PLUGIN / "scripts/rule_index.py", "--root", ctx.root, "gaps")
    if r.code:
        raise Unknown(r.why())
    return [Row(NOTE, no, name, "확장자와 폴더마다 규칙이 닿는 파일 수" if r.lines else "스크립트가 낸 줄이 없음", detail=r.said)]


def rules_missing(ctx, no, name):
    r = script(ctx, PLUGIN / "scripts/rule_lay.py", "--root", ctx.root, "missing")
    if r.code or not r.lines:
        why = r.why()
        return [Row(UNKNOWN, no, name, why, detail=tuple(x for x in r.said if x.strip() not in why))]
    want = tuple(x for x in r.lines if x.startswith("권함 |"))
    rest = tuple(x for x in r.said if x not in want)
    if r.lines == ("빠진 것 없음",):
        return [Row(OK, no, name, "빠진 것 없음", detail=tuple(r.err.splitlines()))]
    rows = []
    if want:
        rows.append(Row(WARN, no, name, f"안 깔린 규칙 {len(want)}개", ".claude/rules", UPGRADE, want))
    if rest:
        rows.append(Row(NOTE, no, name, "일부러 뺀 것일 수 있는 규칙", detail=rest))
    return rows


def main_repo(ctx) -> Path:
    """본 레포(메인 워크트리). 자동 채점 훅이 점수를 여기에 쌓는다."""
    r = run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=ctx.root)
    common = Path(r.out.strip())
    return common.parent if r.code == 0 and common.name == ".git" else ctx.root


def score_cells(data) -> tuple:
    """(총점, {칸: (이름, 점수, 만점)}). 꼴이 다르면 ValueError. 만점은 없으면 0 이다."""
    try:
        return data["total"] + 0, {k: (str(v["name"]), v["score"] + 0, (v.get("max") or 0) + 0) for k, v in data["categories"].items()}
    except (AttributeError, KeyError, TypeError) as e:
        raise ValueError(f"점수 칸이 없거나 꼴이 다르다({type(e).__name__})")


def check_score(ctx):
    no, name, file = "14", "점수", "ai-readiness-score.json"
    r = script(ctx, HERE / "score.py", ctx.root, "--quiet", "--json", "-")
    if r.code:
        raise Unknown(r.why())
    now, cells = score_cells(json.loads(r.out))
    main = main_repo(ctx)
    try:
        reports = main / ".claude" / "reports"
        dates = sorted(d.name for d in reports.iterdir()
                       if DATE.fullmatch(d.name) and (d / file).is_file()) if reports.is_dir() else []
        if not dates:
            ctx.score = Score(now, cells, note="견줄 점수 없음")
            return [Row(NOTE, no, name, f"지금 {now}점 · 견줄 점수 없음")]
        # 채점 훅은 마지막 두 점수를 견줘 떨어짐을 알린다. 가장 최근 것만 보면 이미 떨어진 점수와 견주게 된다
        last = [(d, *score_cells(json.loads((reports / d / file).read_text(encoding="utf-8")))) for d in reversed(dates[-2:])]
        date, before, old = max(last, key=lambda x: x[1])
    except (OSError, ValueError, RecursionError) as e:
        ctx.score = Score(now, cells, note="앞 점수를 못 읽음")
        return [Row(NOTE, no, name, f"지금 {now}점 · 앞 점수를 못 읽음: {one_line(e)}")]
    ctx.score = Score(now, cells, before, date)
    text = f"지금 {now}점 · 앞 점수 {before}점({date})"
    if main.resolve() != ctx.root.resolve():
        text += " · 앞 점수는 본 레포에서 잼"
    if now >= before:
        return [Row(NOTE, no, name, f"{text} · 떨어지지 않음")]   # 점수가 좋다는 뜻으로 읽히지 않게 ✅ 로 내지 않는다
    fell = [f"{k} {label} {old[k][1]}→{got}" for k, (label, got, _) in cells.items() if k in old and got < old[k][1]]
    return [Row(WARN, no, name, f"{text} · 떨어진 칸: {', '.join(fell) or '총점만'}",
                fix="떨어진 칸의 문서가 코드를 따라왔는지 본다")]


CHECKS = [   # 번호 차례
    ("0", "버전과 키 차이", check_version),
    ("1", "검증 명령", check_verify),
    ("1-b", "CI 워크플로", check_ci),
    ("2", "경로와 참조", parts("2", ("경로와 참조", refs_forward), ("references 를 여는 자리", refs_backward), ("지시문 틀 사본", old_brief))),
    ("3", "빈 축적소", parts("3", ("함정 목록", empty_traps), ("용어집", empty_glossary))),
    ("4", "라우팅 표", check_routes),
    ("5", "로드량", parts("5", ("늘 실리는 규칙", always_loaded), ("장부 크기", ledger_size), ("줄 수", line_counts),
                       ("플러그인 상시 로드량", plugin_load))),
    ("6", "되풀이된 일", check_repeats),
    ("7-a", "스택 팩과 장부", parts("7-a", ("스택 팩", stack_packs), ("장부", ledgers))),
    ("7-b", "릴리스", check_release),
    ("7-c", "gitignore", check_ignore),
    ("7-d", "확인받기", check_ask),
    ("10", "지휘 자리 연결", check_seat),
    ("11", "덜기 점검", check_baseline),
    ("12", "문서 구조", parts("12", ("문서 자리", doc_places), ("시스템 문서", dated_docs), ("남은 설계 폴더", left_plans), ("허브", doc_hub))),
    ("13", "규칙 검사", parts("13", ("규칙 검사", rules_check), ("규칙이 안 닿는 곳", rules_gaps), ("빠진 표준 규칙", rules_missing))),
    ("14", "점수", check_score),
]


# ── 돌리고 내기 ──────────────────────────────────────────

def guarded(no, name, fn, ctx) -> list:
    """검사 하나의 오류가 다른 검사를 멈추지 않게 한다."""
    try:
        return fn(ctx) or [Row(UNKNOWN, no, name, "검사가 결과를 내지 않음")]
    except Unknown as e:
        return [Row(UNKNOWN, no, name, one_line(e))]
    except Exception as e:
        return [Row(UNKNOWN, no, name, f"검사가 오류로 끝남: {type(e).__name__} {one_line(e)}")]


def head_line(row: Row) -> str:
    return (f"{row.mark} {row.no} {row.name} — {one_line(row.text)}" + (f" ({row.where})" if row.where else "")
            + (f" · 고치는 법: {row.fix}" if row.fix else ""))


def count_marks(rows) -> dict:
    return {m: sum(r.mark == m for r in rows) for m in (RED, WARN, OK, UNKNOWN, NONE)}


def first_fix(rows) -> list:
    """먼저 고칠 것. 첫 🔴 하나나, 고치는 법이 같은 ⚠️ 가운데 가장 많은 묶음이다. 없으면 빈 목록."""
    if red := next((r for r in rows if r.mark == RED), None):
        return [red]
    groups: dict = {}
    for i, r in enumerate(rows):
        if r.mark == WARN:
            groups.setdefault(r.fix or i, []).append(r)
    return max(groups.values(), key=len, default=[])   # 크기가 같으면 먼저 나온 묶음이다


def first_line(first) -> str:
    if len(first) < 2:
        return head_line(first[0]) if first else "없음"
    return f"{first[0].mark} {first[0].fix} · 고치는 법이 같은 것 {len(first)}개: " + ", ".join(f"{r.no} {r.name}" for r in first)


def screen_folder(ctx) -> Path:
    """화면을 쓸 폴더. git 이 제외한 .claude/reports 가 아니면 레포 밖 임시 폴더다."""
    folder = ctx.root / ".claude" / "reports"
    if folder.resolve() == ctx.root.resolve() / ".claude" / "reports" and not (folder / SCREEN).is_symlink():
        try:
            if run(["git", "check-ignore", "-q", f".claude/reports/{SCREEN}"], cwd=ctx.root).code == 0:
                folder.mkdir(parents=True, exist_ok=True)
                return folder
        except Unknown:   # git 이 없다
            pass
    return Path(tempfile.mkdtemp(prefix="harness-doctor-"))


def show_screen(ctx, rows, first, counts) -> str:
    """화면을 쓰고 마지막에 낼 줄을 돌려준다."""
    try:
        page = doctor_html.render(ctx.root.name, datetime.date.today().isoformat(), rows, first, counts, ctx.score)
        path = screen_folder(ctx) / SCREEN
        path.write_text(page, encoding="utf-8", errors="replace")
        return f"화면: {path}"
    except Exception as e:   # 화면을 못 만들어도 점검 결과는 그대로다
        return f"화면: 못 만듦: {type(e).__name__} {one_line(e)}"


def report(checks, ctx) -> int:
    rows = [r for no, name, fn in checks for r in guarded(no, name, fn, ctx)]
    for r in rows:
        print(head_line(r))
        for x in r.detail:
            print("    " + x)
    counts, first = count_marks(rows), first_fix(rows)
    print(f"검사 {len(checks)}개 · " + " · ".join(f"{m} {n}" for m, n in counts.items()))
    print("먼저 고칠 것: " + first_line(first)
          + (f" · 확인 못 함 {counts[UNKNOWN]}개" if counts[UNKNOWN] else ""))
    print(show_screen(ctx, rows, first, counts))
    return 1 if first else 0


def find_root() -> Path:
    try:
        r = run(["git", "rev-parse", "--show-toplevel"])
    except Unknown:   # git 이 없다
        return Path.cwd()
    return Path(r.out.strip()) if r.code == 0 and r.out.strip() else Path.cwd()


def main() -> int:
    ap = argparse.ArgumentParser(prog="doctor.py", description="하네스 점검. 고치지 않는다")
    ap.add_argument("--model", default="", help="지금 모델 ID. 덜기 점검에만 쓴다")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        ctx = Ctx(find_root(), args.model.strip())
        if ctx.config.exists():
            return report(CHECKS, ctx)
        seat = [c for c in CHECKS if c[2] is check_seat]
        if script(ctx, PLUGIN / "hooks/lib/conductor.py", "is-seat", ctx.root).code == 0:
            print("지휘 자리라 연결만 본다. .claude/harness.json 이 없어 나머지 검사는 보지 않았다")
            return report(seat, ctx)
        why = guarded(*seat[0], ctx)[0]
        print(f"하네스 없음: .claude/harness.json 이 없다 ({ctx.root}) · 지휘 자리 연결: {why.mark}, {why.text}")
        return 2
    except (Unknown, OSError) as e:
        print(f"시작하지 못함: {one_line(e)}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
