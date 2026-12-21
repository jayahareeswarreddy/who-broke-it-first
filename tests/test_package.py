import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
NAME = "who-broke-it-first"


class Package(unittest.TestCase):
    def test_metadata(self):
        base = ROOT / ".claude-plugin"
        plugin = json.loads((base / "plugin.json").read_text())
        market = json.loads((base / "marketplace.json").read_text())
        self.assertEqual(plugin["name"], NAME)
        self.assertEqual(market["plugins"][0]["name"], NAME)
        self.assertTrue((ROOT / "skills" / NAME / "SKILL.md").is_file())

    def exercise(self, command, dry):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "skills with spaces"
            command.append(str(target))
            subprocess.run(command + [dry], cwd=ROOT, check=True)
            self.assertFalse(target.exists())
            subprocess.run(command, cwd=ROOT, check=True)
            local = target / NAME / "local.txt"
            local.write_text("preserve")
            subprocess.run(command, cwd=ROOT, check=True)
            self.assertEqual(local.read_text(), "preserve")
            for rel in ("SKILL.md", "agents/openai.yaml", "scripts/trace.py"):
                self.assertEqual((target / NAME / rel).read_bytes(),
                                 (ROOT / "skills" / NAME / rel).read_bytes())

    def test_powershell(self):
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            self.skipTest("PowerShell unavailable")
        self.exercise([shell, "-NoProfile", "-ExecutionPolicy", "Bypass",
                       "-File", "install.ps1", "-Target"], "-DryRun")

    def test_bash(self):
        shell = shutil.which("bash")
        if sys.platform == "win32":
            shell = shutil.which("C:/Program Files/Git/bin/bash.exe")
        if not shell:
            self.skipTest("Bash unavailable")
        self.exercise([shell, "install.sh", "--target"], "--dry-run")
