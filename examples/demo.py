"""Create a temporary history and run the real WBIF driver."""
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(__file__).resolve().parents[1] / "skills/who-broke-it-first/scripts/trace.py"
with tempfile.TemporaryDirectory() as folder:
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=folder, text=True).strip()

    git("init", "-q", "-b", "main")
    git("config", "user.name", "WBIF demo")
    git("config", "user.email", "demo@example.org")
    for i, cents in enumerate([4200, 4200, 4000, 4000]):
        (Path(folder) / "total.txt").write_text(str(cents))
        git("add", "total.txt")
        git("commit", "-qm", ["Invoice", "Notes", "Drop shipping", "Docs"][i],
            "--no-gpg-sign", "--allow-empty")
    check = """from pathlib import Path
file = Path('total.txt')
if not file.is_file():
    raise SystemExit(125)
raise SystemExit({'4200': 0, '4000': 1}.get(file.read_text(), 125))"""
    subprocess.run([sys.executable, str(script), "HEAD~3", "HEAD", "--",
                    sys.executable, "-c", check], cwd=folder, check=True)
