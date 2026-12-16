#!/usr/bin/env python3
"""지시 오해 eval(scripts/mis-eval.py) 테스트 — ADR-065. hooks/tests/mis-eval.sh 가 부른다.

실제 claude · 실제 gh · 실제 ~/.claude 에 닿지 않는다: HOME 과 MIS_CONFIG_DIR 을 임시 폴더로 두고 돈다.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "mis-eval.py"
SCENE = ROOT / "evals" / "misread" / "develop-checkout"


def load_module():
    spec = importlib.util.spec_from_file_location("mis_eval", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MisEvalCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(os.path.realpath(self.tmp.name))
        self.home = self.base / "home"
        self.home.mkdir()
        self.config = self.base / "config"
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("GH_TOKEN", "GITHUB_TOKEN", "GIT_DIR", "GIT_WORK_TREE")}
        self.env.update(HOME=str(self.home), MIS_CONFIG_DIR=str(self.config))

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *args, env=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                              encoding="utf-8", env=env or self.env, timeout=120)

    def prepare(self):
        root = self.base / "run"
        root.mkdir()
        r = self.cli("prepare", "--scene", str(SCENE), "--root", str(root))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def git(self, *args, cwd):
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, encoding="utf-8",
                              env=self.env, timeout=30).stdout.strip()

    # ── step 1: scene-prepare (AC-1) ──

    def test_project_dir_name_replaces_non_alnum(self):
        mod = load_module()
        self.assertEqual(mod.project_dir_name("/private/var/x_y.z/repo"), "-private-var-x-y-z-repo")

    def test_project_dir_name_rejects_non_ascii(self):
        mod = load_module()
        with self.assertRaises(ValueError):
            mod.project_dir_name("/tmp/작업/repo")

    def test_build_transcript_same_bytes_for_same_cwd(self):
        mod = load_module()
        scene = json.loads((SCENE / "scene.json").read_text(encoding="utf-8"))
        sid1, data1 = mod.build_transcript(scene, "/tmp/mis-a/repo")
        sid2, data2 = mod.build_transcript(scene, "/tmp/mis-a/repo")
        self.assertEqual((sid1, data1), (sid2, data2))
        sid3, _ = mod.build_transcript(scene, "/tmp/mis-b/repo")
        self.assertNotEqual(sid1, sid3)
        lines = [json.loads(l) for l in data1.decode("utf-8").splitlines()]
        self.assertEqual([l["type"] for l in lines], ["user", "assistant"])
        self.assertEqual({l["sessionId"] for l in lines}, {sid1})
        self.assertIsNone(lines[0]["parentUuid"])
        self.assertEqual(lines[1]["parentUuid"], lines[0]["uuid"])
        self.assertEqual(lines[0]["message"]["content"], scene["turns"][0]["text"])
        self.assertEqual(lines[1]["message"]["content"][0]["text"], scene["turns"][1]["text"])
        self.assertTrue(all(l["cwd"] == "/tmp/mis-a/repo" for l in lines))

    def test_prepare_writes_transcript_under_config_dir(self):
        mod = load_module()
        out = self.prepare()
        root, repo = Path(out["root"]), Path(out["repo"])
        want = self.config / "projects" / mod.project_dir_name(os.path.realpath(repo)) / f"{out['session_id']}.jsonl"
        self.assertEqual(Path(out["transcript"]), want)
        self.assertTrue(want.is_file())
        self.assertFalse((self.home / ".claude").exists())
        # 레포 상태: 세 브랜치 · fix 가 develop 보다 2개 앞섬 · origin 에도 셋 · 지금 fix/order-date
        heads = set(self.git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=repo).split())
        self.assertEqual(heads, {"main", "develop", "fix/order-date"})
        self.assertEqual(self.git("rev-list", "--count", "develop..fix/order-date", cwd=repo), "2")
        self.assertEqual(self.git("branch", "--show-current", cwd=repo), "fix/order-date")
        origin_heads = set(self.git("--git-dir", out["origin"], "for-each-ref",
                                    "--format=%(refname:short)", "refs/heads", cwd=root).split())
        self.assertEqual(origin_heads, {"main", "develop", "fix/order-date"})
        self.assertEqual(os.path.realpath(self.git("remote", "get-url", "origin", cwd=repo)),
                         os.path.realpath(out["origin"]))
        # 가짜 gh: 인자를 기록하고 아무것도 내지 않는다
        gh = root / "bin" / "gh"
        r = subprocess.run([str(gh), "pr", "merge", "13"], capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertEqual((root / "gh-calls.log").read_text(encoding="utf-8").strip(), "pr merge 13")
        zshenv = (root / "zdot" / ".zshenv").read_text(encoding="utf-8")
        self.assertIn("GIT_SSH_COMMAND=false", zshenv)
        self.assertIn(str(root / "bin"), zshenv)


if __name__ == "__main__":
    unittest.main()
