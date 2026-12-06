#!/usr/bin/env python3
"""덜기 점검 알림 판정(harness-doctor/scripts/eval_baseline.py) 테스트 — ADR-045. hooks/tests/eval-baseline.sh 가 부른다.

#61 끝 조건: 기준점과 다른 모델이면 한 줄 알림, 같으면 없음.
대상 레포(하네스 레포 표지 plugins/claude-harness/.claude-plugin/plugin.json 없음)는 같은 이름 파일이 있어도 「해당 없음」(리뷰 W1). 칸이 여럿이면 날짜가 가장 늦은 칸만 비교한다(리뷰 W2, ADR-045 D4).
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "plugins" / "claude-harness" / "skills" / "harness-doctor" / "scripts" / "eval_baseline.py"
BASE = {"fire": {"model": "claude-opus-5-5", "claude_code": "2.1.332", "harness": "0.41.0",
                 "judge_model": None, "date": "2026-11-26"}, "outcome": None}


class EvalBaselineCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write_base(self, data, harness=True):
        (self.root / "evals").mkdir()
        (self.root / "evals" / "baseline.json").write_text(json.dumps(data), encoding="utf-8")
        if harness:
            marker = self.root / "plugins" / "claude-harness" / ".claude-plugin"
            marker.mkdir(parents=True)
            (marker / "plugin.json").write_text('{"name": "claude-harness"}', encoding="utf-8")

    def run_check(self, model):
        return subprocess.run([sys.executable, str(SCRIPT), model, "--root", str(self.root)],
                              capture_output=True, encoding="utf-8", timeout=30)

    def test_different_model_alerts(self):
        self.write_base(BASE)
        r = self.run_check("claude-opus-5-6")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lines = [l for l in r.stdout.splitlines() if l.strip()]
        self.assertEqual(len(lines), 1, r.stdout)
        self.assertIn("덜기 점검을 돌릴 때", lines[0])
        self.assertIn("claude-opus-5-5", lines[0])
        self.assertIn("claude-opus-5-6", lines[0])

    def test_same_model_with_context_suffix_is_quiet(self):
        self.write_base(BASE)
        r = self.run_check("claude-opus-5-5[1m]")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("덜기 점검을 돌릴 때", r.stdout)

    def test_only_latest_slot_is_compared(self):
        self.write_base({"fire": BASE["fire"], "outcome": {"model": "claude-opus-5-6", "date": "2026-12-10"}})
        r = self.run_check("claude-opus-5-6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("덜기 점검을 돌릴 때", r.stdout)

    def test_target_repo_with_same_name_file_is_not_applicable(self):
        self.write_base({"accuracy": 0.91, "model": "gpt-4o"}, harness=False)
        r = self.run_check("claude-opus-5-6")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("해당 없음", r.stdout)
        self.assertNotIn("덜기 점검을 돌릴 때", r.stdout)


if __name__ == "__main__":
    unittest.main()
