# Who Broke It First

Find the first change that made a repeatable check fail. Each probe uses a fresh temporary Git clone sharing the source object database. Your current branch, index and uncommitted edits stay in place.

## Install

Copy the folder `skills/who-broke-it-first` into the target project's skill directory. Keep the scripts alongside SKILL.md.

| Client | Directory |
| --- | --- |
| Claude Code | `.claude/skills/` |
| Codex | `.agents/skills/` |
| Cursor | `.cursor/skills/` |

Reload the client and ask “Use who-broke-it-first to find when the total changed from 42. It worked in v1.0 and fails at HEAD. Use the same input for every run.”

## Try it directly

Requires Git and Python 3.9+. From a trusted repository, use the actual path to the installed script and a known good tag. This example assumes a Python function that should return 42.

```sh
python .agents/skills/who-broke-it-first/scripts/trace.py v1.0 HEAD -- python /absolute/path/to/check_total.py
```

Save this fixed probe outside the repository as `check_total.py`.

```python
import sys
sys.path.insert(0, ".")
try:
    from invoice import total
    result = total(40, 2)
except Exception as error:
    print(type(error).__name__)
    sys.exit(125)
sys.exit(0 if result == 42 else 1)
```

The check must exit 0 for working, 1 for this specific defect, and 125 for unavailable prerequisites. Other codes and timeouts stop the investigation. Use a wrapper to distinguish exceptions from a symptom. The driver exits 0 for a verified boundary and 2 for inconclusive results or invalid arguments.

The script tests both endpoints, bisects the first-parent history, and repeats both sides of the boundary. A merge can be the first failing integration. A regression that disappears and returns requires a narrower range. Repeated checks cannot exclude all flakiness.

Temporary clones exclude ignored files, local dependencies and uncommitted edits. They are not a security sandbox. Use trusted history, offline checks and disposable fixtures. Avoid changing the repository during a run. Each check defaults to 60 seconds. Use `--timeout 120` before the revisions to change it.

## Verify locally

Run `python -m unittest discover -s tests -v` from this directory. The tests create disposable Git histories and exercise a known regression, dirty checkout, inconsistent results, unavailable check and incorrect baseline.
