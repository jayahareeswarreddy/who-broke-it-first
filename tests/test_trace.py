from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/who-broke-it-first/scripts/trace.py"
CHECK = "from pathlib import Path; import sys; sys.exit(int(Path('state').read_text()))"


class Regression(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.org")
        self.git("config", "user.name", "Test")
        self.revs = []
        for i in range(5):
            (self.root / "state").write_text(str(int(i >= 3)))
            self.git("add", "state")
            self.git("commit", "--no-gpg-sign", "--allow-empty", "-qm", str(i))
            self.revs.append(self.git("rev-parse", "HEAD"))

    def trace(self, check=CHECK, good=0, options=()):
        return subprocess.run([sys.executable, str(SCRIPT), *options, self.revs[good], "HEAD",
                               "--", sys.executable, "-c", check],
                              cwd=self.root, capture_output=True, text=True)

    def test_dirty_tree(self):
        (self.root / "state").write_text("in progress")
        result = self.trace()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Passing parent: " + self.revs[2], result.stdout)
        self.assertIn("First failing commit (first-parent): " + self.revs[3], result.stdout)
        self.assertEqual((self.root / "state").read_text(), "in progress")
        self.assertEqual(self.git("branch", "--show-current"), "main")

    def test_unavailable(self):
        result = self.trace("raise SystemExit(125)")
        self.assertIn("exit 125", result.stderr)
        self.assertEqual(result.returncode, 2)

    def test_report(self):
        options = ["--report", "result.json"]
        result = self.trace(options=options)
        self.assertEqual(result.returncode, 0, result.stderr)
        path = self.root / "result.json"
        data = json.loads(path.read_text())
        self.assertEqual(data["first_failing"], self.revs[3])
        self.assertIn("diff --git a/state", data["diff"])
        self.assertEqual(data["check_argv"][-1], CHECK)
        self.assertEqual(self.trace(options=options).returncode, 2)
        self.assertEqual(data, json.loads(path.read_text()))

    def test_wrong_baseline(self):
        self.assertIn("Unexpected baseline", self.trace(good=3).stderr)

    def test_merge_reports_integration(self):
        self.git("switch", "-qc", "integration", self.revs[2])
        self.git("merge", "--no-ff", "-qm", "integrate", self.revs[-1])
        head = self.git("rev-parse", "HEAD")
        result = self.trace()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("First failing commit (first-parent): " + head, result.stdout)
        self.assertIn("Passing parent: " + self.revs[2], result.stdout)
        self.assertIn("first-parent chain", self.trace(good=3).stderr)

    def test_invalid_revision(self):
        self.assertIn("Inconclusive", self.trace(good=-1).stderr)

    def test_flaky(self):
        flag = self.root / "flag"
        check = f"""from pathlib import Path
flag = Path({str(flag)!r})
if Path('state').read_text() == '0':
    if flag.exists():
        raise SystemExit(1)
    flag.touch()
{CHECK}"""
        self.assertIn("Inconsistent check", self.trace(check, 2).stderr)
