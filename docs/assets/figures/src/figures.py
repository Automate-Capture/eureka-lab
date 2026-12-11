#!/usr/bin/env python3
"""README figures for eureka-lab. Run: python3 figures.py (writes next to src/)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figkit import Fig  # noqa: E402

OUT = Path(__file__).resolve().parent.parent


def run() -> Fig:
    """One submitted experiment from request to result."""
    f = Fig(
        850, 320,
        "One experiment passes through the sandbox. The policy engine checks the code and "
        "the estimated cost against the budget before anything runs. If it passes, the code "
        "is committed to a per-run Git repository, run in a child process with a timeout, "
        "its cost is computed from the measured time, and the results and an output hash "
        "are committed. The caller gets one result object. An optional auditor can then "
        "check the result.",
    )
    f.tag(24, 22, "One experiment, end to end")
    y, h, w, gap = 44, 66, 112, 24
    xs = [24 + i * (w + gap) for i in range(6)]
    f.box(xs[0], y, w, h, "Request", "code + budget", id="q")
    f.box(xs[1], y, w, h, "Check", "PolicyEngine", kind="accent", id="c")
    f.box(xs[2], y, w, h, "Commit", "GitRepo", id="g")
    f.box(xs[3], y, w, h, "Run", "Executor", id="r")
    f.box(xs[4], y, w, h, "Record", "cost, results", id="k")
    f.box(xs[5], y, w, h, "Result", "ExperimentResult", id="o")
    for a, b in zip("qcgrk", "cgrko"):
        f.link(a, b)
    notes = [
        "Python source as a string, plus a budget.",
        "Blocks listed commands; the estimated cost must fit the budget and the total limit.",
        "The code is committed in a Git repo made for this run.",
        "A child process with a wall-clock timeout and a CPU-time limit.",
        "Cost comes from the measured time; the output and its hash are committed.",
        "Run log, cost, commit and hash, in one object.",
    ]
    for i, n in enumerate(notes):
        f.text(xs[i] + w / 2, y + h + 20, n, "note", "middle", width=w + 14)
    f.box(xs[1] - 8, 236, 2 * w + gap + 16, 48, "If a check fails", "nothing runs; the result says why", kind="ghost", id="rej")
    f.box(xs[5] - 4, 236, w + 8, 48, "Auditor", "optional", kind="ghost", id="aud")
    f.text(24, 308, "The budget is checked before the code runs, and every run leaves a Git history.", "say")
    return f


if __name__ == "__main__":
    print(run().save(OUT / "run"))
