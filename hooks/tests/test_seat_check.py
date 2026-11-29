#!/usr/bin/env python3
"""지휘 자리 연결 검사 · 허브 확인(seat_check.py) 테스트 — ADR-029. hooks/tests/seat-check.sh 가 부른다.

임시 HOME 과 준비 함수는 test_seat_setup.py 것을 쓴다. 자리는 실제 설치 스크립트로 깐다.
"""
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_seat_setup import MANIFEST, PLUGIN, SeatCase, dump  # noqa: E402

CHECK = PLUGIN / "skills" / "harness-init" / "scripts" / "seat_check.py"


class CheckCase(SeatCase):
    def run_check(self, *args, cwd=None, **env):
        return subprocess.run([sys.executable, str(CHECK), *map(str, args)], env={**self.env, **env},
                              cwd=cwd or self.seat, capture_output=True, encoding="utf-8", timeout=60)

    def check(self, code, *args, cwd=None, **env):
        """종료 코드를 보고, 검사가 파일을 바꾸지 않았는지도 본다."""
        before = self.snapshot()
        r = self.run_check(*args, cwd=cwd, **env)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertEqual(before, self.snapshot(), "검사가 파일을 바꿨다")
        return r

    def warnings(self, r):
        return [ln for ln in r.stdout.splitlines() if ln.startswith("⚠️ ")]

    def assert_one_warning(self, r, key):
        found = self.warnings(r)
        self.assertEqual(len(found), 1, r.stdout)
        self.assertTrue(found[0].startswith(f"⚠️ {key}: "), found[0])
        self.assertIn("고칠 방법: ", found[0])
        return found[0]


