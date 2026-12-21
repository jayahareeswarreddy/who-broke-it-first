# Who Broke It First

[![CI](https://github.com/jayahareeswarreddy/who-broke-it-first/actions/workflows/ci.yml/badge.svg)](https://github.com/jayahareeswarreddy/who-broke-it-first/actions/workflows/ci.yml)

> Yesterday the invoice total was $42. Today it's $40. Which commit dropped the shipping fee?

Find the first change that made a repeatable check fail. Each probe uses a fresh temporary Git clone sharing the source object database. Your current branch, index and uncommitted edits stay in place.

## See it work

Run `python examples/demo.py` in this clone with Git and Python 3.9+. It creates four disposable commits, locates the change and verifies both sides again. Here is an abbreviated run.

```text
b706e52 PASS
1dcaf8f FAIL
b706e52 PASS
1dcaf8f FAIL
Passing parent: b706e52
First failing commit (first-parent): 1dcaf8f
Drop shipping
```

## Install

```sh
git clone https://github.com/jayahareeswarreddy/who-broke-it-first.git
cd who-broke-it-first
```

Run `./install.ps1` in PowerShell or `bash install.sh` on macOS and Linux. Preview destinations with `-DryRun` or `--dry-run`. The installers detect Claude Code, Codex, Cursor and OpenClaw home directories and update only the three shipped skill files. Use `-Target ./custom/skills` or `--target ./custom/skills` for a specific directory. Start a new session afterward.

Alternatively, use the Claude Code plugin marketplace instead of a manual installation.

```text
/plugin marketplace add jayahareeswarreddy/who-broke-it-first
/plugin install who-broke-it-first@who-broke-it-first
```

### Manual installation

Copy the folder `skills/who-broke-it-first` into the target project's skill directory. Keep the scripts alongside SKILL.md.

| Client | Directory |
| --- | --- |
| Claude Code | `.claude/skills/` |
| Codex | `.agents/skills/` |
| Cursor | `.cursor/skills/` |

Reload the client and ask “Use who-broke-it-first to find when the total changed from 42. It worked in v1.0 and fails at HEAD. Use the same input for every run.”

## How it works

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

## Save evidence

Add `--report ../regression.json` before the two revisions to create a new JSON file after verification. It records the command as an argument array, tested revisions (0 passes, 1 fails), the parent-to-commit diff and the basis for confidence. Existing files are never overwritten. Store it outside the repository and review it before sharing. Arguments and source changes may contain sensitive information.

## Verify locally

Run `python -m unittest discover -s tests -v` from this directory. The tests create disposable Git histories and exercise a known regression, dirty checkout, inconsistent results, unavailable check and incorrect baseline.

See [agent evaluation scenarios](evals/scenarios.md) for prompt-level checks.

## FAQ

**Does it run on every session?** No. Running historical code requires a trusted check and an explicit investigation. No background hook is installed.

**What if the failing commit is a merge?** WBIF reports when the change entered the first-parent history. Investigate the merged branch separately to narrow it further.

**Can I use it without an AI assistant?** Yes. The Python driver works independently with Git and the standard library. It needs no API key.

## Part of a series

- [where-we-left-off](https://github.com/jayahareeswarreddy/where-we-left-off) carries context across sessions.
- [only-what-i-asked](https://github.com/jayahareeswarreddy/only-what-i-asked) keeps edits within scope.
- [break-the-loop](https://github.com/jayahareeswarreddy/break-the-loop) catches repeated unsuccessful fixes.

## License

[MIT](LICENSE)
