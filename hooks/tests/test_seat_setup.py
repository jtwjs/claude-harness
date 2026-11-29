#!/usr/bin/env python3
"""지휘 자리 설치(seat_setup.py) 테스트 — ADR-029. hooks/tests/seat-setup.sh 가 부른다.

모두 임시 HOME 안에서 돈다. 실제 설정 · 지휘 폴더 · 세컨드브레인은 건드리지 않는다.
경로에는 공백과 한글을 넣는다. 「안 썼다」는 HOME 전체를 실행 전후로 비교해 확인한다.
파이썬은 파일이 없어도 종료 2라서, 멈춤은 종료 코드와 「멈춤:」 글자를 같이 본다.
"""
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins" / "claude-harness"
SETUP = PLUGIN / "skills" / "harness-init" / "scripts" / "seat_setup.py"
TEMPLATE = PLUGIN / "templates" / "seat" / "CLAUDE.md.tmpl"
IMPORT = re.compile(r"(?:^|\s)@((?:[^\s\\]|\\ )+)")   # Claude Code 2.1.332 실행 파일의 정규식
MANIFEST = {"imports": ["문서/원칙 하나.md", "규칙/자리 규칙.md"], "skills": ["스킬 모음/할 일"],
            "board": "도구/보드 판.py", "hubs": "허브 모음"}


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


class SeatCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = Path(self._tmp.name).resolve() / "홈 폴더"
        self.seat = self.home / "지휘 자리"
        self.brain = self.home / "두뇌 저장소"
        self.repo = self.home / "작업 레포"
        self.config = self.home / "설정 폴더" / "conductor.json"
        for d in (self.seat, self.config.parent):
            d.mkdir(parents=True)
        self.make_brain(self.brain)
        self.git_init(self.repo)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_", "GIT_"))}
        self.env.update(HOME=str(self.home), CLAUDE_CONDUCTOR_CONFIG=str(self.config),
                        PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1", GIT_CONFIG_NOSYSTEM="1")

    # ── 준비 ──
    def make_brain(self, root, manifest=MANIFEST):
        for rel, text in {"문서/원칙 하나.md": "원칙\n", "규칙/자리 규칙.md": "규칙\n",
                          "스킬 모음/할 일/SKILL.md": "할 일\n", "도구/보드 판.py": "print('보드')\n"}.items():
            self.write(root / rel, text)
        (root / "허브 모음").mkdir(parents=True)
        self.write_manifest(manifest, root)

    def write_manifest(self, manifest, root=None):
        text = manifest if isinstance(manifest, str) else dump(manifest)
        self.write((root or self.brain) / ".claude" / "conductor-seat.json", text)

    def write_config(self, value):
        self.write(self.config, value if isinstance(value, str) else dump(value))

    @staticmethod
    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    @staticmethod
    def git_init(path):
        path.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init", "-q", str(path)], check=True, capture_output=True)

    # ── 실행 ──
    def run_setup(self, *args):
        return subprocess.run([sys.executable, str(SETUP), *map(str, args)], env=self.env, cwd=self.home,
                              capture_output=True, encoding="utf-8", timeout=60)

    def base(self, seat=None, brain=None):
        return ["--seat", seat or self.seat, "--repo", self.repo, "--second-brain", brain or self.brain]

    def plan(self, args=None):
        """계획을 내고 (결과, 확인값)을 돌려준다. 계획은 언제나 아무것도 쓰지 않는다."""
        args = self.base() if args is None else args
        before = self.snapshot()
        r = self.run_setup("plan", *args)
        self.assertEqual(before, self.snapshot(), "plan 이 파일을 바꿨다")
        m = re.search(r"^확인값: ([0-9a-f]+)$", r.stdout, re.M)
        return r, (m.group(1) if m else None)

    def install(self, args=None):
        args = self.base() if args is None else args
        r, token = self.plan(args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNotNone(token, r.stdout)
        done = self.run_setup("apply", *args, "--plan", token)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return r, token

    def snapshot(self, root=None):
        """경로 → (종류, 내용이나 링크 대상, 권한, 파일 수정 시각). .git 안은 빼고, 링크는 따라가지 않는다."""
        out = {}
        for cur, dirs, files in os.walk(root or self.home):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in dirs + files:
                p = Path(cur) / name
                st = p.lstat()
                mode = stat.S_IMODE(st.st_mode)
                if p.is_symlink():
                    out[str(p)] = ("링크", os.readlink(p))
                elif p.is_dir():
                    out[str(p)] = ("폴더", mode)
                else:
                    out[str(p)] = ("파일", p.read_bytes(), mode, st.st_mtime_ns)
        return out

    def assert_stops(self, args=None, *needles):
        """plan 과 apply 둘 다 「멈춤:」 · 종료 2 이고 아무것도 쓰지 않는다."""
        args = self.base() if args is None else args
        before = self.snapshot()
        for cmd in (["plan", *args], ["apply", *args, "--plan", "0"]):
            r = self.run_setup(*cmd)
            self.assertEqual(r.returncode, 2, f"{cmd[0]}: {r.stdout}{r.stderr}")
            self.assertRegex(r.stderr, r"(?m)^멈춤: ")
            for n in needles:
                self.assertIn(n, r.stderr, cmd[0])
        self.assertEqual(before, self.snapshot(), "멈췄는데 파일이 바뀌었다")

    def assert_asks(self, args, *needles):
        """plan 과 apply 둘 다 「물을 것:」 · 종료 1 이고 아무것도 쓰지 않는다."""
        before = self.snapshot()
        for cmd in (["plan", *args], ["apply", *args, "--plan", "0"]):
            r = self.run_setup(*cmd)
            self.assertEqual(r.returncode, 1, f"{cmd[0]}: {r.stdout}{r.stderr}")
            asks = "\n".join(ln for ln in r.stdout.splitlines() if ln.startswith("물을 것: "))
            self.assertTrue(asks, r.stdout + r.stderr)
            for n in needles:
                self.assertIn(n, asks)
        self.assertEqual(before, self.snapshot(), "묻는 상태인데 파일이 바뀌었다")

    # ── 결과 읽기 ──
    def expand(self, raw, base):
        p = raw.replace("\\ ", " ")
        if p.startswith("~/"):
            return (self.home / p[2:]).resolve()
        return (Path(base) / p).resolve()

    def imports(self, path=None):
        """CLAUDE.md 한 파일에 적힌 연결 줄의 실제 경로(문서 안의 연결은 따라가지 않는다)."""
        path = path or self.seat / "CLAUDE.md"
        text = re.sub(r"```.*?```|<!--.*?-->|`[^`\n]*`", "", path.read_text(encoding="utf-8"), flags=re.S)
        return [self.expand(m, path.parent) for m in IMPORT.findall(text)]

    def settings(self):
        return json.loads((self.seat / ".claude" / "settings.json").read_text(encoding="utf-8"))

    def read_config(self):
        return json.loads(self.config.read_text(encoding="utf-8"))

    def hooks(self):
        return [h for group in self.settings().get("hooks", {}).get("SessionStart", []) for h in group["hooks"]]

    def notices(self, r):
        return "\n".join(ln for ln in r.stdout.splitlines() if ln.startswith("알림: "))


class EmptyAndBoundary(SeatCase):
    def test_empty_folder_creates_everything(self):
        r, _ = self.install()
        claude = (self.seat / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotIn("{{", claude)
        want = [(self.brain / rel).resolve() for rel in MANIFEST["imports"]]
        self.assertEqual(sorted(self.imports()), sorted(want))
        self.assertIn("@~/", claude)   # 홈 아래 경로는 컴퓨터가 바뀌어도 쓸 수 있게 ~ 로 적는다
        self.assertEqual(self.settings()["effortLevel"], "high")
        self.assertEqual([h["timeout"] for h in self.hooks()], [15])
        link = self.seat / ".claude" / "skills" / "할 일"
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.resolve(), (self.brain / "스킬 모음/할 일").resolve())
        self.assertTrue((self.seat / "docs").is_dir())
        self.assertFalse((self.seat / "designs").exists())
        self.assertEqual(self.read_config(), {"seat": "~/지휘 자리", "repos": ["~/작업 레포"],
                                              "secondBrain": {"path": "~/두뇌 저장소"}})
        for shown in ("CLAUDE.md", "settings.json", "conductor.json", str(self.seat / "docs"), "할 일"):
            self.assertIn(shown, r.stdout, "계획에 안 보인다")

    def test_missing_manifest_keys_are_shown(self):
        self.write_manifest({})
        r, _ = self.install()
        for key in MANIFEST:
            self.assertRegex(r.stdout, rf"(?m)^연결 안 함: {key}\b")
        self.assertEqual(self.imports(), [])
        self.assertEqual(self.settings().get("hooks", {}).get("SessionStart", []), [])

    def test_without_second_brain(self):
        args = ["--seat", self.seat, "--repo", self.repo]
        self.assert_asks(args)
        self.install([*args, "--no-second-brain"])
        self.assertNotIn("secondBrain", self.read_config())
        self.assertEqual(self.imports(), [])
        self.assertEqual(self.settings()["effortLevel"], "high")
        self.assertTrue((self.seat / "docs").is_dir())
        # 이미 있는 칸은 --no-second-brain 으로 지우지 않는다
        self.write_config({"seat": "~/지휘 자리", "repos": [], "secondBrain": {"path": "~/두뇌 저장소"}})
        self.assert_stops([*args, "--no-second-brain"], "secondBrain")

    def test_unmentioned_repos_stay(self):
        other = self.home / "다른 레포"
        self.git_init(other)
        self.write_config({"seat": str(self.seat), "repos": [str(other)]})
        self.install()
        self.assertEqual(self.read_config()["repos"], [str(other), "~/작업 레포"])
        # 글자가 달라도 같은 폴더면 더하지도 고치지도 않는다
        r, _ = self.plan(["--seat", self.seat, "--repo", "~/다른 레포", "--second-brain", "~/두뇌 저장소"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("바꿀 것 없음", r.stdout)


class BadInput(SeatCase):
    def test_manifest_missing_or_broken_stops(self):
        path = self.brain / ".claude" / "conductor-seat.json"
        path.unlink()
        self.assert_stops(None, "conductor-seat.json")
        self.assertFalse(path.exists())
        self.write_manifest('{\n  "imports": [,]\n}\n')
        self.assert_stops(None, "conductor-seat.json", "2:")

    def test_unsafe_manifest_paths_stop(self):
        outside = self.write(self.home / "밖 문서.md", "밖\n")
        (self.home / "밖 폴더").mkdir()
        for key, bad in (("imports", str(outside)), ("imports", "../밖 문서.md"), ("skills", "../밖 폴더"),
                         ("board", "도구/../../밖 문서.md"), ("hubs", str(self.home / "밖 폴더"))):
            with self.subTest(key=key, bad=bad):
                self.write_manifest({**MANIFEST, key: [bad] if key in ("imports", "skills") else bad})
                self.assert_stops(None, key, bad)

    def test_wrong_shapes_stop(self):
        for bad in ([], {"imports": "문서/원칙 하나.md"}, {"imports": [1]}, {"skills": {}},
                    {"board": ["도구/보드 판.py"]}, {"hubs": 3}):
            with self.subTest(manifest=bad):
                self.write_manifest(bad)
                self.assert_stops(None, "conductor-seat.json")
        self.write_manifest(MANIFEST)
        for bad in ([], {"seat": 1}, {"repos": "~/작업 레포"}, {"repos": [1]}, {"secondBrain": "~/두뇌 저장소"},
                    {"secondBrain": {"path": 1}}):
            with self.subTest(config=bad):
                self.write_config(bad)
                self.assert_stops(None, "conductor.json")
        self.config.unlink()
        for bad in ("{깨짐", [], {"hooks": []}, {"hooks": {"SessionStart": {}}}):
            with self.subTest(settings=bad):
                self.write(self.seat / ".claude" / "settings.json", bad if isinstance(bad, str) else dump(bad))
                self.assert_stops(None, "settings.json")

    def test_broken_conductor_json_stops_with_position(self):
        self.write_config('{\n  "seat": oops\n}\n')
        self.assert_stops(None, "conductor.json", "2:11")

    def test_missing_targets_stop(self):
        for key, bad in (("imports", "문서/없음.md"), ("imports", "문서"), ("skills", "스킬 모음/없음"),
                         ("skills", "문서/원칙 하나.md"), ("board", "도구/없음.py"), ("board", "도구"),
                         ("hubs", "없는 허브"), ("hubs", "문서/원칙 하나.md")):
            with self.subTest(key=key, bad=bad):
                self.write_manifest({**MANIFEST, key: [bad] if key in ("imports", "skills") else bad})
                self.assert_stops(None, key, bad)

    def test_unrunnable_board_stops(self):
        board = self.write(self.brain / "도구" / "보드", "#!/bin/sh\nexit 0\n")
        board.chmod(0o644)
        self.write_manifest({**MANIFEST, "board": "도구/보드"})
        self.assert_stops(None, "board", "도구/보드")

    def test_same_skill_name_twice_stops(self):
        self.write(self.brain / "다른 모음" / "할 일" / "SKILL.md", "다른 할 일\n")
        self.write_manifest({**MANIFEST, "skills": ["스킬 모음/할 일", "다른 모음/할 일"]})
        self.assert_stops(None, "skills", "할 일")


class Failures(SeatCase):
    def test_missing_second_brain_folder_stops(self):
        self.assert_stops(self.base(brain=self.home / "아직 없음"), "clone", "아직 없음")

    @unittest.skipIf(hasattr(os, "geteuid") and os.geteuid() == 0, "root 는 권한에 막히지 않는다")
    def test_partial_failure_keeps_config_and_resumes(self):
        self.write_config({"seat": "~/지휘 자리", "repos": []})
        before = self.config.read_bytes()
        locked = self.seat / ".claude"
        locked.mkdir()
        locked.chmod(0o500)
        self.addCleanup(locked.chmod, 0o700)
        args = self.base()
        r, token = self.plan(args)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        failed = self.run_setup("apply", *args, "--plan", token)
        self.assertEqual(failed.returncode, 3, failed.stdout + failed.stderr)
        self.assertRegex(failed.stdout, r"(?m)^못 쓴 것: .*conductor\.json")
        self.assertEqual(self.config.read_bytes(), before)
        written = {p: v for p, v in self.snapshot(self.seat).items() if v[0] == "파일"}
        for path in written:
            self.assertRegex(failed.stdout, rf"(?m)^쓴 것: .*{re.escape(Path(path).name)}")
        locked.chmod(0o700)
        # 지난 확인값으로는 이어서 쓰지 못한다. 다시 계획하고 승인받는다
        if written:
            stale = self.run_setup("apply", *args, "--plan", token)
            self.assertEqual(stale.returncode, 2, stale.stdout + stale.stderr)
        self.install(args)
        after = self.snapshot(self.seat)
        for path, value in written.items():
            self.assertEqual(after[path], value, "이미 쓴 파일을 또 썼다")
        self.assertEqual(self.read_config()["secondBrain"], {"path": "~/두뇌 저장소"})
        self.assertTrue((self.seat / ".claude" / "skills" / "할 일").is_symlink())

    def test_missing_repos_ask_then_skip(self):
        plain = self.home / "그냥 폴더"
        plain.mkdir()
        inside = self.repo / "안쪽 폴더"
        inside.mkdir()
        gone = self.home / "없는 레포"
        old_gone = self.home / "설정에 있던 없는 레포"
        self.write_config({"seat": str(self.seat), "repos": [str(old_gone)]})
        args = [*self.base(), "--repo", plain, "--repo", inside, "--repo", gone]
        self.assert_asks(args, plain.name, inside.name, gone.name, old_gone.name)
        self.install([*args, "--skip-missing-repos"])
        self.assertEqual(self.read_config()["repos"], ["~/작업 레포"])

    def test_board_failure_does_not_fail_hook(self):
        cases = {"도구/보드 판.py": "import pathlib, sys\npathlib.Path('돌았다').touch()\nsys.exit(7)\n",
                 "도구/보드 '판'.sh": "touch 돌았다\nexit 7\n",
                 "도구/보드 판": "#!/bin/sh\ntouch 돌았다\nexit 7\n"}
        for i, (rel, text) in enumerate(cases.items()):
            with self.subTest(board=rel):
                seat = self.home / f"자리 {i}"
                seat.mkdir()
                board = self.write(self.brain / rel, text)
                if not board.suffix:
                    board.chmod(0o755)
                self.write_manifest({**MANIFEST, "board": rel})
                if self.config.exists():
                    self.config.unlink()
                self.install(self.base(seat=seat))
                data = json.loads((seat / ".claude" / "settings.json").read_text(encoding="utf-8"))
                commands = [h["command"] for g in data["hooks"]["SessionStart"] for h in g["hooks"]]
                self.assertEqual(len(commands), 1)
                r = subprocess.run(["sh", "-c", commands[0]], env=self.env, cwd=seat, capture_output=True, timeout=30)
                self.assertEqual(r.returncode, 0, commands[0])
                self.assertTrue((seat / "돌았다").exists(), f"보드가 돌지 않았다: {commands[0]}")

    def test_never_writes_into_second_brain(self):
        inside = self.brain / "안쪽 자리"
        inside.mkdir()
        self.assert_stops(self.base(seat=inside), "안쪽 자리")
        # 경로를 바꿀 때는 옛 세컨드브레인에도 쓰지 않는다
        new = self.home / "새 저장소"
        self.make_brain(new)
        self.write_config({"repos": [], "secondBrain": {"path": "~/두뇌 저장소"}})
        self.assert_stops(self.base(seat=inside, brain=new), "안쪽 자리")
        trap = self.brain / "덫"
        trap.mkdir()
        target = self.write(self.brain / "덫 파일", "{}\n")
        for rel, to in ((".claude", trap), (".claude/skills", trap), (".claude/settings.json", target),
                        ("CLAUDE.md", target)):
            with self.subTest(link=rel):
                link = self.seat / rel
                link.parent.mkdir(exist_ok=True)
                link.symlink_to(to)
                try:
                    self.assert_stops()
                    self.assert_stops(self.base(brain=new))
                finally:
                    link.unlink()
        self.config.unlink()
        self.config.symlink_to(target)
        self.assert_stops()


class Transitions(SeatCase):
    def test_second_run_writes_nothing(self):
        _, token = self.install()
        before = self.snapshot()
        r, again = self.plan()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("바꿀 것 없음", r.stdout)
        self.assertIsNone(again)
        done = self.run_setup("apply", *self.base(), "--plan", token)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("바꿀 것 없음", done.stdout)
        # 자리만 주면 나머지 값은 설정에서 읽는다
        r, _ = self.plan(["--seat", self.seat])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("바꿀 것 없음", r.stdout)
        self.assertEqual(before, self.snapshot())

    def test_existing_imports_are_not_repeated(self):
        first = (self.brain / MANIFEST["imports"][0]).resolve()
        second = (self.brain / MANIFEST["imports"][1]).resolve()
        (self.seat / "USER.md").symlink_to(first)                        # 링크를 거친다
        self.write(self.seat / "안내.md", "@~/두뇌\\ 저장소/규칙/자리\\ 규칙.md\n")   # 다른 문서를 거치고 ~ 로 적었다
        original = "# 내 자리\n\n@USER.md\n@안내.md\n"
        self.write(self.seat / "CLAUDE.md", original)
        self.install()
        self.assertEqual((self.seat / "CLAUDE.md").read_text(encoding="utf-8"), original)
        # 바로 적은 줄도 한 번만 남는다
        self.write(self.seat / "CLAUDE.md", "@~/두뇌\\ 저장소/문서/원칙\\ 하나.md\n")
        self.install()
        self.assertEqual(sorted(self.imports()), sorted([first, second]))

    def test_inert_import_text_does_not_count(self):
        line = "@~/두뇌\\ 저장소/문서/원칙\\ 하나.md"
        original = f"# 자리\n\n```\n{line}\n```\n\n예: `{line}`\n\n<!--\n{line}\n-->\n"
        self.write(self.seat / "CLAUDE.md", original)
        self.install()
        self.assertTrue((self.seat / "CLAUDE.md").read_text(encoding="utf-8").startswith(original))
        self.assertEqual(sorted(self.imports()), sorted((self.brain / x).resolve() for x in MANIFEST["imports"]))

    def test_existing_board_hook_is_not_repeated(self):
        absolute = shlex.quote(str(self.brain / MANIFEST["board"]))
        for command in ('python3 "$HOME/두뇌 저장소/도구/보드 판.py" 2>/dev/null || true',
                        'python3 "${HOME}/두뇌 저장소/도구/보드 판.py"',
                        "python3 ~/두뇌\\ 저장소/도구/보드\\ 판.py || true", f"python3 {absolute}"):
            with self.subTest(command=command):
                hook = {"hooks": [{"type": "command", "command": command, "timeout": 15}]}
                self.write(self.seat / ".claude" / "settings.json",
                           dump({"effortLevel": "xhigh", "hooks": {"SessionStart": [hook]}}))
                r, _ = self.plan()
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                if "바꿀 것 없음" not in r.stdout:
                    self.install()
                self.assertEqual([h["command"] for h in self.hooks()], [command])

    def test_taken_skill_slots_are_kept(self):
        slot = self.seat / ".claude" / "skills" / "할 일"
        slot.parent.mkdir(parents=True)
        elsewhere = self.home / "다른 스킬"
        elsewhere.mkdir()
        makers = {"파일": lambda: slot.write_text("내 파일", encoding="utf-8"), "폴더": slot.mkdir,
                  "다른 링크": lambda: slot.symlink_to(elsewhere),
                  "끊긴 링크": lambda: slot.symlink_to(self.home / "사라진 스킬")}
        for name, make in makers.items():
            with self.subTest(slot=name):
                make()
                try:
                    before = self.snapshot(slot.parent)
                    r, token = self.plan()
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                    self.assertIn("할 일", self.notices(r))
                    if token:
                        self.install()
                    self.assertEqual(before, self.snapshot(slot.parent))
                finally:
                    if slot.is_dir() and not slot.is_symlink():
                        slot.rmdir()
                    else:
                        slot.unlink()
        # 글자가 달라도 같은 폴더를 가리키는 링크는 이미 연결된 것이다
        slot.symlink_to(os.path.relpath(self.brain / "스킬 모음/할 일", slot.parent))
        r, _ = self.plan()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("할 일", self.notices(r))

    def test_leftover_links_are_reported(self):
        self.install()
        before = self.snapshot(self.seat)
        self.write_manifest({"imports": MANIFEST["imports"][:1], "hubs": MANIFEST["hubs"]})
        r, token = self.plan()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("바꿀 것 없음", r.stdout)
        self.assertIsNone(token)
        notices = self.notices(r)
        for gone in ("자리 규칙.md", "할 일", "보드 판.py"):
            self.assertIn(gone, notices)
        self.assertNotIn("원칙 하나.md", notices)
        self.assertEqual(before, self.snapshot(self.seat))

    def test_moved_second_brain_reports_old_links(self):
        self.install()
        moved = self.home / "새 저장소"
        shutil.copytree(self.brain, moved)
        old_text = (self.seat / "CLAUDE.md").read_text(encoding="utf-8")
        r, _ = self.install(self.base(brain=moved))
        notices = self.notices(r)
        for old in ("원칙 하나.md", "자리 규칙.md", "할 일", "보드 판.py"):
            self.assertIn(old, notices)
        self.assertEqual(self.read_config()["secondBrain"], {"path": "~/새 저장소"})
        self.assertTrue((self.seat / "CLAUDE.md").read_text(encoding="utf-8").startswith(old_text))
        self.assertIn((moved / MANIFEST["imports"][0]).resolve(), self.imports())

    def test_human_files_are_preserved(self):
        original = "# 내가 쓴 안내\n\n지우면 안 되는 줄"   # 끝에 줄바꿈이 없다
        self.write(self.seat / "CLAUDE.md", original)
        old_doc = self.write(self.seat / "designs" / "옛 설계서.md", "지우면 안 되는 설계서\n")
        designs = self.snapshot(old_doc.parent)
        mine = {"effortLevel": "xhigh", "permissions": {"deny": ["Read(비밀)"]},
                "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo 끝"}]}],
                          "SessionStart": [{"matcher": "startup", "hooks": [{"type": "command", "command": "echo 'x"}]}]}}
        self.write(self.seat / ".claude" / "settings.json", dump(mine))
        self.write_config({"memo": "내 메모", "seat": str(self.seat), "repos": [],
                           "secondBrain": {"note": "남길 값"}, "last": [1]})
        self.config.chmod(0o600)
        r, _ = self.install()
        text = (self.seat / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(original + "\n"))
        added = [ln for ln in text[len(original):].splitlines() if ln.strip()]
        self.assertEqual(len(added), 2)
        self.assertTrue(all(ln.startswith("@") for ln in added), added)
        for ln in added:
            self.assertIn("+" + ln, r.stdout)   # 더할 줄이 차이로 보인다
        # 설정 파일의 차이에는 안 바뀐 줄을 보이지 않는다(훅 명령 같은 값). 다른 파일은 앞뒤 줄도 보인다
        for unchanged in ("echo 'x", "내 메모"):
            self.assertNotIn(unchanged, r.stdout)
        self.assertIn("\n 지우면 안 되는 줄\n", r.stdout)
        # 템플릿에만 있는 줄은 참고로만 보인다
        title = next(ln for ln in TEMPLATE.read_text(encoding="utf-8").splitlines() if ln.startswith("#") and "{{" not in ln)
        self.assertIn("참고: 템플릿에만 있는 줄", r.stdout)
        self.assertIn(title, r.stdout)
        self.assertNotIn(title, text)
        self.assertEqual(self.snapshot(old_doc.parent), designs)
        self.assertTrue((self.seat / "docs").is_dir())
        got = self.settings()
        self.assertEqual(got["effortLevel"], "xhigh")
        self.assertIn("effortLevel", self.notices(r))
        self.assertEqual(got["permissions"], mine["permissions"])
        self.assertEqual(got["hooks"]["Stop"], mine["hooks"]["Stop"])
        self.assertIn(mine["hooks"]["SessionStart"][0], got["hooks"]["SessionStart"])
        self.assertEqual(len(self.hooks()), 2)
        cfg = self.read_config()
        self.assertEqual(list(cfg), ["memo", "seat", "repos", "secondBrain", "last"])
        self.assertEqual((cfg["memo"], cfg["seat"], cfg["last"]), ("내 메모", str(self.seat), [1]))
        self.assertEqual(cfg["secondBrain"], {"note": "남길 값", "path": "~/두뇌 저장소"})
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o600)

    def test_symlinked_config_stays_a_link(self):
        real = self.write(self.home / "설정 원본" / "conductor.json", dump({"keep": True}))
        self.config.symlink_to(real)
        self.install()
        self.assertTrue(self.config.is_symlink())
        saved = json.loads(real.read_text(encoding="utf-8"))
        self.assertEqual((saved["keep"], saved["seat"]), (True, "~/지휘 자리"))

    def test_seat_move_needs_its_own_approval(self):
        old = self.home / "옛 자리"
        self.write(old / "CLAUDE.md", "옛 안내\n")
        self.write_config({"seat": "~/옛 자리", "repos": []})
        old_before = self.snapshot(old)
        self.assert_asks(self.base(), "옛 자리", "지휘 자리")
        moved = [*self.base(), "--move-seat"]
        _, token = self.plan(moved)
        self.assertIsNotNone(token)
        # 확인값이 있어도 따로 승인(--move-seat)하지 않으면 묻는 상태다
        before = self.snapshot()
        r = self.run_setup("apply", *self.base(), "--plan", token)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(before, self.snapshot())
        self.install(moved)
        self.assertEqual(self.read_config()["seat"], "~/지휘 자리")
        self.assertEqual(old_before, self.snapshot(old))

    def test_link_inside_second_brain_may_point_outside(self):
        real = self.home / "밖 스킬"
        self.write(real / "SKILL.md", "밖에 있는 스킬\n")
        (self.brain / "스킬 모음" / "바깥 일").symlink_to(real)
        self.write_manifest({**MANIFEST, "skills": ["스킬 모음/바깥 일"]})
        self.install()
        self.assertEqual((self.seat / ".claude" / "skills" / "바깥 일").resolve(), real.resolve())
        # 목록에서 빼면 실제 파일이 밖에 있어도 남은 연결로 알린다
        self.write_manifest({**MANIFEST, "skills": []})
        r, _ = self.plan()
        self.assertIn("바깥 일", self.notices(r))