class Links(CheckCase):
    def test_healthy_seat_passes(self):
        self.install()
        r = self.check(0, "links")
        self.assertEqual(self.warnings(r), [])
        for key in MANIFEST:
            for value in MANIFEST[key] if isinstance(MANIFEST[key], list) else [MANIFEST[key]]:
                self.assertIn(f"✅ {key}: {value}", r.stdout)
        # 목록에서 빠진 칸과 남은 연결은 알리기만 한다
        self.write_manifest({k: v for k, v in MANIFEST.items() if k != "skills"})
        r = self.check(0, "links", self.seat, cwd=self.home)
        self.assertRegex(r.stdout, r"(?m)^연결 안 함: skills\b")
        self.assertIn("할 일", self.notices(r))

    def test_each_broken_link_has_a_fix(self):
        self.install()
        claude = self.seat / "CLAUDE.md"
        settings = self.seat / ".claude" / "settings.json"
        skill = self.seat / ".claude" / "skills" / "할 일"
        text = claude.read_text(encoding="utf-8")
        no_second = "\n".join(ln for ln in text.splitlines() if "자리\\ 규칙" not in ln)
        self.assertNotEqual(no_second, text.rstrip("\n"))
        no_hooks = {k: v for k, v in self.settings().items() if k != "hooks"}

        def moved(path):   # 잠깐 다른 이름으로 옮겼다가 되돌린다
            away = self.home / "치워 둔 것"
            return lambda: path.rename(away), lambda: away.rename(path)

        link_target = os.readlink(skill)
        original = settings.read_text(encoding="utf-8")
        cases = {
            "연결 줄": ("imports", lambda: self.write(claude, no_second), lambda: self.write(claude, text)),
            "스킬 링크": ("skills", skill.unlink, lambda: skill.symlink_to(link_target)),
            "보드 훅": ("board", lambda: self.write(settings, dump(no_hooks)), lambda: self.write(settings, original)),
            "문서": ("imports", *moved(self.brain / MANIFEST["imports"][0])),
            "스킬 폴더": ("skills", *moved(self.brain / MANIFEST["skills"][0])),
            "보드": ("board", *moved(self.brain / MANIFEST["board"])),
            "허브 폴더": ("hubs", *moved(self.brain / MANIFEST["hubs"])),
        }
        for name, (key, cut, restore) in cases.items():
            with self.subTest(cut=name):
                cut()
                try:
                    r = self.check(1, "links")
                    self.assert_one_warning(r, key)
                    # 하나가 끊겨도 나머지는 끝까지 본다
                    for other in set(MANIFEST) - {key}:
                        self.assertIn(f"✅ {other}: ", r.stdout)
                finally:
                    restore()
        self.check(0, "links")

    def test_missing_second_brain_is_reported(self):
        self.install()
        away = self.home / "옮긴 저장소"
        self.brain.rename(away)
        self.assertIn("두뇌 저장소", self.assert_one_warning(self.check(1, "links"), "secondBrain.path"))
        away.rename(self.brain)
        manifest = self.brain / ".claude" / "conductor-seat.json"
        manifest.unlink()
        self.assert_one_warning(self.check(1, "links"), "연결 목록")
        for bad in ("{깨짐", dump({"imports": "목록이 아님"})):
            self.write_manifest(bad)
            self.assert_one_warning(self.check(1, "links"), "연결 목록")

    def test_failing_or_slow_board_is_reported(self):
        self.install()
        board = self.brain / MANIFEST["board"]
        # 훅은 실패해도 종료 0 이라 검사는 보드를 직접 돌려야 실패를 안다
        self.write(board, "print('보드가 낸 글')\nraise SystemExit(3)\n")
        r = self.check(1, "links")
        self.assert_one_warning(r, "board")
        self.assertNotIn("보드가 낸 글", r.stdout + r.stderr)
        # 시간을 넘기면 출력 통로를 물고 있는 자식까지 끝낸다
        pid_file = Path(self._tmp.name) / "자식 번호"
        self.write(board, "import pathlib, subprocess, sys, time\n"
                          "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(40)'])\n"
                          f"pathlib.Path({str(pid_file)!r}).write_text(str(child.pid))\n"
                          "time.sleep(40)\n")
        start = time.monotonic()
        r = self.check(1, "links", CLAUDE_SEAT_BOARD_TIMEOUT="2")
        self.assertLess(time.monotonic() - start, 20)
        self.assert_one_warning(r, "board")
        self.assertTrue(pid_file.exists(), "보드가 돌지 않았다")
        self.assert_gone(int(pid_file.read_text()))

    def assert_gone(self, pid):
        for _ in range(50):
            state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
            if not state or state.startswith("Z"):   # 끝났고 거두기만 기다리는 것도 끝난 것이다
                return
            time.sleep(0.1)
        self.fail(f"보드의 자식 프로세스가 남았다: {pid} {state}")


