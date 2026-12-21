"""First-parent regression bisect. Python 3.9+, Git, no third-party modules."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def git(*args, cwd=None):
    return subprocess.check_output(
        ["git", *args], cwd=cwd, text=True, encoding="utf-8", errors="replace"
    ).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--report", type=Path, help="Write a new private JSON report including command and diff")
    parser.add_argument("good")
    parser.add_argument("bad")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command or args.timeout < 1:
        parser.error("Provide a positive timeout and a check after --")
    if args.report and args.report.exists():
        parser.error("Report already exists. Choose a new path.")
    if any(os.environ.get(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE",
                                      "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")):
        raise ValueError("Unset Git checkout overrides before running.")

    def resolve(ref):
        return git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")

    good, bad = resolve(args.good), resolve(args.bad)
    chain = [good] + git("rev-list", "--reverse", "--first-parent",
                         good + ".." + bad).splitlines()
    if len(chain) < 2 or resolve(chain[1] + "^1") != good:
        raise ValueError("Choose distinct endpoints on the same first-parent chain.")
    root = git("rev-parse", "--show-toplevel")
    results = {}

    def probe(rev, expected=None):
        with TemporaryDirectory(prefix="regression-") as tmp:
            dest = Path(tmp) / "checkout"
            git("clone", "--quiet", "--shared", "--no-checkout", "--", root, str(dest))
            git("checkout", "--quiet", "--detach", rev, cwd=dest)
            result = subprocess.run(args.command, cwd=dest, timeout=args.timeout,
                                    stdin=subprocess.DEVNULL).returncode
        if result not in (0, 1):
            raise ValueError(f"Check unavailable at {rev} (exit {result})")
        print(rev, "FAIL" if result else "PASS", flush=True)
        if rev in results and results[rev] != result:
            raise ValueError(f"Inconsistent check at {rev}")
        if expected is not None and result != expected:
            raise ValueError(f"Unexpected baseline at {rev}")
        results[rev] = result
        return result

    lo, hi = 0, len(chain) - 1
    probe(good, 0)
    probe(bad, 1)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if probe(chain[mid]):
            hi = mid
        else:
            lo = mid
    probe(chain[lo], 0)
    probe(chain[hi], 1)
    print("Passing parent:", chain[lo])
    print("First failing commit (first-parent):", chain[hi])
    print(git("show", "-s", "--format=%s", chain[hi]))
    if args.report:
        report = {
            "good": good, "bad": bad, "parent": chain[lo], "first_failing": chain[hi],
            "check_argv": args.command, "timeout_seconds": args.timeout,
            "confidence": "Both boundary revisions reproduced twice. Assumes one persistent first-parent transition.",
            "tested": results,
            "diff": git("diff", "--no-ext-diff", "--no-textconv", chain[lo], chain[hi]),
        }
        fd = os.open(args.report, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(report, output, indent=2)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print("Inconclusive:", exc, file=sys.stderr)
        sys.exit(2)