class Concurrency(SeatCase):
    def test_change_after_plan_is_refused(self):
        self.write(self.seat / "CLAUDE.md", "# 자리\n")
        self.write(self.seat / ".claude" / "settings.json", dump({"model": "처음"}))
        self.write_config({"seat": str(self.seat), "repos": []})
        changes = {
            "안내문": lambda: self.write(self.seat / "CLAUDE.md", "# 자리\n사람이 더한 줄\n"),
            "설정": lambda: self.write(self.seat / ".claude" / "settings.json", dump({"model": "나중"})),
            "지휘 설정": lambda: self.write_config({"seat": str(self.seat), "repos": [], "memo": "새 메모"}),
            "연결 목록": lambda: self.write_manifest({**MANIFEST, "imports": MANIFEST["imports"][:1]}),
        }
        args = self.base()
        for name, change in changes.items():
            with self.subTest(changed=name):
                _, token = self.plan(args)
                self.assertIsNotNone(token)
                change()
                self.assert_refused(args, token)
        _, token = self.plan(args)
        other = self.home / "다른 레포"
        self.git_init(other)
        self.assert_refused([*args, "--repo", other], token)   # 승인한 인자와 다르다
        self.install(args)
        self.assertIn("사람이 더한 줄", (self.seat / "CLAUDE.md").read_text(encoding="utf-8"))

    def assert_refused(self, args, token):
        before = self.snapshot()
        r = self.run_setup("apply", *args, "--plan", token)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertRegex(r.stderr, r"(?m)^멈춤: ")
        self.assertEqual(before, self.snapshot(), "승인한 뒤 바뀌었는데 썼다")


if __name__ == "__main__":
    unittest.main()