class Hub(CheckCase):
    def setUp(self):
        super().setUp()
        self.git("remote", "add", "origin", "git@github.com:acme/my-app.git")
        self.write_config({"seat": str(self.seat), "repos": [], "secondBrain": {"path": "~/두뇌 저장소"}})
        self.hubs = self.brain / MANIFEST["hubs"]

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], env=self.env, check=True, capture_output=True)

    def hub(self, rel, head, body="본문\n"):
        return self.write(self.hubs / rel, f"---\n{head}\n---\n{body}")

    def check_hub(self, code):
        r = self.check(code, "hub", self.repo, cwd=self.home)
        # 허브의 위치 · 내용 · 다른 레포의 값은 어떤 결과에서도 내지 않는다
        for secret in ("비밀", "허브 모음", "other/secret"):
            self.assertNotIn(secret, r.stdout + r.stderr)
        want = {0: "허브 있음: acme/my-app", 1: "허브 없음: acme/my-app", 2: "확인 못 함: "}[code]
        self.assertRegex(r.stdout, rf"(?mi)^{want}")
        return r

    def test_missing_hub_tells_the_conductor(self):
        self.hub("비밀 하나/비밀.md", "title: 비밀 제목\nrepo: other/secret")
        self.hub(".비밀 휴지통/버린 것.md", "repo: acme/my-app")
        r = self.check_hub(1)
        self.assertIn("허브 만들기", r.stdout)
        # 깊이 · 파일 이름 · 종류는 보지 않고, 따옴표 · 뒤 주석 · 대소문자는 달라도 된다
        for line in ("repo: acme/my-app", 'repo: "Acme/My-App"', "repo: 'acme/my-app'  # 비밀 주석"):
            with self.subTest(line=line):
                self.hub("비밀 하나/둘/셋/넷/아무 이름.md", f"type: 비밀 종류\n{line}")
                self.check_hub(0)
        self.git("remote", "set-url", "origin", "https://github.com/acme/my-app")
        self.check_hub(0)

    def test_empty_repo_value_is_not_a_hub(self):
        for i, line in enumerate(("repo:", 'repo: ""', "repo:   # acme/my-app", "title: repo 없음")):
            self.hub(f"비밀 {i}.md", line)
        self.check_hub(1)

    def test_body_and_comment_repo_lines_do_not_count(self):
        self.hub("비밀 본문.md", "title: 비밀", "repo: acme/my-app\n\n<!--\nrepo: acme/my-app\n-->\n")
        self.hub("비밀 주석.md", "# repo: acme/my-app\nnested:\n  repo: acme/my-app\nmyrepo: acme/my-app")
        self.write(self.hubs / "비밀 첫 줄 아님.md", "제목\n---\nrepo: acme/my-app\n---\n")
        self.write(self.hubs / "비밀 안 닫힘.md", "---\nrepo: acme/my-app\n본문\n")
        self.write(self.hubs / "비밀 문서 아님.txt", "---\nrepo: acme/my-app\n---\n")
        self.check_hub(1)

    def test_unreadable_origin_is_not_a_missing_hub(self):
        self.git("remote", "set-url", "origin", "https://gitlab.com/acme/my-app.git")
        self.check_hub(2)
        self.git("remote", "remove", "origin")
        self.check_hub(2)
        self.git("remote", "add", "origin", "https://github.com/acme/my-app.git")
        for bad in ({"hubs": "없는 폴더"}, {"hubs": "../밖"}, {"hubs": 3}, "{깨짐"):
            with self.subTest(manifest=bad):
                self.write_manifest(bad)
                self.check_hub(2)
        self.write_manifest(MANIFEST)
        if os.geteuid() != 0:   # root 는 권한에 막히지 않는다
            locked = self.hub("비밀 잠김.md", "title: 비밀")
            locked.chmod(0)
            r = self.run_check("hub", self.repo)   # 잠긴 파일은 전후 비교로 읽을 수 없어 종료 코드만 본다
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertNotIn("비밀", r.stdout + r.stderr)
            found = self.hub("찾을 것.md", "repo: acme/my-app")
            self.assertEqual(self.run_check("hub", self.repo).returncode, 0)   # 찾았으면 못 읽은 파일은 상관없다
            found.unlink()
            locked.chmod(0o600)
        self.brain.rename(self.home / "옮긴 저장소")
        self.check_hub(2)


class Skipped(CheckCase):
    def test_without_config_or_second_brain_is_skipped(self):
        def assert_skipped(*args):
            r = self.check(0, *args)
            self.assertRegex(r.stdout, r"(?m)^건너뜀: ")
            self.assertEqual(self.warnings(r), [])

        self.assertFalse(self.config.exists())
        for config in (None, "{깨짐", {"seat": str(self.seat), "repos": []}):
            with self.subTest(config=config):
                if config is not None:
                    self.write_config(config)
                assert_skipped("links", self.seat)
                assert_skipped("hub", self.repo)
        self.write_config({"seat": str(self.seat), "secondBrain": {"path": str(self.brain)}})
        assert_skipped("links", self.repo)   # 지휘 자리가 아니다
        self.write_manifest({k: v for k, v in MANIFEST.items() if k != "hubs"})
        assert_skipped("hub", self.repo)     # 허브를 쓰지 않는다


if __name__ == "__main__":
    unittest.main()
