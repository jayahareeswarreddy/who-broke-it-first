---
name: who-broke-it-first
description: Locate the first commit that introduced a reproducible regression between a working Git revision and a broken one. Use for requests like "when did this stop working", "which merge broke this test" or "bisect this bug". Avoid personal blame and unrelated code review.
---

# Who broke it first

When the user requests a saved report, use `--report PATH` before GOOD with a new private path outside the working tree. It contains the full check arguments and diff. Avoid sensitive arguments and do not upload the report automatically.

1. Identify the exact behavior, known good ref, failing ref (usually HEAD), and a repeatable local check. Inspect history and existing tests first. Ask for missing evidence if no reliable baseline exists. Uncommitted changes are excluded.
2. Confirm the check returns 0 for success and 1 only for this symptom. Use 125 for unavailable prerequisites and other errors. Prefer a fixed external check that works across revisions. A missing script, import failure or different failing test cannot establish a regression.
3. Run only trusted revisions and an authorized, offline, side-effect-free check. A temporary checkout isolates files but still runs code with your permissions. Avoid credentials, production access, package installation and network calls. Never reset or clean the user's checkout.
4. From the repository root run `python "<skill-dir>/scripts/trace.py" GOOD BAD -- PROGRAM ARG...`. Resolve the skill directory from this file. Use absolute paths for external checks. No shell expansion. Add `--timeout 120` before GOOD for longer probes.
5. Read the reported parent-to-commit diff with `git diff PARENT COMMIT`. Explain the relevant change if supported. Report the symptom, tested range, passing parent, failing commit, and repeat results. Distinguish the integration merge from the original branch change. Avoid attributing fault to a person.
6. If inconclusive, report the blocking revision and the smallest next check. A first-parent bisect assumes a single persistent transition. If the bug came and went, narrow the range first. Do not claim a root cause from timing alone or edit code unless asked.
